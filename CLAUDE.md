# Rules for Claude Code in this repo
- Never edit anything in tests/. If a test fails, fix the code, not the test.
- Small steps: one function or file per change. Explain each change in plain English.
- Run `pytest -q` after every change and show the result.
- Never commit secrets. Read DATABASE_URL from the environment / .env.
- Ask before adding any new dependency.
- Follow SPEC.md and DECISIONS.md. If something there seems wrong, ask; don't silently change it.