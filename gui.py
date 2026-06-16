#!/usr/bin/env python3
"""tkinter desktop GUI for extract-checklist.

Wraps main.py extraction functions (extract, link, build_output) in a
visual workflow: Browse .docx → Generate JSON → Save → Open Folder.
"""

import json
import os
import platform
import subprocess
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

from docx import Document

from main import extract, link, build_output


class ExtractorApp:
    """Main application window with a 4-button workflow state machine."""

    STATE_IDLE = "IDLE"
    STATE_FILE_SELECTED = "FILE_SELECTED"
    STATE_DATA_READY = "DATA_READY"
    STATE_SAVED = "SAVED"

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Extract-Checklist")
        self.root.minsize(500, 260)

        self._state = self.STATE_IDLE
        self._file_path: str | None = None
        self._data: list | None = None
        self._last_save_dir: str | None = None

        self._build_ui()
        self._update_buttons()

    # ----------------------------------------------------------------
    # UI construction
    # ----------------------------------------------------------------
    def _build_ui(self) -> None:
        frame = ttk.Frame(self.root, padding=16)
        frame.pack(fill=tk.BOTH, expand=True)

        # -- Browse row --
        browse_row = ttk.Frame(frame)
        browse_row.pack(fill=tk.X, pady=(0, 8))
        self._browse_btn = ttk.Button(browse_row, text="Browse", command=self._on_browse)
        self._browse_btn.pack(side=tk.LEFT, padx=(0, 8))
        self._path_label = ttk.Label(browse_row, text="No file selected", foreground="gray")
        self._path_label.pack(side=tk.LEFT, fill=tk.X, expand=True)

        # -- Generate button --
        self._gen_btn = ttk.Button(frame, text="Generate", command=self._on_generate)
        self._gen_btn.pack(fill=tk.X, pady=4)

        # -- Status label --
        self._status_label = ttk.Label(frame, text="Ready", foreground="gray")
        self._status_label.pack(fill=tk.X, pady=4)

        # -- Save + Open Folder row --
        action_row = ttk.Frame(frame)
        action_row.pack(fill=tk.X, pady=(8, 0))
        self._save_btn = ttk.Button(action_row, text="Save", command=self._on_save)
        self._save_btn.pack(side=tk.LEFT, padx=(0, 8))
        self._open_btn = ttk.Button(action_row, text="Open Folder", command=self._on_open_folder)
        self._open_btn.pack(side=tk.LEFT)

    # ----------------------------------------------------------------
    # State management
    # ----------------------------------------------------------------
    def _update_buttons(self) -> None:
        """Enable/disable buttons based on current state."""
        if self._state == self.STATE_IDLE:
            self._gen_btn.config(state=tk.DISABLED)
            self._save_btn.config(state=tk.DISABLED)
            self._open_btn.config(state=tk.DISABLED)

        elif self._state == self.STATE_FILE_SELECTED:
            self._gen_btn.config(state=tk.NORMAL)
            self._save_btn.config(state=tk.DISABLED)
            self._open_btn.config(state=tk.DISABLED)

        elif self._state == self.STATE_DATA_READY:
            self._gen_btn.config(state=tk.NORMAL)
            self._save_btn.config(state=tk.NORMAL)
            self._open_btn.config(state=tk.NORMAL)

        elif self._state == self.STATE_SAVED:
            self._gen_btn.config(state=tk.NORMAL)
            self._save_btn.config(state=tk.NORMAL)
            self._open_btn.config(state=tk.NORMAL)

    def _set_state(self, new_state: str) -> None:
        self._state = new_state
        self._update_buttons()

    # ----------------------------------------------------------------
    # Callbacks
    # ----------------------------------------------------------------
    def _on_browse(self) -> None:
        path = filedialog.askopenfilename(
            title="Select a checklist (.docx) file",
            filetypes=[("Word files", "*.docx")],
        )
        if not path:
            return
        self._file_path = path
        self._path_label.config(text=path, foreground="black")
        self._status_label.config(text="File selected. Click Generate.", foreground="black")
        self._set_state(self.STATE_FILE_SELECTED)

    def _on_generate(self) -> None:
        if not self._file_path:
            messagebox.showerror("Error", "No file selected. Please browse for a .docx file first.")
            return

        if not os.path.isfile(self._file_path) or not self._file_path.lower().endswith(".docx"):
            messagebox.showerror("Error", f"Invalid file:\n{self._file_path}\n\nPlease select a valid .docx file.")
            self._set_state(self.STATE_IDLE)
            return

        self._status_label.config(text="Extracting...", foreground="black")
        self.root.update_idletasks()

        try:
            doc = Document(self._file_path)
            domains = extract(doc)
            domains = link(domains)
            data = build_output(domains)
        except Exception as exc:
            messagebox.showerror("Extraction Failed", f"Could not extract data from the document.\n\n{exc}")
            self._status_label.config(text="Extraction failed.", foreground="red")
            self._set_state(self.STATE_FILE_SELECTED)
            return

        self._data = data
        domain_count = len(data)
        subdomain_count = sum(len(d.get("sub_domains", [])) for d in data)
        self._status_label.config(
            text=f"Extracted {domain_count} domain(s), {subdomain_count} sub-domain(s).",
            foreground="black",
        )
        self._set_state(self.STATE_DATA_READY)

    def _on_save(self) -> None:
        if self._data is None:
            messagebox.showerror("Error", "No data to save. Please generate extraction first.")
            return

        path = filedialog.asksaveasfilename(
            title="Save JSON output",
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
            initialdir=self._last_save_dir,
        )
        if not path:
            return

        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(self._data, f, indent=2, ensure_ascii=False)
                f.write("\n")
        except Exception as exc:
            messagebox.showerror("Save Failed", f"Could not write JSON file.\n\n{exc}")
            return

        self._last_save_dir = os.path.dirname(path)
        self._status_label.config(text=f"Saved to {os.path.basename(path)}", foreground="black")
        self._set_state(self.STATE_SAVED)

    def _on_open_folder(self) -> None:
        # Prefer the directory of the last saved JSON; fall back to .docx directory
        if self._last_save_dir:
            target = self._last_save_dir
        elif self._file_path:
            target = os.path.dirname(self._file_path)
        else:
            messagebox.showinfo("Open Folder", "No folder available. Save a file first.")
            return

        try:
            if platform.system() == "Windows":
                os.startfile(target)  # type: ignore[attr-defined]
            else:
                subprocess.run(["xdg-open", target], check=True)
        except Exception as exc:
            messagebox.showerror("Error", f"Could not open folder.\n\n{exc}")


def main() -> None:
    root = tk.Tk()
    ExtractorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
