# Contributing

Issues and pull requests are welcome. The analyzer is intentionally conservative: a new rule should prove a narrow source relationship rather than infer a likely runtime behavior.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
ruff check tools tests
pytest
```

## Rule changes

For a false negative, add the smallest downstream consumer and old/new upstream fixtures that reproduce it. For a false positive, preserve the positive case and add a nearby negative control. Explain which proof gate is new or corrected and why broader dynamic cases still fail closed.

Update `docs/ENGINE_HISTORY.md` for changes that affect discovery, compatibility, classification, report schema, priority or CI behavior. Keep original copyright headers in extracted source files.

Use a clear commit message such as `fix: retain deleted inherited call targets`. By contributing, you agree that your contribution is licensed under Apache-2.0.
