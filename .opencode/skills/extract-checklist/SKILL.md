---
name: extract-checklist
description: Use when working on the extract-checklist project — DOCX extraction, tkinter GUI, or OpenSpec specs. Covers main.py functions, LEVEL_MAP, table detection heuristics, gui.py state machine, and OpenSpec workflow.
license: MIT
metadata:
  author: parakh
---

# Extract-Checklist

Extract structured domain/sub-domain/question data from assessment checklist `.docx` files into JSON.

## Architecture

Two-component system:

```
main.py (CLI/data engine) ──── imports ────► gui.py (tkinter wrapper)
```

- `main.py` - CLI tool + extraction functions (read-only, never modify)
- `gui.py` - tkinter desktop GUI (planned, not yet implemented)

## `main.py` key functions

| Function | Purpose |
|---|---|
| `extract(doc)` | Walk `.docx` body paragraphs+tables → list of domain dicts |
| `link(domains)` | Attach orphan questions to last sub-domain |
| `build_output(domains)` | Add sl_no to domains and sub-domains |
| `parse_subdomain_table(table)` | Parse 3-column sub-domain list |
| `parse_question_table(table)` | Parse 4–5 column question+level table |
| `iter_body(doc)` | Yield paragraphs/tables in document order |

## Level mapping

| Source name | Normalized |
|---|---|
| `abhilasha`, `prarambh` | `abhilasha` |
| `pragati`, `agragati` | `pragati` |
| `jagriti`, `samridhi` | `jagriti` |

## gui.py (planned)

State machine: IDLE → FILE_SELECTED → DATA_READY → SAVED

tkinter widgets: ttk.Frame, ttk.Button, ttk.Label. Filedialog for file open/save.

## OpenSpec

Use `/opsx:propose` to propose changes. Specs live in `openspec/specs/`. Changes go in `openspec/changes/`.

## Commands

| Command | Action |
|---|---|
| `/extract` | Run extraction on a .docx |
| `/gui` | Launch tkinter GUI |
| `/test` | Run pytest |
| `/lint` | Run ruff check |
| `/format` | Run ruff format |
