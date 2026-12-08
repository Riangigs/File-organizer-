# File Organizer

Tidy a messy folder (like Downloads) by sorting files into `Images/`, `Documents/`, `Code/`, etc. Supports a safe preview mode and one-command undo.

## What it demonstrates
- File-system automation with `pathlib` and `shutil`
- Safe design: `--dry-run`, collision handling (`file_1.ext`), and an undo log (JSON)
- A dictionary-driven rules table that is easy to customise
- Tests using temporary directories

## Requirements
Python 3.8+. No external packages.

## Usage
```bash
python organizer.py ~/Downloads --dry-run   # preview only
python organizer.py ~/Downloads             # do it
python organizer.py ~/Downloads --undo      # put everything back
```

## Run the tests
```bash
python -m unittest discover tests
```

## How it works
`category_for()` maps a file extension to a category via the `CATEGORIES` table (unknown types go to `Other`). `organize()` moves each top-level file, picks a non-clashing name with `unique_target()`, and writes `.organizer_log.json` listing every move. `undo()` reads that log, moves files back and removes empty category folders. Sub-folders and hidden files are never touched.

## Ideas to extend
Sort by date, watch a folder continuously, a config file for custom rules, a GUI.
