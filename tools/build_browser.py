"""Package Lost Adventurer for static hosting with Pyodide (no build dependencies)."""

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import shutil


ROOT = Path(__file__).resolve().parents[1]
PYODIDE_VERSION = '0.28.2'  # Matches the tsunami lab's current browser runtime.
MODULES = ('engine.py', 'items.py', 'dialogue.py', 'browser_runtime.py')


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, default=ROOT / 'build' / 'browser')
    args = parser.parse_args()
    destination = args.out.resolve()
    destination.mkdir(parents=True, exist_ok=True)
    python_directory = destination / 'python'
    python_directory.mkdir(exist_ok=True)
    modules = {filename: digest(ROOT / filename) for filename in MODULES}
    for filename in MODULES:
        shutil.copy2(ROOT / filename, python_directory / filename)
    shutil.copytree(ROOT / 'static', destination / 'static', dirs_exist_ok=True)
    shutil.copy2(ROOT / 'web' / 'index.html', destination / 'index.html')

    sources = [ROOT / filename for filename in MODULES]
    sources.extend(sorted(path for path in (ROOT / 'static').rglob('*') if path.is_file()))
    sources.extend([ROOT / 'templates' / 'index.html', ROOT / 'web' / 'index.html'])
    source_hash = hashlib.sha256()
    source_hash.update(PYODIDE_VERSION.encode())
    for path in sources:
        source_hash.update(path.relative_to(ROOT).as_posix().encode())
        source_hash.update(path.read_bytes())
    build_id = source_hash.hexdigest()

    template = (ROOT / 'templates' / 'index.html').read_text(encoding='utf-8')
    substitutions = {
        'stylesheet_url': f'./static/style.css?v={build_id}',
        'script_url': f'./static/game.js?v={build_id}',
        'runtime': 'pyodide',
        'edition': 'BROWSER EDITION',
    }
    for key, value in substitutions.items():
        template = template.replace('{{ ' + key + ' }}', value)
    if '{{' in template or '{%' in template:
        raise RuntimeError('The UI template contains an unsupported browser-build placeholder.')
    (destination / 'app.html').write_text(template, encoding='utf-8')

    pyodide_index = f'https://cdn.jsdelivr.net/pyodide/v{PYODIDE_VERSION}/full/'
    runtime = {
        'pyodideModule': pyodide_index + 'pyodide.mjs',
        'pyodideIndex': pyodide_index,
        'modules': modules,
    }
    metadata = {
        'builtAt': datetime.now(timezone.utc).isoformat(),
        'sourceRepository': 'https://github.com/bdkoller/lost_adventurer',
        'sourceRef': os.environ.get('LOST_ADVENTURER_SOURCE_REF', 'local checkout'),
        'sourceSha256': build_id,
        'pyodideVersion': PYODIDE_VERSION,
        'modules': modules,
    }
    for filename, content in [('runtime.json', runtime), ('build-info.json', metadata)]:
        (destination / filename).write_text(json.dumps(content, indent=2) + '\n', encoding='utf-8')
    (destination / '.nojekyll').touch()
    print(f'Browser application written to {destination}')
    print('Serve this directory over HTTP and open index.html; no Python backend is required.')


if __name__ == '__main__':
    main()
