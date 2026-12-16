# Rules for Claude Code in this repo
- Never edit anything in tests/. If a test fails, fix the code, not the test.
- Small steps: one function or file per change. Explain each change in plain English.
- Run `python -m pytest -q` after every change and show the result (plain `pytest` can't find the `app` package).
- Never commit secrets. Read DATABASE_URL from the environment / .env.
- Ask before adding any new dependency.
- Follow SPEC.md and DECISIONS.md. If something there seems wrong, ask; don't silently change it.
- The test set (games released Jan 2020 – Mar 2021, the third table from `split_by_date`) is used exactly once, at the end of M7. Never train on it, tune on it, or print its scores before then. Use the 2019 validation set for every comparison.
