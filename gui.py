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
from tkinter import filedialog, messagebox

import customtkinter as ctk

from docx import Document

from main import extract, link, build_output


class ExtractorApp:
    """Main application window with a 4-button workflow state machine."""

    STATE_IDLE = "IDLE"
    STATE_FILE_SELECTED = "FILE_SELECTED"
    STATE_DATA_READY = "DATA_READY"
    STATE_SAVED = "SAVED"

    def __init__(self, root: ctk.CTk) -> None:
        self.root = root
        self.root.title("Extract-Checklist")
        self.root.minsize(520, 280)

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
        self.root.grid_columnconfigure(0, weight=1)
        self.root.grid_rowconfigure(0, weight=1)

        frame = ctk.CTkFrame(self.root, corner_radius=10)
        frame.grid(row=0, column=0, sticky="nsew", padx=16, pady=16)
        frame.grid_columnconfigure(1, weight=1)

        # -- Browse row --
        self._browse_btn = ctk.CTkButton(
            frame, text="Browse", width=100, command=self._on_browse
        )
        self._browse_btn.grid(row=0, column=0, padx=(0, 8), pady=(0, 8), sticky="w")

        self._path_label = ctk.CTkLabel(
            frame, text="No file selected", anchor="w", fg_color="transparent"
        )
        self._path_label.grid(row=0, column=1, padx=0, pady=(0, 8), sticky="ew")

        # -- Generate button --
        self._gen_btn = ctk.CTkButton(
            frame, text="Generate", command=self._on_generate
        )
        self._gen_btn.grid(row=1, column=0, columnspan=2, pady=4, sticky="ew")

        # -- Status label --
        self._status_label = ctk.CTkLabel(
            frame, text="Ready", anchor="w", fg_color="transparent"
        )
        self._status_label.grid(row=2, column=0, columnspan=2, pady=4, sticky="ew")

        # -- Save + Open Folder row --
        btn_row = ctk.CTkFrame(frame, fg_color="transparent")
        btn_row.grid(row=3, column=0, columnspan=2, pady=(8, 0), sticky="w")
        btn_row.grid_columnconfigure(1, weight=1)

        self._save_btn = ctk.CTkButton(
            btn_row, text="Save", width=100, command=self._on_save
        )
        self._save_btn.grid(row=0, column=0, padx=(0, 8))

        self._open_btn = ctk.CTkButton(
            btn_row, text="Open Folder", width=120, command=self._on_open_folder
        )
        self._open_btn.grid(row=0, column=1, padx=0)

    # ----------------------------------------------------------------
    # State management
    # ----------------------------------------------------------------
    def _update_buttons(self) -> None:
        """Enable/disable buttons based on current state."""
        state_disabled = "disabled"
        state_normal = "normal"

        base = self._open_btn  # any widget to check mode
        if self._state == self.STATE_IDLE:
            self._gen_btn.configure(state=state_disabled)
            self._save_btn.configure(state=state_disabled)
            self._open_btn.configure(state=state_disabled)

        elif self._state == self.STATE_FILE_SELECTED:
            self._gen_btn.configure(state=state_normal)
            self._save_btn.configure(state=state_disabled)
            self._open_btn.configure(state=state_disabled)

        elif self._state == self.STATE_DATA_READY:
            self._gen_btn.configure(state=state_normal)
            self._save_btn.configure(state=state_normal)
            self._open_btn.configure(state=state_normal)

        elif self._state == self.STATE_SAVED:
            self._gen_btn.configure(state=state_normal)
            self._save_btn.configure(state=state_normal)
            self._open_btn.configure(state=state_normal)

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
        self._path_label.configure(text=path)
        self._status_label.configure(text="File selected. Click Generate.")
        self._set_state(self.STATE_FILE_SELECTED)

    def _on_generate(self) -> None:
        if not self._file_path:
            messagebox.showerror("Error", "No file selected. Please browse for a .docx file first.")
            return

        if not os.path.isfile(self._file_path) or not self._file_path.lower().endswith(".docx"):
            messagebox.showerror("Error", f"Invalid file:\n{self._file_path}\n\nPlease select a valid .docx file.")
            self._set_state(self.STATE_IDLE)
            return

        self._status_label.configure(text="Extracting...")
        self.root.update_idletasks()

        try:
            doc = Document(self._file_path)
            domains = extract(doc)
            domains = link(domains)
            data = build_output(domains)
        except Exception as exc:
            messagebox.showerror("Extraction Failed", f"Could not extract data from the document.\n\n{exc}")
            self._status_label.configure(text="Extraction failed.")
            self._set_state(self.STATE_FILE_SELECTED)
            return

        self._data = data
        domain_count = len(data)
        subdomain_count = sum(len(d.get("sub_domains", [])) for d in data)
        self._status_label.configure(
            text=f"Extracted {domain_count} domain(s), {subdomain_count} sub-domain(s)."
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
        self._status_label.configure(text=f"Saved to {os.path.basename(path)}")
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
    ctk.set_appearance_mode("System")  # auto light/dark
    ctk.set_default_color_theme("green")
    root = ctk.CTk()
    ExtractorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
