# Simulation-guided video generation: supplementary results

Supplementary material for the manuscript "A Simulation Is Worth a Thousand Prompts: A Technological Solution for Using AI-Generated Video in Physics Teaching" (under review).

Ofek Levy, Department of Physics, The Open University of Israel, Raanana, Israel. Yossi Ben-Zion, Department of Physics, Bar-Ilan University, Ramat Gan, Israel. Corresponding author: benzioy@biu.ac.il

The study asks whether current video generators film the true outcome of five classroom mechanics demonstrations (four with a counter-intuitive outcome, one control). Three models made each scene three times from a text prompt alone and three times with a plain simulation clip attached as a motion reference: 90 generated clips. The two authors judged each clip as right, right with a flaw, or wrong, each working alone, in random order and without being told how the clip was made. The verdicts in this repository are the joint ones, agreed after the independent round.

| | Right | Right with a flaw | Wrong |
|---|---|---|---|
| Text only (45 clips) | 7 | 7 | 31 |
| With simulation reference (45 clips) | 39 | 1 | 5 |

## Contents

```
index.html                 results page (open in a browser)
assets/style.css           page styles
assets/app.js              playback, deep links, copy buttons, synced compare view
data/scores.json           one record per generated clip
data/scores.csv            the same table as CSV
references/<system>.mp4    the 5 simulation renders used as motion references (+ .jpg poster)
clips/<system>/<condition>_<model>_r<round>.mp4    the 90 generated clips (+ .jpg poster)
```

All 90 generated clips and the 5 simulation references are in this repository.

### File naming

- `<system>`: `slinky-drop`, `newtons-cradle_two` (two balls lifted), `drop-vs-shoot` (one ball dropped, one shot sideways at the same moment), `loop-the-loop_low` (ball released too low to complete the loop), `cart-mass` (hanging ball in a box on wheels that speeds up then brakes; the control).
- `<condition>`: `text` = text prompt only; `reference` = the same prompt with the simulation clip attached as a motion reference.
- `<model>`: `kling` = Kling 4.0, `seedance` = Seedance 2.5 Flash, `omni` = Gemini Omni 1.2 Flash.
- `<round>`: `r1`, `r2`, `r3` (three independent generations per model, system and condition).

### Data fields

`system`, `condition` (`text` | `reference`), `model`, `round` (1 to 3), `verdict` (`right` | `flawed` | `wrong`, where `flawed` means right with a flaw), `note` (what was seen in the clip), `file` (path of the clip).

## How to view

The page is static HTML with relative links and no external resources. Open `index.html` in a browser, or serve the folder locally:

```
python3 -m http.server 8000
```

and visit `http://localhost:8000/`. Videos load only when played (click, or hover with a mouse). Use **Compare** on any round to play the simulation reference, the text-only clip and the with-reference clip side by side in sync, at 1x, 0.5x or 0.25x speed.

## Links to single clips

Every clip has a stable address: `index.html#<system>/<condition>/<model>/r<round>`, for example `#drop-vs-shoot/text/seedance/r1`. Opening it scrolls to the clip and plays it in the Compare view beside the simulation and the other condition of the same round. `#<system>` (for example `#loop-the-loop_low`) opens a system's section.
