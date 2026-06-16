## Context

The extract-checklist project has a working CLI (`main.py`) for extracting structured data from assessment checklist `.docx` files. Users must use the terminal to run `python main.py input.docx`. A tkinter desktop GUI will make this accessible to non-technical users.

The existing architecture (per ARCHITECTURE.md) already defines the two-component system and the planned state machine. This change implements the GUI layer exactly as documented.

## Goals / Non-Goals

**Goals:**
- Create a single-file `gui.py` that wraps `main.py` extraction functions
- Implement a 4-button workflow: Browse → Generate → Save → Open Folder
- Implement state machine: IDLE → FILE_SELECTED → DATA_READY → SAVED
- Handle errors with messagebox popups
- Cross-platform support (Windows, macOS, Linux)

**Non-Goals:**
- No changes to `main.py` (CLI stays intact)
- No JSON preview widget (future idea)
- No drag-and-drop file loading (future idea)
- No batch processing (future idea)

## Decisions

| Decision | Choice | Rationale |
|---|---|---|
| Import strategy | Import `extract`, `link`, `build_output` from `main.py` | Zero duplication; CLI and GUI share the same engine |
| File dialog | `filedialog.askopenfilename` / `asksaveasfilename` | tkinter stdlib, works cross-platform |
| Open folder | `os.startfile` (Win) / `subprocess.run(["xdg-open"])` (Linux) | Platform-appropriate per ARCHITECTURE.md |
| Widget framework | `ttk` themed widgets | Modern look, cross-platform consistency |
| State tracking | Instance variables + `ttk.Button.config(state=...)` | Simple, no need for a framework |
| Error handling | `try/except` around extraction + `messagebox.showerror` | User-friendly error display |

Alternative considered: Using `os.startfile` on macOS as well — but `xdg-open` is preferred on macOS too since it's available and handles the `file://` protocol correctly.

## Risks / Trade-offs

- **Risk:** tkinter not available on headless Linux servers → **Mitigation:** CLI still works; GUI is optional
- **Risk:** Large .docx files may cause UI freeze during extraction → **Mitigation:** Extraction is fast (<1s for typical checklists); if needed, `threading` can be added later
- **Risk:** File path encoding issues on Windows → **Mitigation:** Use raw strings, Python handles Unicode paths
