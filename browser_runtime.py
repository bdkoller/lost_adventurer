"""Browser game requests and shared action rules, using only the standard library."""

from dataclasses import asdict
import json

from engine import Game
from items import FOODS, RECIPES, SLEEP_HEALTH


def create_game(data):
    name = str(data.get('name', 'Adventurer')).strip()[:35] or 'Adventurer'
    return Game(name=name)


def apply_action(game, data):
    choice = str(data.get('choice', ''))
    crafting = (game.scene == 'day' and not game.ended
                and choice.startswith('craft:')
                and choice.split(':', 1)[1] in RECIPES)
    if choice not in [key for key, _ in game.choices()] and not crafting:
        raise ValueError('Action not available.')
    sleep_hours = data.get('hours', 8)
    if choice == 'sleep' and (type(sleep_hours) is not int or sleep_hours not in SLEEP_HEALTH):
        raise ValueError('Choose a sleep duration from 4 to 9 hours.')
    food_key = data.get('food')
    if choice == 'eat' and (not isinstance(food_key, str) or food_key not in FOODS):
        raise ValueError('Choose which food to eat: cattails, raw meat, or cooked meat.')
    game.choose(choice, sleep_hours=sleep_hours, food_key=food_key)


def read_browser_game(data):
    token = data.get('save_token')
    if not isinstance(token, str) or not token:
        raise ValueError('Missing saved game.')
    saved = json.loads(token)
    if not isinstance(saved, dict) or saved.get('version') != 1 or not isinstance(saved.get('game'), dict):
        raise ValueError('Unsupported saved game.')
    game = Game.from_save(saved['game'])
    game.public()
    return game


def browser_response(game):
    response = game.public()
    # These snapshots stay on the player's device; no server signature is needed.
    response['save_token'] = json.dumps({'version': 1, 'game': asdict(game)}, separators=(',', ':'))
    return response


def dispatch_json(payload):
    """Use JSON at the worker boundary so no Python proxies reach the UI."""
    request = json.loads(payload)
    path = request.get('path')
    data = request.get('body')
    data = data if isinstance(data, dict) else {}
    if path == '/api/new':
        return json.dumps(browser_response(create_game(data)))
    if path not in ('/api/load', '/api/action'):
        return json.dumps({'error': 'Unknown game request.'})
    try:
        game = read_browser_game(data)
    except (ValueError, TypeError, KeyError, AttributeError):
        message = ('This saved journey could not be opened. Try your other save or start a new journey.'
                   if path == '/api/load' else
                   'Your current journey could not be restored. Load a saved checkpoint or start a new journey.')
        return json.dumps({'error': message})
    if path == '/api/action':
        try:
            apply_action(game, data)
        except ValueError as error:
            return json.dumps({'error': str(error)})
    return json.dumps(browser_response(game))
