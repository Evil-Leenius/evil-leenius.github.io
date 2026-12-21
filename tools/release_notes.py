#!/usr/bin/env python3
"""Builds Sprout's release notes file, sprout/changes.json, and works out the next version number (see sprout/CHANGES.md).

Nobody edits sprout/changes.json by hand. Each change that people will notice gets a small note, one file in sprout/unreleased/.
This tool gathers the notes into the entry for the next release, numbers it by semantic versioning (MAJOR.MINOR.PATCH, semver.org),
and on release dates it and clears the notes.

  tools/release_notes.py add --bump minor --heading New --title "..." --text "..."     write a note, then build
        [--id a-short-name] [--card-title "..." --card-body "..." --card-picture scene:jungle]   ... and put it on a card in the app
  tools/release_notes.py build [--greeting "..."]    rebuild the next release's entry from the notes
  tools/release_notes.py build --check               exit 1 when sprout/changes.json is not what the notes build
  tools/release_notes.py version                     print the next version, or the newest released one when there are no notes
  tools/release_notes.py release [--date 2027-01-15] date the next release (today when no date is given) and delete its notes

Exit codes: 0 done, 1 --check found a difference, 2 something is wrong with a note or the file.
"""
import argparse, datetime, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUMPS = ("patch", "minor", "major")                 # weakest first
HEADINGS = ("New", "Improved", "Fixed")             # the order they appear on the page
SCENES = ("snowy", "village", "islands", "cherry", "desert", "jungle", "canyons", "mushrooms", "caves")
GREETING = "I\u2019ve been busy at the forge!"
MOST_CARDS = 5


class Problem(Exception):
    pass


def parse(version):
    """'1.1' and '1.1.0' are both (1, 1, 0)."""
    if not re.fullmatch(r"\d+(\.\d+){0,2}", str(version)):
        raise Problem(f"'{version}' is not a version number like 1.2.3")
    parts = [int(p) for p in str(version).split(".")]
    return tuple(parts + [0] * (3 - len(parts)))


def bumped(version, bump):
    major, minor, patch = parse(version)
    if bump == "major":
        return f"{major + 1}.0.0"
    if bump == "minor":
        return f"{major}.{minor + 1}.0"
    return f"{major}.{minor}.{patch + 1}"


def text_of(value, what, where):
    if not isinstance(value, str) or not value.strip():
        raise Problem(f"{where}: {what} is missing")
    return value.strip()


def read_notes(folder):
    """Every note in the folder, in the order they will appear: by 'order' (100 when not given), then by name."""
    notes = []
    for path in sorted(folder.glob("*.json")) if folder.is_dir() else []:
        where = str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path)
        try:
            note = json.loads(path.read_text(encoding="utf-8"))
        except ValueError as error:
            raise Problem(f"{where}: not JSON ({error})")
        if not isinstance(note, dict):
            raise Problem(f"{where}: not a note")
        unknown = set(note) - {"bump", "heading", "title", "text", "highlight", "order"}
        if unknown:
            raise Problem(f"{where}: unknown field {sorted(unknown)[0]}")
        if note.get("bump") not in BUMPS:
            raise Problem(f"{where}: bump must be one of {', '.join(BUMPS)}")
        if note.get("heading") not in HEADINGS:
            raise Problem(f"{where}: heading must be one of {', '.join(HEADINGS)}")
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", path.stem):
            raise Problem(f"{where}: name the file in lower case letters, digits and hyphens")
        item = {}
        if note.get("title") is not None:
            item["title"] = text_of(note["title"], "title", where)
        item["text"] = text_of(note.get("text"), "text", where)
        card = None
        if note.get("highlight") is not None:
            h = note["highlight"]
            if not isinstance(h, dict) or set(h) - {"picture", "title", "body"}:
                raise Problem(f"{where}: highlight takes picture, title and body")
            picture = text_of(h.get("picture"), "highlight picture", where)
            if not (picture.startswith("image:") and len(picture) > 6) and picture not in [f"scene:{s}" for s in SCENES]:
                raise Problem(f"{where}: picture must be image:<name> or scene:<one of {', '.join(SCENES)}>")
            card = {"id": path.stem, "picture": picture, "title": text_of(h.get("title"), "highlight title", where),
                    "body": text_of(h.get("body"), "highlight body", where)}
        order = note.get("order", 100)
        if not isinstance(order, int) or isinstance(order, bool):
            raise Problem(f"{where}: order must be a whole number")
        notes.append({"name": path.stem, "order": order, "bump": note["bump"], "heading": note["heading"], "item": item, "card": card, "path": path})
    notes.sort(key=lambda n: (n["order"], n["name"]))
    return notes


def read_file(path):
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise Problem(f"{path}: {error}")
    if data.get("format") != 1 or not isinstance(data.get("releases"), list):
        raise Problem(f"{path}: not a format 1 release notes file")
    parse(data.get("baseline", "0.0.0"))
    for release in data["releases"]:
        parse(release.get("version"))
    return data


def built(data, notes, greeting=None):
    """The file with the next release's entry rebuilt from the notes. Released entries (the ones with a date) are never touched."""
    released = [r for r in data["releases"] if r.get("date")]
    waiting = [r for r in data["releases"] if not r.get("date")]
    if len(waiting) > 1:
        raise Problem("more than one release without a date")
    for newer, older in zip(released, released[1:]):
        if parse(newer["version"]) <= parse(older["version"]):
            raise Problem(f"released versions are not newest first at {newer['version']}")
    result = {"format": 1, "baseline": data.get("baseline", "0.0.0"), "releases": list(released)}
    if not notes:
        return result
    last = released[0]["version"] if released else result["baseline"]
    bump = max((n["bump"] for n in notes), key=BUMPS.index)
    cards = [n["card"] for n in notes if n["card"]]
    if len(cards) > MOST_CARDS:
        raise Problem(f"{len(cards)} notes ask for a card; the app shows {MOST_CARDS} at most")
    entry = {
        "version": bumped(last, bump),
        "date": "",
        "greeting": greeting or (waiting[0].get("greeting") if waiting else None) or GREETING,
        "highlights": cards,
        "changes": [{"heading": h, "items": [n["item"] for n in notes if n["heading"] == h]} for h in HEADINGS if any(n["heading"] == h for n in notes)],
    }
    result["releases"].insert(0, entry)
    return result


def as_text(data):
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


def main(arguments=None):
    parser = argparse.ArgumentParser(description="Builds sprout/changes.json from the notes in sprout/unreleased/.")
    parser.add_argument("--file", type=Path, default=ROOT / "sprout" / "changes.json", help=argparse.SUPPRESS)
    parser.add_argument("--notes", type=Path, default=ROOT / "sprout" / "unreleased", help=argparse.SUPPRESS)
    commands = parser.add_subparsers(dest="command", required=True)
    add = commands.add_parser("add")
    add.add_argument("--bump", required=True, choices=BUMPS)
    add.add_argument("--heading", required=True, choices=HEADINGS)
    add.add_argument("--text", required=True)
    add.add_argument("--title")
    add.add_argument("--id")
    add.add_argument("--order", type=int)
    add.add_argument("--card-title")
    add.add_argument("--card-body")
    add.add_argument("--card-picture")
    build = commands.add_parser("build")
    build.add_argument("--check", action="store_true")
    build.add_argument("--greeting")
    commands.add_parser("version")
    release = commands.add_parser("release")
    release.add_argument("--date")
    options = parser.parse_args(arguments)
    try:
        if options.command == "add":
            name = options.id or re.sub(r"[^a-z0-9]+", "-", (options.title or options.text).lower()).strip("-")[:40].strip("-")
            path = options.notes / f"{name}.json"
            if path.exists():
                raise Problem(f"{path} already exists: pass another --id")
            note = {"bump": options.bump, "heading": options.heading}
            if options.title:
                note["title"] = options.title
            note["text"] = options.text
            if options.order is not None:
                note["order"] = options.order
            card = (options.card_picture, options.card_title, options.card_body)
            if any(card):
                if not all(card):
                    raise Problem("a card needs --card-picture, --card-title and --card-body")
                note["highlight"] = {"picture": options.card_picture, "title": options.card_title, "body": options.card_body}
            options.notes.mkdir(parents=True, exist_ok=True)
            path.write_text(as_text(note), encoding="utf-8")
            try:
                result = built(read_file(options.file), read_notes(options.notes))
            except Problem:
                path.unlink()
                raise
            options.file.write_text(as_text(result), encoding="utf-8")
            print(f"noted in {path.name}; the next release is {result['releases'][0]['version']}")
            return 0
        data = read_file(options.file)
        notes = read_notes(options.notes)
        result = built(data, notes, getattr(options, "greeting", None))
        if options.command == "version":
            print(result["releases"][0]["version"] if result["releases"] else ".".join(map(str, parse(result["baseline"]))))
            return 0
        if options.command == "build":
            if options.check:
                if as_text(result) == options.file.read_text(encoding="utf-8"):
                    print(f"{options.file.name} is what the notes build")
                    return 0
                print(f"{options.file.name} is not what the notes build: run tools/release_notes.py build")
                return 1
            options.file.write_text(as_text(result), encoding="utf-8")
            print(f"built; the next release is {result['releases'][0]['version']}" if notes else "built; nothing is waiting for release")
            return 0
        if not notes:
            raise Problem("there are no notes in sprout/unreleased/, so there is nothing to release")
        date = options.date or datetime.datetime.now(datetime.timezone.utc).date().isoformat()
        try:
            datetime.date.fromisoformat(date)
        except ValueError:
            raise Problem(f"'{date}' is not a date like 2027-01-15")
        result["releases"][0]["date"] = date
        options.file.write_text(as_text(result), encoding="utf-8")
        for note in notes:
            note["path"].unlink()
        print(f"released {result['releases'][0]['version']} on {date}; {len(notes)} notes cleared")
        return 0
    except Problem as problem:
        print(f"release notes: {problem}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
