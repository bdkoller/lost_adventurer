"""Flask game server. Progress is kept in signed browser saves."""
from dataclasses import asdict
import os

from flask import Flask, jsonify, render_template, request
from itsdangerous import BadData, URLSafeSerializer

from engine import Game
from items import FOODS, RECIPES, SLEEP_HEALTH

app = Flask(__name__)
app.config['TEMPLATES_AUTO_RELOAD'] = True
app.secret_key = os.environ.get('LOST_ADVENTURER_SECRET', 'local-development-only-change-me')
save_serializer = URLSafeSerializer(app.secret_key, salt='lost-adventurer-save-v1')


def request_data():
    data = request.get_json(silent=True)
    return data if isinstance(data, dict) else {}


def read_game(data):
    token = data.get('save_token')
    if not isinstance(token, str) or not token:
        raise BadData('Missing saved game.')
    saved = save_serializer.loads(token)
    if not isinstance(saved, dict) or saved.get('version') != 1 or not isinstance(saved.get('game'), dict):
        raise BadData('Unsupported saved game.')
    return Game.from_save(saved['game'])


def game_response(game):
    data = game.public()
    # Each request carries its own signed state; no shared memory or disk is needed.
    data['save_token'] = save_serializer.dumps({'version': 1, 'game': asdict(game)})
    return jsonify(data)


@app.after_request
def prevent_game_caching(response):
    if request.path.startswith('/api/'):
        response.headers['Cache-Control'] = 'no-store'
    return response


@app.get('/')
def home():
    asset_versions = {
        filename: os.stat(os.path.join(app.static_folder, filename)).st_mtime_ns
        for filename in ('game.js', 'style.css')
    }
    return render_template('index.html', asset_versions=asset_versions)


@app.post('/api/new')
def start():
    data = request_data()
    name = str(data.get('name', 'Adventurer')).strip()[:35] or 'Adventurer'
    return game_response(Game(name=name))


@app.post('/api/action')
def action():
    data = request_data()
    try:
        game = read_game(data)
    except (BadData, ValueError, TypeError, KeyError):
        return jsonify({'error': 'Your current journey could not be restored. Load a saved checkpoint or start a new journey.'}), 400

    choice = str(data.get('choice', ''))
    if choice not in [key for key, _ in game.choices()] and not (game.scene == 'day' and choice.startswith('craft:') and choice.split(':', 1)[1] in RECIPES):
        return jsonify({'error': 'Action not available.'}), 400
    sleep_hours = data.get('hours', 8)
    if choice == 'sleep' and (type(sleep_hours) is not int or sleep_hours not in SLEEP_HEALTH):
        return jsonify({'error': 'Choose a sleep duration from 4 to 9 hours.'}), 400
    food_key = data.get('food')
    if choice == 'eat' and (not isinstance(food_key, str) or food_key not in FOODS):
        return jsonify({'error': 'Choose which food to eat: cattails, raw meat, or cooked meat.'}), 400
    game.choose(choice, sleep_hours=sleep_hours, food_key=food_key)
    return game_response(game)


@app.post('/api/load')
def load():
    try:
        game = read_game(request_data())
        return game_response(game)
    except (BadData, ValueError, TypeError, KeyError):
        return jsonify({'error': 'This saved journey could not be opened. Try your other save or start a new journey.'}), 400


if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=False)
