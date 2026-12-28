import gzip
import hashlib
import json
import os
import shutil
import sqlite3
import tempfile
import threading
from pathlib import Path

from src.aliases import PLAYER_NAMES, canonical_team, canonical_venue
from src.config import DB_ARCHIVE, DB_PATH, RAW_DIR
from src.data.facts_innings import (
    BOWLER_KINDS, boundary_counts, total_dot_balls, total_runs, wickets_lost,
)
from src.data.sentences import result_sentence

SCHEMA = """
CREATE TABLE metadata (key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE matches (
    match_id TEXT PRIMARY KEY,
    season TEXT NOT NULL,
    year INTEGER NOT NULL,
    date TEXT NOT NULL,
    team1 TEXT NOT NULL,
    team2 TEXT NOT NULL,
    venue TEXT NOT NULL,
    venue_original TEXT NOT NULL,
    city TEXT NOT NULL,
    winner TEXT,
    result TEXT NOT NULL,
    toss_winner TEXT,
    toss_decision TEXT,
    player_of_match TEXT
);
CREATE TABLE players (
    player_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    display_name TEXT NOT NULL
);
CREATE TABLE player_names (
    player_id TEXT NOT NULL,
    name TEXT NOT NULL,
    PRIMARY KEY (player_id, name)
);
CREATE TABLE match_players (
    match_id TEXT NOT NULL,
    player_id TEXT NOT NULL,
    team TEXT NOT NULL,
    PRIMARY KEY (match_id, player_id)
);
CREATE TABLE innings (
    match_id TEXT NOT NULL,
    innings_no INTEGER NOT NULL,
    team TEXT NOT NULL,
    bowling_team TEXT NOT NULL,
    super_over INTEGER NOT NULL,
    runs INTEGER NOT NULL,
    wickets INTEGER NOT NULL,
    fours INTEGER NOT NULL,
    sixes INTEGER NOT NULL,
    dots INTEGER NOT NULL,
    PRIMARY KEY (match_id, innings_no)
);
CREATE TABLE deliveries (
    match_id TEXT NOT NULL,
    innings_no INTEGER NOT NULL,
    over_no INTEGER NOT NULL,
    batter_id TEXT NOT NULL,
    bowler_id TEXT NOT NULL,
    batting_team TEXT NOT NULL,
    bowling_team TEXT NOT NULL,
    batter_runs INTEGER NOT NULL,
    extra_runs INTEGER NOT NULL,
    total_runs INTEGER NOT NULL,
    is_four INTEGER NOT NULL,
    is_six INTEGER NOT NULL,
    is_dot INTEGER NOT NULL,
    is_legal INTEGER NOT NULL,
    is_wide INTEGER NOT NULL,
    wickets INTEGER NOT NULL,
    super_over INTEGER NOT NULL
);
"""

INDEXES = """
CREATE INDEX deliveries_batter ON deliveries(batter_id);
CREATE INDEX deliveries_bowler ON deliveries(bowler_id);
CREATE INDEX deliveries_match ON deliveries(match_id);
CREATE INDEX match_players_player ON match_players(player_id);
CREATE INDEX matches_year ON matches(year);
"""


def build(raw_dir=RAW_DIR, db_path=DB_PATH, archive_path=DB_ARCHIVE):
    paths = sorted(Path(raw_dir).glob("*.json"))
    if not paths:
        raise SystemExit("No raw match files found. I kept the existing database.")
    db_path = Path(db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(dir=db_path.parent, suffix=".sqlite")
    os.close(fd)
    temp = Path(temp_name)
    conn = sqlite3.connect(temp)
    digest = hashlib.sha256()
    try:
        conn.executescript(SCHEMA)
        for path in paths:
            content = path.read_bytes()
            digest.update(path.name.encode("utf-8"))
            digest.update(content)
            add_match(conn, path.stem, json.loads(content))
        conn.executescript(INDEXES)
        first, last = conn.execute("SELECT MIN(date), MAX(date) FROM matches").fetchone()
        meta = {
            "source": "Cricsheet",
            "match_count": str(len(paths)),
            "first_date": first,
            "last_date": last,
            "raw_sha256": digest.hexdigest(),
        }
        conn.executemany("INSERT INTO metadata VALUES (?, ?)", meta.items())
        conn.commit()
        conn.execute("VACUUM")
        conn.close()
        os.chmod(temp, 0o644)
        os.replace(temp, db_path)
    except BaseException:
        conn.close()
        if temp.exists():
            temp.unlink()
        raise

    if archive_path is not None:
        archive_path = Path(archive_path)
        with open(db_path, "rb") as src, open(archive_path, "wb") as raw_out:
            with gzip.GzipFile(filename="", mode="wb", fileobj=raw_out, mtime=0) as out:
                shutil.copyfileobj(src, out)
    return meta


def add_match(conn, match_id, data):
    info = data["info"]
    registry = info.get("registry", {}).get("people", {})
    team1, team2 = info["teams"]
    outcome = info["outcome"]
    winner = outcome.get("winner") or outcome.get("eliminator")

    def pid(name):
        player_id = registry.get(name, "name:" + name)
        conn.execute(
            "INSERT OR IGNORE INTO players VALUES (?, ?, ?)",
            (player_id, name, PLAYER_NAMES.get(name, name)),
        )
        conn.execute("INSERT OR IGNORE INTO player_names VALUES (?, ?)", (player_id, name))
        return player_id

    conn.execute(
        "INSERT INTO matches VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (
            match_id, str(info["season"]), int(info["dates"][0][:4]), info["dates"][0],
            team1, team2, canonical_venue(info["venue"]), info["venue"], info.get("city", ""),
            winner, result_sentence(info), info.get("toss", {}).get("winner"),
            info.get("toss", {}).get("decision"), ", ".join(info.get("player_of_match", [])),
        ),
    )
    for team, names in info.get("players", {}).items():
        for name in names:
            conn.execute(
                "INSERT OR IGNORE INTO match_players VALUES (?, ?, ?)",
                (match_id, pid(name), team),
            )

    rows = []
    main_no = 0
    super_no = 0
    for inn in data["innings"]:
        is_super = int(bool(inn.get("super_over")))
        if is_super:
            super_no += 1
            number = 100 + super_no
        else:
            main_no += 1
            number = main_no
        team = inn["team"]
        bowling = team2 if team == team1 else team1
        fours, sixes = boundary_counts(inn)
        conn.execute(
            "INSERT INTO innings VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (match_id, number, team, bowling, is_super, total_runs(inn), wickets_lost(inn),
             fours, sixes, total_dot_balls(inn)),
        )
        for over in inn["overs"]:
            for ball in over["deliveries"]:
                runs = ball["runs"]
                extras = ball.get("extras", {})
                batter = pid(ball["batter"])
                bowler = pid(ball["bowler"])
                for player_id, player_team in [(batter, team), (bowler, bowling)]:
                    conn.execute(
                        "INSERT OR IGNORE INTO match_players VALUES (?, ?, ?)",
                        (match_id, player_id, player_team),
                    )
                boundary = "non_boundary" not in runs
                wide = int("wides" in extras)
                noball = int("noballs" in extras)
                wickets = sum(w["kind"] in BOWLER_KINDS for w in ball.get("wickets", []))
                rows.append((
                    match_id, number, over["over"], batter, bowler, team, bowling,
                    runs["batter"], runs["extras"], runs["total"],
                    int(boundary and runs["batter"] == 4),
                    int(boundary and runs["batter"] == 6),
                    int(runs["batter"] == 0 and not wide and not noball),
                    int(not wide and not noball), wide, wickets, is_super,
                ))
    conn.executemany(
        "INSERT INTO deliveries VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        rows,
    )


_lock = threading.Lock()


def ensure_database(db_path=DB_PATH, archive_path=DB_ARCHIVE):
    db_path = Path(db_path)
    if db_path.exists():
        return db_path
    with _lock:
        if db_path.exists():
            return db_path
        if not Path(archive_path).exists():
            raise FileNotFoundError(
                "The cricket database is missing. Run python -m src.data.build_database after downloading the raw data."
            )
        db_path.parent.mkdir(parents=True, exist_ok=True)
        fd, temp_name = tempfile.mkstemp(dir=db_path.parent, suffix=".sqlite")
        try:
            with os.fdopen(fd, "wb") as out, gzip.open(archive_path, "rb") as src:
                shutil.copyfileobj(src, out)
            os.chmod(temp_name, 0o644)
            os.replace(temp_name, db_path)
        finally:
            if os.path.exists(temp_name):
                os.unlink(temp_name)
    return db_path


def connect(db_path=None):
    path = Path(db_path) if db_path is not None else ensure_database()
    conn = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    return conn


if __name__ == "__main__":
    print(build())
