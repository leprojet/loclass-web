# loclass-web

Browser-based editing and preview interface for the loclass documentation
system.

## Ecosystem role

| Repository | Purpose |
| --- | --- |
| `loclass-ldl` | Language, parser, loader, formatter, and document model |
| `loclass-base` | Converter, CLI, and output backends |
| `loclass-starter` | Reference document project |
| `loclass-web` | Browser editor and interactive preview |

`loclass-web` does not implement its own LDL parser or converter. During local
development it uses editable dependencies on the sibling `loclass-ldl` and
`loclass-base` repositories.

## Development

```bash
uv sync --extra dev
uv run pytest
uv run ruff check src tests
uv run loclass-web
```

Then open `http://127.0.0.1:8000`.
