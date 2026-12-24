# Sprout's release notes: one file

`sprout/changes.json` holds Sprout's release notes, and it is **built, never edited by hand**: `tools/release_notes.py` makes it from one small note per change (in `sprout/unreleased/`) and numbers each release. Three things read the file:

- **This website.** `sprout/changes/index.html` draws the change log page from it in the browser.
- **The Swift app** (SeedSprout) and **the Unity app** (Sprout.Unity). Each keeps a copy inside the app, taken when the app is built, and shows the `highlights` of its own version in "What's new". The apps never download it while running.

## Version numbers: semantic versioning

Decided 21 Dec 2026: Sprout's versions follow semantic versioning, `MAJOR.MINOR.PATCH` (semver.org), and the tool works the number out. Each note says how big its change is, and the next release takes the biggest:

| `bump` | When | 1.0.2 becomes |
|---|---|---|
| `patch` | A fix or a small polish. Nothing new to find. | 1.0.3 |
| `minor` | Something new: a feature, a kind of world, a building, a setting. Everything from before still works. | 1.1.0 |
| `major` | Something people relied on no longer works as it did: worlds or saved data from before need converting, or a feature is removed. | 2.0.0 |

Both apps carry the same version number: the Swift app and the Unity app are one product, and each app's `Tools/sync_changes.sh` sets the app's version to the newest release in this file.

## A note for each change

Whoever makes a change that people will notice adds a note for it, in the same piece of work:

```
tools/release_notes.py add --bump minor --heading New --title "The temple’s hidden vault." \
    --text "Jungle temple cities now hide a treasure vault, with a trail of clues that leads you to it."
```

That writes `sprout/unreleased/<name>.json` and rebuilds `sprout/changes.json`. A note has:

| Field | What it is |
|---|---|
| `bump` | `patch`, `minor` or `major`, as above. |
| `heading` | The group on the page: `New`, `Improved` or `Fixed`. |
| `text` | One or two plain sentences, written for players. |
| `title` | Optional, shown in bold before the text. |
| `highlight` | Optional: `picture`, `title` and `body` for a card in the app's "What's new". Only the main changes get one, five at most in a release (`--card-picture`, `--card-title`, `--card-body`). |
| `order` | Optional whole number; lower comes first. Without it notes are in name order after the ordered ones (it counts as 100). |

A change nobody would notice (a refactor, a test, a tool) gets no note and does not change the version.

Editing a note by hand is fine; run `tools/release_notes.py build` afterwards. `build --check` exits 1 when the file is not what the notes build. `build --greeting "..."` changes what the blacksmith says for the next release.

## Releasing

1. `tools/release_notes.py release` (or `--date 2027-01-15`) on the day the update goes out. It dates the entry and deletes the notes; the next note starts the following version.
2. Merge here, which publishes the page.
3. In each app's repository run `Tools/sync_changes.sh` and commit. It copies the published file into the app and sets the app's version number. `Tools/sync_changes.sh --check` fails when the copy or the version is out of date; the Swift app's `Tools/check_build.sh` runs it.

Step 3 is also run whenever a note changes the next version, so the apps being built always carry the number they will ship with. The build number (the count the stores need raised for every upload) is not managed here.

## The file

`baseline` is the version that was in the stores before the first release listed here; the first version number is counted from it. `releases` is newest first. Each release has:

| Field | What it is |
|---|---|
| `version` | The app version, three numbers (`"1.1.0"`). |
| `date` | The day it was released, as `"2027-01-15"`. `""` until it is released (there is at most one such entry, the next release): the page says "Coming in the next update". |
| `greeting` | What the blacksmith says in his bubble in the app. |
| `highlights` | The cards the app shows, five at most: `id` (unique within the release), `picture`, `title`, `body`. A release with no highlights shows nothing in the app. |
| `changes` | Everything, for the page: groups with a `heading` ("New", "Fixed") and `items`, each a `text` with an optional bold `title`. |

`picture` is `scene:<name>` for one of the landscapes the app draws itself (`snowy`, `village`, `islands`, `cherry`, `desert`, `jungle`, `canyons`, `mushrooms`, `caves`), or `image:<name>` for a picture that has been added under that name to both apps (the Swift asset catalogue, and the Unity app's `Resources/Art`) and to this site as `sprout/changes/img/<name>.jpg` (1360 by 800), which the change log page shows above the release's list.

Text is plain text: no HTML or Markdown.

`format` is 1. Raise it only for a change the apps in people's hands could not read; they only ever read their own bundled copy, so adding fields is safe.
