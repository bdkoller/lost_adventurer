// Keep the existing interface independent of the worker's Python environment.
export async function createBrowserRuntime(onProgress) {
  const workerURL = new URL('./game_worker.mjs', import.meta.url);
  workerURL.search = new URL(import.meta.url).search;
  const worker = new Worker(workerURL, {type: 'module'});
  const pending = new Map();
  let nextId = 0;
  let failure = null;
  let resolveReady;
  let rejectReady;
  const ready = new Promise((resolve, reject) => {
    resolveReady = resolve;
    rejectReady = reject;
  });
  const loadingTimeout = setTimeout(() => fail('Loading took too long. Check your connection and retry.'), 180000);

  function fail(message) {
    if(failure) return;
    failure = new Error(message);
    clearTimeout(loadingTimeout);
    worker.terminate();
    rejectReady(failure);
    for(const entry of pending.values()) {
      clearTimeout(entry.timeout);
      entry.reject(failure);
    }
    pending.clear();
  }

  worker.onmessage = ({data}) => {
    if(data.type === 'progress') {
      onProgress(data.message);
    } else if(data.type === 'ready') {
      clearTimeout(loadingTimeout);
      resolveReady();
    } else if(data.type === 'fatal') {
      fail('The game could not load. Check your connection and retry. Your browser saves have been kept.');
    } else if(data.type === 'response') {
      const entry = pending.get(data.id);
      if(!entry) return;
      pending.delete(data.id);
      clearTimeout(entry.timeout);
      if(data.error) entry.reject(new Error(data.error));
      else entry.resolve(data.result);
    }
  };
  worker.onerror = event => {
    event.preventDefault();
    fail('The game stopped unexpectedly. Reload the page to continue from your last browser save.');
  };
  worker.onmessageerror = () => fail('The game response could not be read. Reload the page; your saves have been kept.');
  worker.postMessage({type: 'init'});
  await ready;

  return {
    request(path, body) {
      if(failure) return Promise.reject(failure);
      return new Promise((resolve, reject) => {
        const id = ++nextId;
        const timeout = setTimeout(() => fail('The game stopped responding. Reload the page to continue from your last browser save.'), 30000);
        pending.set(id, {resolve, reject, timeout});
        worker.postMessage({type: 'request', id, path, body});
      });
    },
  };
}
