from evals import v5_evaluate_groq
from src.config import ROOT


def main():
    # Save the new run separately so the first Groq results stay as they were.
    v5_evaluate_groq.OUTPUT = ROOT / "evals/results/groq_development_v2.json"
    with v5_evaluate_groq.wait_for_rate_limits():
        v5_evaluate_groq.main()


if __name__ == "__main__":
    main()
