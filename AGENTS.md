# How to work on this project

This is my flagship AI engineering project on IPL cricket data. I want to build it end to end and be able to explain every part in an interview. If my notes and the code disagree, the code wins.

## Writing style

- Every line of this project should match how I write: README, code comments, docs and commit messages. Use my messages as the reference.
- Write in simple, direct, first person, like I'm explaining it to someone. You can fix my grammar, but keep it close to how I talk. Don't make it too polished.
- No marketing words, no emojis, nothing that sounds AI written.
- Show me one sample README section and wait for my ok before writing the rest.
- Use KL Rahul in cricket examples.

## Working with me

- Do one phase at a time. Stop after each phase and tell me what changed and why.
- In phase 2, stop after each RAG version too, and wait for my ok before starting the next one.
- Keep reports short and ask me only when you really need me.
- Explain every new term in one simple line when it first appears.
- After each phase, add short notes in `docs/` on what we built, why, the trade-off and the numbers, so I can prepare for interviews.
- Never guess. Read the file or check the source. Only real measured numbers go in the README.
- Show me the old path and new path before moving files, keep older versions, and check that imports still run. Use `git mv` to move tracked files.

## Project setup

- `src/` is for code that other files import. `explore/` is for looking around and experiments. `evals/` is for questions and scoring. `tests/` is for tests.
- Name scripts by version and purpose, like `v4_harm_check.py`, not `step1` or `step2`.
- I'm on Windows, VS Code, PowerShell, Python 3.11.2 with a `.venv`. Use `pathlib` and UTF-8 so the code works there.
- My machine is weak for heavy runs, so use Colab for training.
- For LLM calls I use Groq's free tier. Cache responses, test on small samples and ask me before any long run.
- Use my existing `data/raw/` first. I deleted my original local copy, so download from Cricsheet when needed and tell me if anything differs from the saved data.
- Never commit `.env` or `data/raw/`. Ask me before pushing or publishing.

## Run commands

Run these from the repo root in PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
python -m src.data.build_docs
python -m unittest discover -s tests
```
