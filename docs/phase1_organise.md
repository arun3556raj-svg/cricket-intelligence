# Phase 1: organising the project

## What I changed and why

I moved shared code into `src/`, experiments into `explore/`, and questions and scoring into `evals/`. I put older versions in archive folders so I can still look at them. All shared imports now start with `src.`, and scripts find data from the repo root, so I can run them from another folder.

`src/data/build_docs.py` used to overwrite the chunks as soon as I imported it. Now it only runs when I start it directly. If there are no raw files, it stops and keeps the existing files. It writes both `chunks.jsonl` and `matches.jsonl`, so the two files come from the same code.

## Data check

I deleted my original raw files, so I downloaded the IPL data again from Cricsheet. It had the same 1,243 match IDs. Rebuilding gave exactly the same 3,723 chunks.

The old `matches.jsonl` had different dot-ball totals for 457 innings in 410 matches. This came from the old `noball` typo. Cricsheet uses `noballs`, so no-balls with zero batter runs were counted as dot balls. I recalculated all 2,480 innings both ways, and the typo explained every difference. I rebuilt `matches.jsonl` with the fixed code.

## Trade-off

I kept the old experiments and evaluation versions, which means there are more files in the repo. I wanted to keep them because they show how I got to the current version. The archived `evals/archive/v1_evaluate_retrieval.py` still fails because `mrr_total` is not set. I left that old script as it was.

## File moves

| Old path | New path |
|---|---|
| `src/facts_innings.py` | `src/data/facts_innings.py` |
| `src/sentences.py` | `src/data/sentences.py` |
| `src/build_docs.py` | `src/data/build_docs.py` |
| `src/revision.py` | `explore/archive/v1_count_matches.py` |
| `src/test_dots.py` | `tests/test_dot_balls.py` |
| `explore/v1_bm25.py` | `explore/retrieval/v1_bm25_eval.py` |
| `explore/v3_bm25_stemming.py` | `explore/retrieval/v3_bm25_stemming_explore.py` |
| `retrieval_versions/evaluate_retrieval.py` | `evals/archive/v1_evaluate_retrieval.py` |
| `explore/one_match.py` | `explore/archive/v1_batter_runs.py` |
| `explore/round1.py` | `explore/archive/v1_count_innings.py` |
| `explore/round2.py` | `explore/archive/v1_bowler_wickets.py` |
| `explore/round3.py` | `explore/archive/v1_extras.py` |
| `explore/check_hints.py` | `evals/v1_check_hints.py` |
| `evals/generate_evals_v3.py` | `evals/generators/v3_generate_evals.py` |
| `evals/set_a_lookup_v3.jsonl` | `evals/questions/set_a_lookup_v3.jsonl` |
| `evals/set_b_stats_v3.jsonl` | `evals/questions/set_b_stats_v3.jsonl` |
| `evals/generation_notes_v3.md` | `docs/generation_notes_v3.md` |
| `retrieval_versions/v1_idf_retrieval.py` | `explore/retrieval/v1_idf_retrieval.py` |
| `retrieval_versions/v2_bm25_retrieval.py` | `explore/retrieval/v2_bm25_retrieval.py` |
| `retrieval_versions/v3_bm25_stemming.py` | `explore/retrieval/v3_bm25_stemming.py` |
| `retrieval_versions/v4_dense.py` | `explore/retrieval/v4_dense.py` |
| `retrieval_versions/v5_hybrid.py` | `explore/retrieval/v5_hybrid.py` |
| `retrieval_versions/v6_hybrid_reranking.py` | `explore/retrieval/v6_hybrid_reranking.py` |
| `explore/test_batter_runs.py` | `explore/inspect_batter_runs.py` |
| `explore/test_bowler_wickets.py` | `explore/inspect_bowler_wickets.py` |
| `explore/test_innings_runs.py` | `explore/inspect_innings_runs.py` |
| `explore/test_match_text.py` | `explore/inspect_match_text.py` |
| `explore/test_split.py` | `explore/inspect_split.py` |
| `evals/generate_evals.py` | `evals/archive/v1/generate_evals.py` |
| `evals/generation_notes.md` | `evals/archive/v1/generation_notes.md` |
| `evals/set_a_lookup.jsonl` | `evals/archive/v1/set_a_lookup.jsonl` |
| `evals/set_b_stats.jsonl` | `evals/archive/v1/set_b_stats.jsonl` |
| `evals/generate_evals_v2.py` | `evals/archive/v2/generate_evals_v2.py` |
| `evals/generation_notes_v2.md` | `evals/archive/v2/generation_notes_v2.md` |
| `evals/set_a_lookup_v2.jsonl` | `evals/archive/v2/set_a_lookup_v2.jsonl` |
| `evals/set_b_stats_v2.jsonl` | `evals/archive/v2/set_b_stats_v2.jsonl` |
