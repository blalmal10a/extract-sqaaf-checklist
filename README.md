# Extract-Checklist

Extract structured domain/sub-domain/question data from assessment checklist
`.docx` files into JSON. Features a CLI tool and a modern tkinter GUI.

## Install

```bash
pip install extract-checklist
```

Or from source:

```bash
uv sync
```

## Usage

**CLI:**

```bash
extract-checklist input.docx          # writes input.json
extract-checklist input.docx -o out.json
```

**GUI:**

```bash
extract-checklist-gui
```

Or without installing, from the project root:

```bash
uv run python main.py input.docx
uv run python gui.py
```

## Development

```bash
uv sync --dev
uv run pytest -v
uv run ruff check .
uv run ruff format .
```
