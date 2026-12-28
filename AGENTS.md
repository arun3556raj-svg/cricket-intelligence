# How to work on this project

This is my flagship AI engineering project on IPL cricket data. I want to build it end to end and be able to explain every part in an interview. If my notes and the code disagree, the code wins.

## Writing style

- Every line of this project should match how I write: README, code comments, docs and commit messages. Use my messages as the reference.
- Write in simple, direct, first person, like I'm explaining it to someone. You can fix my grammar, but keep it close to how I talk. Don't make it too polished.
- No marketing words, no emojis, nothing that sounds AI written.
- Use KL Rahul in cricket examples.

## Working with me

- Continue through the whole project without stopping after each phase or RAG version.
- Make your own decisions and note them in `docs/`. If something needs my API key, Colab or approval, keep working on everything else and list the remaining items at the end.
- Keep reports short and ask me only when you really need me. Keep docs simple enough for me to learn from.
- Explain every new term in one simple line when it first appears.
- After each phase, add short notes in `docs/` on what we built, why, the trade-off and the numbers, so I can prepare for interviews.
- Never guess. Read the file or check the source. Only real measured numbers go in the README.
- Show me the old path and new path before moving files, keep older versions, and check that imports still run. Use `git mv` to move tracked files.

- The 43 questions in `evals/questions/set_h_heldout_v1.jsonl` are now development questions. Keep their original results. The final test is the 20 questions in `evals/questions/set_f_final_v1.jsonl`. Keep its first results and don't tune on those questions.

## Project setup

- `src/` is for code that other files import. `explore/` is for looking around and experiments. `evals/` is for questions and scoring. `tests/` is for tests.
- Name scripts by version and purpose, like `v4_harm_check.py`, not `step1` or `step2`.
- I'm on Windows, VS Code, PowerShell, Python 3.11.2 with a `.venv`. Use `pathlib` and UTF-8 so the code works there.
- My machine is weak for heavy runs, so use Colab for training.
- For LLM calls I use Groq's free tier. Cache responses, test on small samples and ask me before any long run.
- Use my existing `data/raw/` first. I deleted my original local copy, so download from Cricsheet when needed and tell me if anything differs from the saved data.
- Never commit `.env` or `data/raw/`.
- Commit after each working step and push to a working branch, never directly to `main`. Ask me before deploying publicly or merging into `main`.

## Run commands

Run these from the repo root in PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
python -m src.data.build_docs
python -m unittest discover -s tests
```
