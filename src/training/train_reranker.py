import argparse
import json
import random
import time
from datetime import date

from src.config import ROOT
from src.retrieval.search import RERANK_MODEL, SearchEngine, read_jsonl


def make_pairs(engine, excluded, count, seed=42):
    rng = random.Random(seed)
    engine.load_metadata()
    matches = [m for m in sorted(engine._matches) if m not in excluded]
    rng.shuffle(matches)
    pairs = []
    labels = []
    for match_id in matches[:count]:
        m = engine._matches[match_id]
        d = date.fromisoformat(m["date"])
        chunks = [engine.chunks[i] for i in engine.match_chunks[match_id]]
        choice = rng.randrange(3)
        if choice == 0:
            question = f"Who won the toss when {m['team1']} played {m['team2']} on {d.day} {d.strftime('%B %Y')}?"
            positive = next(c for c in chunks if c["kind"] == "summary")
        elif choice == 1:
            positive = rng.choice([c for c in chunks if c["kind"] != "summary"] or chunks)
            team = next(
                (t for t in (m["team1"], m["team2"]) if engine.innings_body(positive).startswith(t)),
                m["team1"],
            )
            question = f"How many fours and sixes did {team} hit on {d.day} {d.strftime('%B %Y')}?"
        else:
            positive = rng.choice([c for c in chunks if c["kind"] != "summary"] or chunks)
            team = next(
                (t for t in (m["team1"], m["team2"]) if engine.innings_body(positive).startswith(t)),
                m["team1"],
            )
            question = f"Who was the top scorer for {team} in {m['team1']} vs {m['team2']}, {d.day} {d.strftime('%B %Y')}?"
        negatives = [c for c in chunks if c["chunk_id"] != positive["chunk_id"]]
        if not negatives:
            continue
        pairs.extend([(question, positive["text"]), (question, rng.choice(negatives)["text"])])
        labels.extend([1.0, 0.0])
    return pairs, labels


def evaluate(engine, model, questions):
    top1 = 0
    reciprocal = 0.0
    for q in questions:
        candidates = engine.search(q["question"], version="v5", k=10)
        scores = model.predict(
            [(q["question"], c["text"]) for c in candidates],
            batch_size=8, show_progress_bar=False,
        )
        order = sorted(range(len(candidates)), key=lambda i: (-float(scores[i]), i))
        ids = [candidates[i]["chunk_id"] for i in order]
        position = next((i for i, cid in enumerate(ids, 1) if cid in q["gold_chunk_ids"]), None)
        top1 += position == 1
        reciprocal += 1 / position if position else 0
    return {
        "questions": len(questions),
        "top1": top1,
        "mrr": round(reciprocal / len(questions), 4),
    }


def main():
    parser = argparse.ArgumentParser(description="Fine-tune the small reranker on cricket questions.")
    parser.add_argument("--matches", type=int, default=120)
    parser.add_argument("--epochs", type=int, default=1)
    args = parser.parse_args()

    import torch
    from sentence_transformers import CrossEncoder

    torch.manual_seed(42)
    torch.set_num_threads(2)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    engine = SearchEngine()
    questions = read_jsonl(ROOT / "evals/questions/set_a_lookup_v4.jsonl")
    excluded = {q["match_id"] for q in questions}
    pairs, labels = make_pairs(engine, excluded, args.matches)

    model = CrossEncoder(RERANK_MODEL, device=device, max_length=256)
    before = evaluate(engine, model, questions)
    print("before", before, flush=True)

    # Train the underlying transformer directly so this works across
    # sentence-transformers versions.
    network = model.model
    tokenizer = model.tokenizer
    optimizer = torch.optim.AdamW(network.parameters(), lr=2e-5)
    loss_fn = torch.nn.BCEWithLogitsLoss()
    rng = random.Random(42)
    start = time.perf_counter()
    network.train()
    for epoch in range(args.epochs):
        order = list(range(len(pairs)))
        rng.shuffle(order)
        total = 0.0
        for i in range(0, len(order), 16):
            batch = order[i:i + 16]
            encoded = tokenizer(
                [pairs[j][0] for j in batch], [pairs[j][1] for j in batch],
                padding=True, truncation=True, max_length=256, return_tensors="pt",
            ).to(device)
            logits = network(**encoded).logits.reshape(-1)
            target = torch.tensor([labels[j] for j in batch], dtype=torch.float32, device=device)
            optimizer.zero_grad()
            loss = loss_fn(logits, target)
            loss.backward()
            optimizer.step()
            total += float(loss.item()) * len(batch)
        print(f"epoch {epoch + 1}: loss {total / len(order):.4f}", flush=True)
    network.eval()
    seconds = time.perf_counter() - start
    after = evaluate(engine, model, questions)
    print("after", after, flush=True)

    out = ROOT / "models" / "cricket_reranker"
    model.save(str(out))
    report = {
        "base_model": RERANK_MODEL,
        "training_pairs": len(pairs),
        "epochs": args.epochs,
        "device": device,
        "training_seconds": round(seconds, 2),
        "before": before,
        "after": after,
    }
    (ROOT / "evals/results/reranker_training.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
