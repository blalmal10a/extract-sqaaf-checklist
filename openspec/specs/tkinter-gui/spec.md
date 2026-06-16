# tkinter-gui Specification

## Purpose

Provide a desktop GUI (tkinter) that wraps the existing `main.py` extraction logic for users who prefer a visual interface over CLI.

## Requirements

### Requirement: File selection

The GUI SHALL provide a "Browse" button that opens a file dialog filtered to `.docx` files.

The GUI SHALL display the selected file path in a label after selection.

#### Scenario: Selecting a file

- GIVEN the GUI is open and idle
- WHEN the user clicks "Browse"
- THEN a file dialog for `.docx` files opens
- WHEN a file is selected
- THEN the path is displayed and the Generate button becomes enabled

### Requirement: Extraction trigger

The GUI SHALL provide a "Generate" button that runs the extraction pipeline (`extract()` → `link()` → `build_output()`).

The GUI SHALL display a status message on completion showing the number of domains extracted.

The GUI SHALL catch and display errors in a message box.

#### Scenario: Successful extraction

- GIVEN a `.docx` file is selected
- WHEN the user clicks "Generate"
- THEN the extraction pipeline runs
- AND the result is stored in memory
- AND the status shows "Extracted N domains"
- AND Save and Open Folder buttons become enabled

#### Scenario: Extraction failure

- GIVEN a broken or invalid `.docx` file is selected
- WHEN the user clicks "Generate"
- THEN an error message box is shown
- AND the GUI returns to FILE_SELECTED state

### Requirement: Save output

The GUI SHALL provide a "Save" button that opens a "Save As" dialog with `.json` default extension.

The GUI SHALL write the extracted JSON data to the chosen path.

#### Scenario: Saving JSON

- GIVEN extraction is complete
- WHEN the user clicks "Save"
- THEN a save dialog opens
- WHEN the user chooses a path
- THEN the JSON is written to disk
- AND the output directory is remembered for "Open Folder"

### Requirement: Open output folder

The GUI SHALL provide an "Open Folder" button that opens the directory of the last-saved JSON file.

The GUI SHALL use platform-appropriate methods: `os.startfile()` on Windows, `xdg-open` on Linux.

### Requirement: State machine

The GUI SHALL implement the following state machine:

```
IDLE → [browse] → FILE_SELECTED
FILE_SELECTED → [generate] → DATA_READY
FILE_SELECTED → [generate fail] → IDLE
DATA_READY → [save] → SAVED
```

Button states SHALL be toggled (`normal`/`disabled`) based on the current state.

### Requirement: Cross-platform

The GUI SHALL work on Windows, macOS, and Linux without platform-specific code beyond folder opening.

### Requirement: No changes to main.py

The GUI SHALL import extraction functions from `main.py` and SHALL NOT duplicate or modify the extraction logic.
