# Lost Adventurer on GitHub Pages

The public game address is:

https://bdkoller.github.io/personal/projects/lost-adventurer/index.html

Lost Adventurer uses the tsunami lab's hosting approach: a static application
built from its source repository and published inside `bdkoller.github.io`.
The same game interface runs `engine.py` in a Pyodide Web Worker, so the
published game needs no Flask server, Render service, or backend secret.

## Files and repositories

- `engine.py`, `items.py`, and `dialogue.py` remain the game implementation.
- `browser_runtime.py` creates games, applies actions, and restores browser
  snapshots using the Python standard library. The optional Flask app shares
  its game-creation and action-handling functions.
- `templates/index.html` and `static/game.js` retain the existing interface.
  The static build selects browser execution; Flask selects its HTTP API.
- `static/browser_runtime.mjs` starts a module worker and manages requests.
  `static/game_worker.mjs` loads Pyodide and the published Python modules.
- `tools/build_browser.py` writes `index.html`, `app.html`, `static/`, `python/`,
  `runtime.json`, and `build-info.json` to `build/browser` by default. Its
  `--out` argument selects a different destination. It needs no pip packages.
- `web/index.html` is the full-window entry page. Like the tsunami lab entry,
  it displays same-origin `app.html` while preserving the public address.
- The **website repository's** `.github/workflows/pages.yml` checks out the
  two app repositories and builds both into one complete Pages artifact.

Migration changes belong in `lost_adventurer` and `bdkoller.github.io`.
No changes are needed in `GPGN436-Final-Project`. Its existing tsunami build
continues to be used by the website workflow.

## Publish the migration

These commands are for PowerShell and assume the existing `main` branches.
They stage only files used by this migration. Commit the game first so the
website workflow can download its browser build files.

1. Commit and push **bdkoller/lost_adventurer**:

   ```powershell
   cd C:\Daten\Code\lost_adventurer
   git add .gitignore README.md BROWSER_DEPLOYMENT.md app.py browser_runtime.py engine.py templates/index.html static/game.js static/browser_runtime.mjs static/game_worker.mjs tools/build_browser.py web/index.html
   git commit -m "Run Lost Adventurer in the browser with Pyodide"
   git push origin main
   ```

2. In **bdkoller/bdkoller.github.io > Settings > Pages**, set
   **Build and deployment > Source** to **GitHub Actions**. This is the
   website repository's setting. Lost Adventurer does not need its own
   Pages site. See [GitHub's custom workflow instructions](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages).

3. Commit and push the prepared **website** files:

   ```powershell
   cd C:\Daten\Benjamin\Website\bdkoller.github.io
   git add .github/workflows/pages.yml personal/projects/lost-adventurer/index.html README.md
   git commit -m "Publish Lost Adventurer alongside the tsunami lab"
   git push origin main
   ```

4. In the website repository's **Actions** tab, open
   **Deploy website with browser apps**. The `build` job checks out both app
   repositories, builds the tsunami lab and Lost Adventurer at their existing
   paths, and uploads the complete website. The `deploy` job publishes it.

5. When both jobs succeed, open the public game address above and refresh
   the page. The Personal Projects card already links there. The address
   stays on `bdkoller.github.io`; it no longer redirects to Render.

The prepared checkouts expect public source repositories, including
`bdkoller/lost_adventurer`, and the existing tsunami browser source on its
`main` branch. For public sources, no cross-repository token or additional
secret is required. A private source repository would need an explicitly
authorized read token in the corresponding checkout step.

Do not commit `build/browser` or copy generated files into the website source.
Actions produces those files at deployment time. Publishing directly from a
branch, or pushing only the entry page, will leave `app.html` unavailable.
After you have confirmed the Pages game works, you can retire its Render service.

## Publish later game changes

Push the updated game source to `lost_adventurer/main`, then open
**bdkoller.github.io > Actions > Deploy website with browser apps > Run workflow**.
Choose website branch `main` and leave both `simulator_ref` and `adventurer_ref`
at `main`. Each source ref can instead be a branch, tag, or commit when needed.

A push to the website's `main` also rebuilds both apps automatically. A push
only to an app repository does not trigger the website workflow; use the
manual run after those changes. No additional repository or scheduled job
is necessary.

## Optional local browser build

With Python 3.10 or newer, run these commands from the game repository:

```powershell
python tools/build_browser.py
python -m http.server 8000 --bind 127.0.0.1 --directory build/browser
```

Open http://127.0.0.1:8000/index.html. Serve over HTTP rather than opening a
`file://` URL, because browser workers and source downloads need an HTTP origin.
This server only serves static files; Python gameplay runs inside the browser.
The optional `python app.py` Flask edition remains available separately.

## Runtime and saves

The build pins **Pyodide 0.28.2**, matching the tsunami lab's current browser
runtime, and downloads it from jsDelivr. The game has no additional Python
package downloads. Initial loading shows progress and a retry button if it
fails. A fresh load needs access to the website and runtime CDN. This is not
an installed offline application. The worker approach follows the
[Pyodide worker documentation](https://pyodide.org/en/0.28.2/usage/webworker.html).

Autosave and the separate Save/Load checkpoint still use browser localStorage.
Each successful action returns a complete versioned JSON snapshot. Failed
actions or loads keep the previous browser saves. Clearing site data deletes
them; other browser profiles and devices have independent journeys.

The browser edition uses `lost-adventurer.pyodide.current.v1` and
`lost-adventurer.pyodide.checkpoint.v1`. Its snapshots do not need server
signatures. `LOST_ADVENTURER_SECRET` applies only to the optional Flask edition.
Old Render saves stay at `lost-adventurer.onrender.com` and do not automatically
transfer to the website's different origin or the new snapshot format.

`build-info.json`, next to `index.html` in the published app directory, records
the build time, source ref, source fingerprint, and Python module hashes.
The source files and scripts use build fingerprints in their URLs to avoid
reusing obsolete application assets after a deployment.

No builds, tests, browser checks, or other validation commands were run as
part of this migration, in keeping with the workspace instructions.
