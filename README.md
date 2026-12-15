# Lost Adventurer — browser survival game

A Python/HTML adaptation of Benjamin Koller's 2020 Java text adventure, with an interactive browser interface, resource gathering, crafting, random encounters, branching day-one story, survival stats and a rescue objective.

The published game runs its Python engine in a Pyodide Web Worker on the
visitor's device. GitHub Pages serves the interface and Python source at
https://bdkoller.github.io/personal/projects/lost-adventurer/index.html.
The website builds this repository during deployment, using the same static
hosting approach as Tsunami Simulation Lab. No Render service is required.

## Run the browser edition locally

With Python 3.10 or newer, open a terminal in this folder and run:

```bash
python tools/build_browser.py
python -m http.server 8000 --bind 127.0.0.1 --directory build/browser
```

Open **http://127.0.0.1:8000/index.html**. The build uses only Python's standard
library; no packages need to be installed. Serve the files over HTTP instead
of opening the HTML directly. The first visit downloads Pyodide from a CDN.
Stop the local static server with **Ctrl+C**.

For GitHub setup and publishing commands, see [BROWSER_DEPLOYMENT.md](BROWSER_DEPLOYMENT.md).

## Optional local Flask edition

1. Install Python 3.10 or newer.
2. Open a terminal in this folder.
3. (Optional) Set up a virtual environment: `python -m venv .venv` and activate it.
4. Install requirements: `python -m pip install -r requirements.txt`
5. Start: `python app.py`
6. Open **http://127.0.0.1:5000** in a browser.

The server binds to **localhost only**; it is not published online. Stop the server with **Ctrl+C**.

## How to play

Follow the opening story choices through the first afternoon and evening. The first sleep choice arrives no earlier than **22:00**, so even a short sleep carries into Day 2. Then gather resources, explore, hunt, craft and rest. **To win**, discover the ranger lookout by exploring, then light **three signal fires**, each costing eight wood and two coal. Health reaching zero ends the run.

The clock advances when you perform an activity or sleep, including during the opening story. Midnight advances the calendar day. You can stay awake for at most **20 hours** between sleeps. The menus show how long each activity takes, and activities that would exceed the limit are unavailable until you sleep. Reaching the limit makes sleeping your only available move. Crafting uses time and materials instead of a daily crafting allowance.

Basic activities take 15 to 120 minutes. Resting takes **2.5 hours** to recover up to **8 health**. Exploration takes **3 hours**, tending each rescue signal takes **4 hours**, and major crafting projects can take up to **4 hours**. Hunger falls by 2 per hour awake and 1 per hour asleep.

Food stores track **cattails**, **raw meat**, and **cooked meat** separately. Daily gathering and hunting add to those stores. **Cook raw meat** uses a campfire and 30 minutes to turn one portion of raw meat into one portion of cooked meat, ready for later. Hover, focus, or click **Eat food** in Daily Moves to reveal the three food choices; click a food type to eat it. Each meal takes 15 minutes and uses up to five cattail stalks or one portion of meat. Raw meat can cause sickness; cooked meat is more filling. The opening dinner choices still include preparing and eating the rabbit or cattails you find.

Hover or focus **Sleep** inside Daily Moves, use the slider to choose **4–9 hours**, then click Sleep. The slider shows the duration and wake-up time without revealing health effects. After waking, a randomly selected journal passage describes how the rest felt; your survivor status reflects the result. Each sleep duration has several possible passages. Sleep resets time awake. A campfire, shelter, and warm clothing help protect you while you rest.

Crafting costs, activity durations, sleep effects, equipment, and descriptions live in `items.py`. Journal narration inspired by `original_java.txt` lives in `dialogue.py`, with connected passages adapted to the current clock, choices, and outcomes. Rules, encounters, and story logic live in `engine.py`. `browser_runtime.py` handles browser snapshots and shares action handling with the optional Flask HTTP layer in `app.py`. `templates/index.html` and `static/` make up the same UI in both editions.

## Saving

Progress autosaves after every successful move in this browser. Refreshing the page or reopening the site automatically continues the latest journey after the game loads.

**Save** keeps a separate checkpoint. **Load** restores that checkpoint without replacing it, so you can replay from it. Starting a new journey replaces the autosave but keeps your checkpoint until you press Save again. The opening screen also offers Continue and Load Saved Checkpoint when those saves exist.

Saves belong to this browser profile and site address. Other visitors have independent saves. Clearing the site's browser data deletes them; private browsing, another browser/device, or a different site address does not share them. If browser storage is blocked or full, the game reports the failure and keeps the current journey playable in the open page. Failed loads keep both existing saved copies.

In the browser edition, snapshots are versioned JSON stored in localStorage.
The worker restores the current snapshot for each action and returns the next
snapshot. Python runs locally on the visitor's device, and game actions and
saves are not sent to a backend. Autosaves and checkpoints use separate keys
from the optional Flask edition.

Saves from `lost-adventurer.onrender.com` do not automatically transfer to
`bdkoller.github.io`: browser storage belongs to the original site, and the
old Flask snapshots were signed by its server. The new hosting starts with
its own independent saves.

The optional Flask edition still signs its browser snapshots. Only that
edition uses **LOST_ADVENTURER_SECRET**; keep the value unchanged if you retain
an existing Flask deployment. GitHub Pages does not need this secret or Flask.

Existing `saves/save.json` files are left untouched as legacy backups. The app no longer reads or writes that shared save slot.

## Notes

The supplied 2020 original implemented the opening day but left its subsequent chapters, crafting, building and daily actions unfinished. This adaptation preserves the important branching choices and design (bear encounters, corpse, shelter, cattails, rabbit hunting, wolf attacks, resources/skills), but **adds original gameplay** to make an end-to-end playable game. The rescue-signal objective is a new, shorter replacement for the original planned chapter-five rescue storyline.

The browser edition downloads Pyodide 0.28.2 from jsDelivr, matching the tsunami
lab's current runtime. It needs no third-party Python packages. Google Fonts
are optional cosmetic assets; the UI falls back to local system fonts if they
are unavailable. A fresh visit needs network access to load the app and runtime;
the game does not install an offline cache.
