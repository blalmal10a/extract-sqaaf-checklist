# Plan — Tkinter GUI for Extract-Checklist

## Goal

Build a desktop GUI (tkinter) that wraps the existing `main.py` extraction logic so users can:

1. Upload a `.docx` file
2. Generate structured JSON from it
3. Save the JSON to disk
4. Open the output folder

## Approach

- **No changes to `main.py`** — the CLI stays intact; the GUI imports its functions.
- **Single new file: `gui.py`** — self-contained tkinter application.
- **Dependencies** — only `tkinter` (stdlib) + `python-docx` (already in `pyproject.toml`).

## Steps

### 1. Scaffold `gui.py`

- Create the file with `if __name__ == "__main__"` entry point.
- Import tkinter (`tk`, `ttk`, `filedialog`, `messagebox`).
- Import extraction functions from `main.py`: `extract`, `link`, `build_output`.
- Also import `Document` from `docx` to open the file.

### 2. Build the GUI layout

A simple vertical stack inside a `ttk.Frame`:

| Widget | Purpose |
|---|---|
| **Browse row** (Button + Label) | Select a `.docx` file; display its path |
| **Generate button** | Run extraction on the selected file |
| **Status label** | Show result summary ("Extracted N domains") |
| **Save button** | Save JSON via a "Save As" dialog |
| **Open folder button** | Open the directory of the last-saved JSON |

### 3. Wire up state machine

```
[Start]
  │
  ▼
Browse click ──► file selected? ──► enable Generate
                                        │
                                        ▼
Generate click ──► extraction OK? ──► store result in memory
                                        │
                                        ▼
                                  enable Save + Open Folder
                                        │
                          ┌─────────────┤
                          ▼             ▼
                       Save click   Open Folder click
                          │
                          ▼
                  asksaveasfilename → write JSON → update status
```

### 4. Implement callbacks

| Button | Callback |
|---|---|
| Browse | `filedialog.askopenfilename(filetypes=[("Word files","*.docx")])` → store path in `StringVar` |
| Generate | Open docx → call `extract()` → `link()` → `build_output()` → store dict in instance var → update status label |
| Save | `filedialog.asksaveasfilename(defaultextension=".json")` → `json.dump()` → remember the output dir |
| Open Folder | `os.startfile()` (Win) / `xdg-open` (Linux) on the output dir |

### 5. Error handling

- Wrap Generate in try/except → `messagebox.showerror` on failure.
- Disable buttons when their preconditions aren't met (no file, no data, no save).
- File dialog filters `.docx` only.

### 6. Verify

- Run `python gui.py` and manually test the four operations.
- Confirm `main.py --help` still works unchanged.

## Future ideas (not in scope)

- Preview the JSON in a text widget before saving.
- Support drag-and-drop.
- Batch processing of multiple files.
