# Contributing

Thank you for contributing!

## Local Setup

```bash
cp .env.example .env
uv sync --extra dev
```

## Checks Before Opening a PR

```bash
uv run ruff check .
uv run pytest -v
```

To also run live LLM end-to-end pipeline evals (requires a valid provider key in `.env` or environment):

```bash
RUN_LIVE_EVALS=1 uv run pytest -v tests/test_eval_e2e.py
```

## Pull Request Guidelines

- Keep changes focused and minimal.
- Never commit API keys, `.env` files, or secrets.
- Add or update tests in `tests/` for behavioral changes.
- Ensure CI (`ruff check .` and `pytest -v`) passes.
