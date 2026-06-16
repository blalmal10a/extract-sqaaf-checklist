# Extract-Checklist Project

## Project overview

A Python tool that extracts structured domain/sub-domain/question data from assessment checklist `.docx` files into JSON. Two-component system: CLI (`main.py`) and tkinter GUI (`gui.py`).

## OpenSpec

This project uses OpenSpec for spec-driven development. Key directories:

- `openspec/specs/` — living specifications for project capabilities
  - `docx-extraction/spec.md` — DOCX parsing and extraction specs
  - `tkinter-gui/spec.md` — GUI wrapper specs
- `openspec/changes/` — active and archived change proposals

Start with `/opsx:propose` to propose a new change, or `/opsx:explore` to explore ideas.

## Key files

| File | Role |
|---|---|
| `main.py` | CLI tool + extraction engine |
| `gui.py` | (planned) tkinter GUI wrapper |
| `ARCHITECTURE.md` | System architecture |
| `PLAN.md` | GUI implementation plan |
| `SKILL.md` | OpenCode skill definition |

## Dependencies

- `python-docx` ≥ 1.2.0
- `tkinter` (stdlib)
- Python ≥ 3.12
- `uv` for package management
