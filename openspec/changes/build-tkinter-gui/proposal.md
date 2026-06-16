## Why

The project currently has a CLI tool (`main.py`) for extracting checklist data from `.docx` files into JSON, but lacks a graphical interface. A tkinter GUI will make the tool accessible to non-technical users who prefer a visual workflow — browse a file, generate, save, and open the output folder — without touching the terminal.

## What Changes

- Create `gui.py` — a new tkinter desktop application
- Import extraction functions from `main.py` (no changes to `main.py`)
- Implement a 4-button workflow: Browse (select .docx), Generate (run extraction), Save (write JSON), Open Folder (open output directory)
- Implement a state machine: IDLE → FILE_SELECTED → DATA_READY → SAVED
- Handle cross-platform folder opening (os.startfile on Windows, xdg-open on Linux/macOS)
- Handle errors gracefully with messagebox popups

## Capabilities

### New Capabilities
- `tkinter-gui`: Desktop GUI wrapper with file selection, extraction triggering, JSON save, and folder-open functionality, following a defined state machine

### Modified Capabilities
- `docx-extraction`: No spec-level changes — extraction logic remains identical; the GUI only calls the existing functions

## Impact

- New file: `gui.py` (~150-200 lines)
- Dependencies: `tkinter` (stdlib), `python-docx` (already in `pyproject.toml`)
- No changes to `main.py`, `pyproject.toml`, or existing dependencies
