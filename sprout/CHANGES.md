# Sprout's release notes: one file

`sprout/changes.json` is the single place Sprout's release notes are written. Three things read it:

- **This website.** `sprout/changes/index.html` draws the change log page from it in the browser.
- **The Swift app** (SeedSprout) and **the Unity app** (Sprout.Unity). Each keeps a copy inside the app, taken when the app is built, and shows the `highlights` of its own version in "What's new". The apps never download it while running.

## The file

`releases` is newest first. Each release has:

| Field | What it is |
|---|---|
| `version` | The app version, as in the project settings (`"1.1"`, `"1.0.3"`). |
| `date` | The day it was released, as `"2027-01-15"`. Leave `""` until then: the page says "Coming in the next update". |
| `greeting` | What the blacksmith says in his bubble in the app. |
| `highlights` | The cards the app shows, five at most: `id` (unique within the release), `picture`, `title`, `body`. A release with no highlights shows nothing in the app. |
| `changes` | Everything, for the page: groups with a `heading` ("New", "Fixed") and `items`, each a `text` with an optional bold `title`. |

`picture` is `scene:<name>` for one of the landscapes the app draws itself (`snowy`, `village`, `islands`, `cherry`, `desert`, `jungle`, `canyons`, `mushrooms`, `caves`), or `image:<name>` for a picture that has been added to both apps under that name.

Text is plain text: no HTML or Markdown.

## Changing it

1. Edit `sprout/changes.json` here and merge it.
2. In each app's repository run `Tools/sync_changes.sh`, which copies the published file into the app, and commit the copy. `Tools/sync_changes.sh --check` says whether a copy is out of date; the Swift app's `Tools/check_build.sh` runs it.

`format` is 1. Raise it only for a change the apps in people's hands could not read; they only ever read their own bundled copy, so adding fields is safe.
