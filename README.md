# chemblDataEvaluation

Отдельный публичный репозиторий для ASSAY. BioETL остаётся владельцем Silver/Gold. Вход читается по фактическому UUID и закреплённой версии; запись только в собственное теневое хранилище. Каркас не является реализацией W1–W8 и не подтверждает Gate 1.

`uv sync --locked --group dev` → `uv run --locked python -m chembl_data_evaluation --help`.
Проверки: `uv run --locked ruff check .`, `uv run --locked ruff format --check .`, `uv run --locked mypy src`, `uv run --locked lint-imports --no-cache`, `uv run --locked pytest -q`.

План и критерии: [W1–W8](docs/plans/assay-work-plan.md). [Правила](docs/00-project/RULES.md).

Документация ASSAY: [анализ, протокол и план семи полей](docs/03-guides/assay/README.md).
