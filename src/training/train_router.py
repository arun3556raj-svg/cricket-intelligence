import argparse
import json
import random
import re
import time
from collections import Counter

import numpy as np

from src.config import ROOT
from src.entities import EntityResolver
from src.routing.router import rule_route

MODEL_DIR = ROOT / "models"
LABELS = ["lookup", "stats"]


def words(text):
    text = re.sub(r"\b\d{4}(?:/\d{2})?\b", " year ", text.lower())
    text = re.sub(r"\b\d+\b", " number ", text)
    return re.findall(r"[a-z]+", text)


def training_data(seed=42):
    rng = random.Random(seed)
    players = ["KL Rahul", "Virat Kohli", "MS Dhoni", "Rohit Sharma", "Jos Buttler"]
    teams = ["CSK", "MI", "RCB", "Kolkata Knight Riders", "Punjab Kings"]
    venues = ["Wankhede", "Chinnaswamy", "Eden Gardens"]
    stats_templates = [
        "How many {metric} did {p} have in {y}?",
        "What is {p}'s total {metric} across all seasons?",
        "Which player had the most {metric} in IPL {y}?",
        "Compare {p} and {p2} for {metric} in {y}",
        "{p} {metric} in {y}",
        "How many {metric} were there at {v}?",
        "Who scored the most {metric} for {t} in {y}?",
        "Give me the total {metric} for {t} from {y} to {y2}",
        "What is the highest number of {metric} by {p}?",
        "How many matches did {t} win in {y}?",
        "Which team has the most wins?",
        "Count the {metric} of {p} against {t}",
    ]
    lookup_templates = [
        "Who won {t} vs {t2} on {d} May {y}?",
        "Who won the toss in {t} against {t2} in {y}?",
        "What was the result of {t} versus {t2} at {v} on {d} April {y}?",
        "Who was player of the match when {t} played {t2} on {d} May {y}?",
        "Who umpired {t} v {t2} on {d} April {y}?",
        "What did {t} score in the powerplay against {t2} on {d} May {y}?",
        "Who top-scored for {t} against {t2} in the match featuring {p}?",
        "How many sixes did {t} hit against {t2} on {d} May {y}?",
        "Tell me about the {t} and {t2} game on {d} April {y}",
        "Who were the umpires for {t} vs {t2} at {v}?",
        "What was {p}'s contribution in the match on {d} May {y}?",
        "Describe the match between {t} and {t2} featuring {p} in {y}",
    ]
    rows = []
    for label, templates in [(1, stats_templates), (0, lookup_templates)]:
        for template in templates:
            for _ in range(12):
                t, t2 = rng.sample(teams, 2)
                p, p2 = rng.sample(players, 2)
                y = rng.randint(2008, 2025)
                text = template.format(
                    p=p, p2=p2, t=t, t2=t2, v=rng.choice(venues),
                    y=y, y2=y + 1, d=rng.randint(1, 28),
                    metric=rng.choice(["runs", "sixes", "fours", "wickets", "dot balls"]),
                )
                rows.append((text, label))
    rng.shuffle(rows)
    return rows


def evaluation_data():
    rows = []
    folder = ROOT / "evals" / "questions"
    for line in (folder / "set_a_lookup_v4.jsonl").read_text(encoding="utf-8").splitlines():
        rows.append((json.loads(line)["question"], 0))
    for line in (folder / "set_b_stats_v3.jsonl").read_text(encoding="utf-8").splitlines():
        rows.append((json.loads(line)["question_fan_name"], 1))
    return rows


def build_model(vocab_size, max_length=48):
    import torch
    from torch import nn

    class RouterTransformer(nn.Module):
        def __init__(self):
            super().__init__()
            self.tokens = nn.Embedding(vocab_size, 64, padding_idx=0)
            self.positions = nn.Embedding(max_length, 64)
            layer = nn.TransformerEncoderLayer(
                d_model=64, nhead=4, dim_feedforward=128,
                dropout=0.1, batch_first=True,
            )
            self.encoder = nn.TransformerEncoder(layer, num_layers=2, enable_nested_tensor=False)
            self.output = nn.Linear(64, 2)

        def forward(self, x):
            mask = x == 0
            positions = torch.arange(x.shape[1], device=x.device).unsqueeze(0)
            h = self.encoder(self.tokens(x) + self.positions(positions), src_key_padding_mask=mask)
            keep = (~mask).unsqueeze(-1).float()
            pooled = (h * keep).sum(dim=1) / keep.sum(dim=1).clamp(min=1)
            return self.output(pooled)

    return RouterTransformer()


def encode(texts, vocab, max_length=48):
    result = []
    for text in texts:
        ids = [vocab.get(w, 1) for w in words(text)][:max_length]
        if not ids:
            ids = [1]
        result.append(ids + [0] * (max_length - len(ids)))
    return result


def main():
    parser = argparse.ArgumentParser(description="Train a small transformer that routes cricket questions.")
    parser.add_argument("--epochs", type=int, default=12)
    args = parser.parse_args()

    import torch
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression

    torch.manual_seed(42)
    np.random.seed(42)
    torch.set_num_threads(2)
    device = "cuda" if torch.cuda.is_available() else "cpu"

    train = training_data()
    test = evaluation_data()
    train_texts = {q for q, _ in train}
    overlap = sum(q in train_texts for q, _ in test)
    if overlap:
        raise SystemExit(f"{overlap} evaluation questions also appear in training data.")

    counts = Counter(w for q, _ in train for w in words(q))
    vocab = {"<pad>": 0, "<unk>": 1}
    for w, _ in sorted(counts.items()):
        vocab[w] = len(vocab)

    x = torch.tensor(encode([q for q, _ in train], vocab), dtype=torch.long, device=device)
    y = torch.tensor([label for _, label in train], dtype=torch.long, device=device)
    model = build_model(len(vocab)).to(device)
    optimizer = torch.optim.AdamW(model.parameters(), lr=0.002)
    loss_fn = torch.nn.CrossEntropyLoss()
    start = time.perf_counter()
    losses = []
    for epoch in range(args.epochs):
        model.train()
        order = torch.randperm(len(train), device=device)
        total = 0.0
        for i in range(0, len(train), 32):
            batch = order[i:i + 32]
            optimizer.zero_grad()
            loss = loss_fn(model(x[batch]), y[batch])
            loss.backward()
            optimizer.step()
            total += float(loss.item()) * len(batch)
        losses.append(round(total / len(train), 4))
        print(f"epoch {epoch + 1}: loss {losses[-1]}", flush=True)
    training_seconds = time.perf_counter() - start

    model.eval()
    texts = [q for q, _ in test]
    truth = [label for _, label in test]
    with torch.no_grad():
        tx = torch.tensor(encode(texts, vocab), dtype=torch.long, device=device)
        transformer_pred = model(tx).argmax(dim=1).cpu().tolist()

    vectorizer = TfidfVectorizer(analyzer=words, ngram_range=(1, 1))
    classifier = LogisticRegression(max_iter=1000, random_state=42)
    classifier.fit(vectorizer.fit_transform([q for q, _ in train]), [label for _, label in train])
    linear_pred = classifier.predict(vectorizer.transform(texts)).tolist()

    resolver = EntityResolver()
    rule_pred = [int(rule_route(q, resolver.resolve(q)) == "stats") for q in texts]

    def score(pred):
        correct = sum(int(a == b) for a, b in zip(pred, truth))
        return {"correct": correct, "questions": len(truth), "accuracy": round(correct / len(truth), 4)}

    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    torch.save(
        {"state_dict": {k: v.cpu() for k, v in model.state_dict().items()}, "vocab": vocab},
        MODEL_DIR / "router_transformer.pt",
    )
    report = {
        "training_questions": len(train),
        "evaluation_questions": len(test),
        "epochs": args.epochs,
        "device": device,
        "training_seconds": round(training_seconds, 2),
        "parameters": sum(p.numel() for p in model.parameters()),
        "losses": losses,
        "rules": score(rule_pred),
        "logistic_regression": score(linear_pred),
        "transformer": score(transformer_pred),
    }
    (ROOT / "evals" / "results" / "router_training.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(report, indent=2))


class TrainedRouter:
    def __init__(self, path=MODEL_DIR / "router_transformer.pt"):
        import torch
        saved = torch.load(path, map_location="cpu", weights_only=True)
        self.vocab = saved["vocab"]
        self.model = build_model(len(self.vocab))
        self.model.load_state_dict(saved["state_dict"])
        self.model.eval()

    def predict(self, question):
        import torch
        with torch.no_grad():
            x = torch.tensor(encode([question], self.vocab), dtype=torch.long)
            return LABELS[int(self.model(x).argmax(dim=1).item())]


if __name__ == "__main__":
    main()
