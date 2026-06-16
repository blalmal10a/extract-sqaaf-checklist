# Extract-Checklist Skill

Extract structured domain/sub-domain/question data from assessment checklist `.docx` files into JSON.

## When to use

Use this skill when asked to:
- Extract/parse data from a checklist DOCX file
- Convert assessment rubrics in Word format to JSON
- Process `.docx` files containing domain-level evaluations (Abhilasha, Pragati, Jagriti levels)
- Build or modify the tkinter GUI wrapper for this extraction tool
- Debug extraction logic for DOCX tables and paragraphs

## Architecture

Two-component system:

```
main.py (CLI/data engine) ──── imports ────► gui.py (tkinter wrapper)
```

### `main.py` — Data extraction engine

| Function | Purpose |
|---|---|
| `extract(doc)` | Walk `.docx` body paragraphs+tables → list of domain dicts |
| `link(domains)` | Attach orphan questions to the last sub-domain |
| `build_output(domains)` | Shape final JSON-ready structure with sl_no |
| `parse_subdomain_table(table)` | Parse 3-column sub-domain list tables |
| `parse_question_table(table)` | Parse 4–5 column question+level-marks tables |
| `iter_body(doc)` | Yield paragraphs and tables in document order |

### Level mapping

| Source name | Normalized key |
|---|---|
| `abhilasha`, `prarambh` | `abhilasha` |
| `pragati`, `agragati` | `pragati` |
| `jagriti`, `samridhi` | `jagriti` |

### Table detection

- **Sub-domain table**: 3 columns, header `[#/No, Subdomain, Description]`
- **Question table**: 4–5 columns, header `[#, Question/Indicator/..., level_1, level_2?, level_3?]`

## Usage

### CLI

```bash
python main.py input.docx                       # writes input.json
python main.py input.docx -o output.json        # custom output path
```

### Programmatic (used by gui.py)

```python
from docx import Document
from main import extract, link, build_output

doc = Document("checklist.docx")
domains = extract(doc)
domains = link(domains)
data = build_output(domains)
# data is ready for json.dump()
```

## JSON output shape

```json
[
  {
    "name": "Domain Name",
    "sl_no": 1,
    "description": "...",
    "sub_domains": [
      {
        "name": "Sub-Domain Name",
        "sl_no": 1,
        "description": "...",
        "questions": [
          {
            "sl_no": 1,
            "question": "Question text",
            "abhilasha": "Yes/No or marks",
            "pragati": "Yes/No or marks",
            "jagriti": "Yes/No or marks"
          }
        ]
      }
    ]
  }
]
```

## docx structure expected

The document should follow this structure:

1. **Domain headings** — either `"DOMAIN N: Name"` pattern or `Heading 1` style text (excluding "CHECKLIST" headings)
2. **"SUBDOMAINS"** section marker, followed by:
   - Sub-domain heading lines like `"Sub-Domain: Name"` or `"Detailed Assessment: Name"`
   - Optionally a curriculum description list under Normal paragraphs
   - A 3-column sub-domain table `[#, Subdomain, Description]`
3. **Question tables** — 4–5 column tables with level columns mapped via `LEVEL_MAP`

## Dependencies

- `python-docx` ≥ 1.2.0
- `tkinter` (stdlib, for GUI)
- Python ≥ 3.12

## Key files

| File | Role |
|---|---|
| `main.py` | CLI tool + extraction functions |
| `gui.py` | (planned) tkinter desktop GUI |
| `ARCHITECTURE.md` | Architecture documentation |
| `PLAN.md` | Implementation plan for GUI |
| `pyproject.toml` | Project metadata + dependencies |
| `AGENTS.md` | OpenSpec entry point |
| `openspec/specs/` | Living specifications |
