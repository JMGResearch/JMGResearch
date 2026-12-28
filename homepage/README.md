# How the homepage works

`README.md` at the top of this repository is the page on [github.com/JMGResearch](https://github.com/JMGResearch).
Change its text there, like in any other file.

Four parts of it fill themselves in: the cards, the status table, the numbers and "What is new". They stand
between lines such as `<!-- status -->` and `<!-- /status -->`. Text between these lines is overwritten. To
remove a part for good, delete it together with its two lines.

| File | What it is |
|---|---|
| `build.py` | Reads the toolkits and fills in `README.md`. The list `TOOLKITS` at the top holds the text of the cards |
| `pictures.py` | Draws the pictures in `assets/`, each for the light and the dark theme |
| `letters.json` | Outlines of the letters in the pictures: Barlow, under the [SIL Open Font License](FONT-LICENSE.txt) |
| `test_homepage.py` | Tests. They run before every refresh, and a failed test stops it |

## Common changes

- **A new toolkit:** add an entry to `TOOLKITS` in `build.py`, and its commands under "Start" in `README.md`.
- **A line under "What is new":** put the version number in the commit message of the toolkit, like
  `Thor Triage 2.3.2: all scripts show the same version`.
- **Refresh right now:** Actions > homepage > Run workflow. Otherwise it happens four times a day.

GitHub switches the schedule off after 60 days without any change here. The page then stays as it is. To
switch it on again: Actions > homepage > Enable workflow.

## Look at a change first

With the toolkits next to this repository on your computer:

```bash
python3 homepage/build.py --from ..
python3 -m unittest discover -s homepage
```
