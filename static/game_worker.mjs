// The published app imports the same engine.py as the optional Flask app.
let runtimePromise;
let dispatch;

async function fetchText(url, options) {
  const response = await fetch(url, options);
  if(!response.ok) throw new Error(`Could not load ${url.pathname}: HTTP ${response.status}`);
  return response.text();
}

async function initialize() {
  self.postMessage({type: 'progress', message: 'Loading the game. The first visit may take a moment…'});
  const configURL = new URL('../runtime.json', import.meta.url);
  const config = JSON.parse(await fetchText(configURL, {cache: 'no-store'}));
  const {loadPyodide} = await import(config.pyodideModule);
  const pyodide = await loadPyodide({indexURL: config.pyodideIndex});
  self.postMessage({type: 'progress', message: 'Preparing the wilderness…'});
  pyodide.FS.mkdirTree('/game');
  await Promise.all(Object.entries(config.modules).map(async ([filename, digest]) => {
    const url = new URL(`python/${filename}`, configURL);
    url.searchParams.set('v', digest);
    const source = await fetchText(url);
    pyodide.FS.writeFile(`/game/${filename}`, source, {encoding: 'utf8'});
  }));
  pyodide.runPython(`
import sys
sys.path.insert(0, '/game')
from browser_runtime import dispatch_json
`);
  dispatch = pyodide.globals.get('dispatch_json');
}

self.onmessage = async ({data}) => {
  if(data.type !== 'init' && data.type !== 'request') return;
  try {
    runtimePromise ??= initialize();
    await runtimePromise;
    if(data.type === 'init') {
      self.postMessage({type: 'ready'});
      return;
    }
    const result = JSON.parse(dispatch(JSON.stringify({path: data.path, body: data.body})));
    self.postMessage({type: 'response', id: data.id, result});
  } catch(error) {
    console.error(error);
    if(data.type === 'init') self.postMessage({type: 'fatal'});
    else self.postMessage({type: 'response', id: data.id,
      error: 'This move could not be completed. Your last browser save has been kept. Reload the page and try again.'});
  }
};
