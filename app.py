"""Local-only Flask server. Run: python app.py"""
from flask import Flask, jsonify, render_template, request, session
from engine import Game
from items import FOODS, RECIPES, SLEEP_HEALTH
import json
import os
import uuid
from dataclasses import asdict

app = Flask(__name__)
app.config['TEMPLATES_AUTO_RELOAD'] = True
app.secret_key = os.environ.get('LOST_ADVENTURER_SECRET', 'local-development-only-change-me')
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
GAMES = {}  # Local in-memory active game store; saves are explicitly written to disk.
SAVE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'saves')
os.makedirs(SAVE_DIR, exist_ok=True)


def read_game():
    return GAMES.get(session.get('game_id'))


def persist(game):
    key = session.get('game_id')
    if not key:
        key = uuid.uuid4().hex
        session['game_id'] = key
    GAMES[key] = game


@app.get('/')
def home():
    asset_versions = {
        filename: os.stat(os.path.join(app.static_folder, filename)).st_mtime_ns
        for filename in ('game.js', 'style.css')
    }
    return render_template('index.html', asset_versions=asset_versions)


@app.get('/api/state')
def state():
    game = read_game()
    return jsonify({'game': game.public() if game else None})


@app.post('/api/new')
def start():
    data = request.get_json(silent=True) or {}
    name = str(data.get('name', 'Adventurer')).strip()[:35] or 'Adventurer'
    game = Game(name=name)
    persist(game)
    return jsonify(game.public())


@app.post('/api/action')
def action():
    game = read_game()
    if not game:
        return jsonify({'error': 'Start a new game first.'}), 400
    data = request.get_json(silent=True) or {}
    choice = str(data.get('choice', ''))
    if choice not in [key for key, _ in game.choices()] and not (game.scene == 'day' and choice.startswith('craft:') and choice.split(':',1)[1] in RECIPES):
        return jsonify({'error': 'Action not available.'}), 400
    sleep_hours = data.get('hours', 8)
    if choice == 'sleep' and (type(sleep_hours) is not int or sleep_hours not in SLEEP_HEALTH):
        return jsonify({'error': 'Choose a sleep duration from 4 to 9 hours.'}), 400
    food_key = data.get('food')
    if choice == 'eat' and (not isinstance(food_key, str) or food_key not in FOODS):
        return jsonify({'error': 'Choose which food to eat: cattails, raw meat, or cooked meat.'}), 400
    game.choose(choice, sleep_hours=sleep_hours, food_key=food_key)
    persist(game)
    return jsonify(game.public())


@app.post('/api/save')
def save():
    game = read_game()
    if not game:
        return jsonify({'error': 'Nothing to save.'}), 400
    # Single-player local save file. Browser session keeps active game state.
    with open(os.path.join(SAVE_DIR, 'save.json'), 'w', encoding='utf-8') as f:
        json.dump(asdict(game), f, indent=2)
    return jsonify({'message': 'Saved to saves/save.json'})


@app.post('/api/load')
def load():
    path = os.path.join(SAVE_DIR, 'save.json')
    if not os.path.isfile(path):
        return jsonify({'error': 'No saved game exists yet.'}), 404
    try:
        with open(path, encoding='utf-8') as f:
            data = json.load(f)
        game = Game.from_save(data)
        persist(game)
        return jsonify(game.public())
    except (ValueError, TypeError, KeyError):
        return jsonify({'error': 'Save file is invalid.'}), 400


if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=False)
