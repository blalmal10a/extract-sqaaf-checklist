# Architecture — Extract-Checklist GUI

## Overview

A two-component system:

1. **CLI layer** (`main.py`) — original command-line tool, unchanged.
2. **GUI layer** (`gui.py`) — tkinter desktop wrapper that reuses the CLI's extraction engine.

```
┌─────────────────────────────────────────────────────┐
│                    gui.py                           │
│  ┌──────────┐  ┌──────────────┐  ┌──────────────┐  │
│  │ tkinter  │  │  Callbacks   │  │  State       │  │
│  │ widgets  │──│ (event loop) │──│ (in-memory)  │  │
│  └──────────┘  └──────┬───────┘  └──────────────┘  │
│                       │                             │
└───────────────────────┼─────────────────────────────┘
                        │ imports
                        ▼
┌─────────────────────────────────────────────────────┐
│                    main.py                           │
│                                                      │
│  extract(doc) ──► link(domains) ──► build_output()  │
│  ↑                                                   │
│  python-docx (Document)                              │
└─────────────────────────────────────────────────────┘
```

## Component responsibilities

### `main.py` (data engine)

| Function | Role |
|---|---|
| `Document(str(path))` | Open the `.docx` via `python-docx` |
| `extract(doc)` | Walk body elements (paragraphs + tables) → list of domain dicts |
| `link(domains)` | Attach orphan questions to last sub-domain |
| `build_output(domains)` | Shape into final JSON-ready structure |
| `parse_subdomain_table(table)` | Extract sub-domain list from 3-column table |
| `parse_question_table(table)` | Extract questions + level marks from 4–5 column table |

### `gui.py` (presentation)

| Component | Responsibility |
|---|---|
| `Tk root` | Main window, title, minsize |
| `ttk.Frame` | Container with padding |
| Browse button + path label | File selection |
| Generate button | Invoke extraction pipeline, catch errors |
| Status label | Feedback to user (counts, file names, errors) |
| Save button | `asksaveasfilename` + `json.dump` |
| Open Folder button | Platform-appropriate folder opener |

## Data flow

```
.docx file
    │
    ▼
Document(path)          ← python-docx
    │
    ▼
extract(doc)            ← walks paragraphs + tables
    │
    ▼
link(domains)           ← attaches orphan questions
    │
    ▼
build_output(domains)   ← final dict shape
    │
    ▼
json.dump(data, fp)     ← saved to user-chosen path
```

## State machine

```
 IDLE ──[browse]──► FILE_SELECTED
                      │
                 [generate]──(fail)──► IDLE
                      │
                      ▼
                   DATA_READY
                      │
              ┌───────┴───────┐
         [save]          [open folder]
              │               │
              ▼               ▼
          SAVED            (no state change)
```

Transitions are driven by button `command` callbacks. Button `state` is toggled (`normal`/`disabled`) based on the current state.

## Cross-platform notes

| Operation | Windows | macOS / Linux |
|---|---|---|
| Open folder | `os.startfile(dir)` | `subprocess.run(["xdg-open", dir])` |
| File dialogs | `filedialog` (works everywhere) | — |

## Dependencies

- `python-docx` ≥ 1.2.0 (already in `pyproject.toml`)
- `tkinter` — Python stdlib, no extra install
