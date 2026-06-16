## 1. Scaffold gui.py

- [ ] 1.1 Create `gui.py` with shebang, imports (tkinter, ttk, filedialog, messagebox from stdlib; extract/link/build_output from main.py; Document from docx)
- [ ] 1.2 Add `if __name__ == "__main__"` entry point that creates the Tk root and calls a `main()` function
- [ ] 1.3 Configure root window title ("Extract-Checklist"), minsize (e.g., 500x250), and padding

## 2. Build GUI layout

- [ ] 2.1 Create Browse row: ttk.Button("Browse") + ttk.Label to show selected file path
- [ ] 2.2 Add ttk.Button("Generate") for running extraction
- [ ] 2.3 Add ttk.Label for status messages
- [ ] 2.4 Add ttk.Button("Save") for saving JSON output
- [ ] 2.5 Add ttk.Button("Open Folder") for opening output directory
- [ ] 2.6 Disable Generate, Save, and Open Folder buttons initially (IDLE state)

## 3. Implement state machine

- [ ] 3.1 Define instance variables for current state, file path, extracted data, and last save directory
- [ ] 3.2 Implement browse callback: filedialog.askopenfilename(filetypes=[("Word files","*.docx")]) → update path label → transition to FILE_SELECTED (enable Generate)
- [ ] 3.3 Implement generate callback: open docx → extract() → link() → build_output() → store result → update status label → transition to DATA_READY (enable Save + Open Folder)
- [ ] 3.4 Wrap generate callback in try/except → messagebox.showerror on failure → transition back to FILE_SELECTED
- [ ] 3.5 Implement save callback: asksaveasfilename(defaultextension=".json") → json.dump() → remember save directory → update status
- [ ] 3.6 Implement open folder callback: platform-appropriate open (os.startfile on Windows, subprocess.run xdg-open on Linux/macOS)
- [ ] 3.7 Centralize button state updates based on current state

## 4. Error handling and polish

- [ ] 4.1 Add file validation in generate (check file exists, is .docx)
- [ ] 4.2 Ensure all user-facing strings are clear and helpful
- [ ] 4.3 Add keyboard shortcuts (optional, if straightforward)
