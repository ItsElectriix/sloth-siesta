# Sloth Siesta

An ad-free sloth logic puzzle for Android 7 and newer. Put one sleepy sloth in every tree, row and column, with no two touching.

[Download the latest APK](https://github.com/ItsElectriix/sloth-siesta/raw/main/SlothSiesta.apk)

## How updates work

The app reads `version.json` each time it opens.

- `game`: number of the newest game file. The app fetches `game-N.html`, checks `game-N.sig` against its own signing key, and swaps it in. Levels are kept.
- `loud`: the last game number that gets an "Update needed" message. A higher `game` than this is a quiet fix, which downloads in the background and starts next time.
- `code`: version code of the newest `SlothSiesta.apk`. This only goes up when the app itself changes, and then the APK has to be installed over the old one.

Changing `release.json` makes a new entry on the Releases tab. Small updates and quiet fixes leave it alone.

## Making an update

1. Change the game in `game/index.html`.
2. In `version.json`, raise `game` by one and set `name` and `notes`. Raise `loud` to match, unless it's a quiet fix.
3. Run `python3 build.py game`, or `python3 build.py apk` with `code` raised if anything in `app/` changed.
4. For a full release, update `release.json` as well.

The signing key is private and must never be added to this repo.
