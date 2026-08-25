# Contributing

This project follows a lightweight trunk-based workflow.

## Workflow

1. Create a short-lived branch from `main`.
2. Implement one cohesive change.
3. Add or update automated tests.
4. Update documentation and ADRs when the change affects architecture.
5. Open a pull request using the repository template.
6. Merge only after required quality gates pass.

## Local quality checks

```bash
ruff check .
mypy apps connectors
bandit -q -r apps connectors
pytest --cov-fail-under=70
```

## Commit convention

Use Conventional Commits, for example:

- `feat: add conversation authorization states`
- `fix: prevent duplicate message imports`
- `test: cover approval workflow`
- `docs: record connector architecture decision`
- `security: mask sensitive log fields`

## Data policy

Use only fictitious data. Never commit local databases, credentials, exported
conversations, screenshots containing real data, or browser session files.
