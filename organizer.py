"""File Organizer - sort a messy folder into category sub-folders (with dry-run and undo)."""
import argparse
import json
import shutil
import sys
from pathlib import Path

CATEGORIES = {
    "Images": {".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg", ".bmp"},
    "Documents": {".pdf", ".doc", ".docx", ".txt", ".md", ".odt", ".rtf"},
    "Spreadsheets": {".xls", ".xlsx", ".csv", ".ods"},
    "Presentations": {".ppt", ".pptx", ".odp"},
    "Audio": {".mp3", ".wav", ".flac", ".m4a"},
    "Video": {".mp4", ".mkv", ".mov", ".avi"},
    "Archives": {".zip", ".tar", ".gz", ".rar", ".7z"},
    "Code": {".py", ".js", ".html", ".css", ".java", ".c", ".cpp", ".json"},
}
LOG_NAME = ".organizer_log.json"


def category_for(path):
    ext = path.suffix.lower()
    for cat, exts in CATEGORIES.items():
        if ext in exts:
            return cat
    return "Other"


def unique_target(target):
    """Return a path that doesn't exist yet by appending _1, _2, ..."""
    if not target.exists():
        return target
    i = 1
    while True:
        cand = target.with_name(f"{target.stem}_{i}{target.suffix}")
        if not cand.exists():
            return cand
        i += 1


def organize(folder, dry_run=False):
    folder = Path(folder)
    if not folder.is_dir():
        raise NotADirectoryError(folder)
    moves = []
    for f in sorted(folder.iterdir()):
        if not f.is_file() or f.name == LOG_NAME or f.name.startswith("."):
            continue
        dest_dir = folder / category_for(f)
        dest = unique_target(dest_dir / f.name)
        moves.append((f, dest))
        if not dry_run:
            dest_dir.mkdir(exist_ok=True)
            shutil.move(str(f), str(dest))
    if moves and not dry_run:
        log = [[str(s), str(d)] for s, d in moves]
        (folder / LOG_NAME).write_text(json.dumps(log, indent=2))
    return moves


def undo(folder):
    folder = Path(folder)
    log_file = folder / LOG_NAME
    if not log_file.exists():
        return 0
    count = 0
    for src, dest in json.loads(log_file.read_text()):
        src, dest = Path(src), Path(dest)
        if dest.exists():
            shutil.move(str(dest), str(src))
            count += 1
    log_file.unlink()
    for d in folder.iterdir():  # remove now-empty category folders
        if d.is_dir() and d.name in {*CATEGORIES, "Other"} and not any(d.iterdir()):
            d.rmdir()
    return count


def main(argv=None):
    p = argparse.ArgumentParser(description="Organize files into folders by type")
    p.add_argument("folder")
    p.add_argument("--dry-run", action="store_true", help="show what would happen")
    p.add_argument("--undo", action="store_true", help="revert the last run")
    a = p.parse_args(argv)
    try:
        if a.undo:
            print(f"Restored {undo(a.folder)} file(s)")
        else:
            moves = organize(a.folder, a.dry_run)
            for s, d in moves:
                print(f"{'[dry-run] ' if a.dry_run else ''}{s.name} -> {d.parent.name}/{d.name}")
            print(f"{len(moves)} file(s) {'would be ' if a.dry_run else ''}moved")
    except NotADirectoryError as e:
        print(f"Error: not a folder: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
