"""Item definitions and activity durations, in in-game minutes."""
MAX_AWAKE_MINUTES = 20 * 60
SLEEP_HEALTH = {4: -12, 5: -6, 6: 0, 7: 0, 8: 8, 9: 12}
FOODS = {
    'cattails': {
        'name': 'Cattails', 'portion': 5, 'hunger_per_unit': 1.2, 'unit': 'stalk', 'units': 'stalks',
        'description': 'Eat up to 5 stored cattail stalks. A small meal that needs no cooking.',
    },
    'raw_meat': {
        'name': 'Raw meat', 'portion': 1, 'hunger_per_unit': 15, 'unit': 'portion', 'units': 'portions',
        'description': 'Eat a portion of raw meat. It can ease hunger, but carries a risk of sickness.',
    },
    'cooked_meat': {
        'name': 'Cooked meat', 'portion': 1, 'hunger_per_unit': 32, 'unit': 'portion', 'units': 'portions',
        'description': 'Eat a portion of cooked meat. It is more filling than raw meat and avoids the risk of raw-meat sickness.',
    },
}
SLEEP_NARRATIVES = {
    4: (
        'You close your eyes for a short while, but the rest barely touches your exhaustion. When you rise, every movement takes more effort than it should.',
        'Sleep comes in fleeting scraps. You drag yourself back into the waking world with heavy limbs and less strength than before.',
        'The hours slip past before you can settle into proper sleep. You wake hollow-eyed, your body still aching for the rest it never received.',
    ),
    5: (
        'You manage a little sleep, though it ends before your body is ready. A dull weariness follows you as you get back on your feet.',
        'Your eyes open reluctantly. The rest has quieted your thoughts, but you feel the strain of rising before your body is ready.',
        'For a while the wilderness falls away. It returns sooner than you would like, leaving your muscles sluggish and your energy frayed.',
    ),
    6: (
        'You find a stretch of steady sleep. When you stir, the familiar weariness is still there, but you are ready to carry on.',
        'The hours pass quietly. You wake feeling much as you did before lying down and gather yourself for what comes next.',
        'You sleep without dreams and rise without much ceremony. It is enough to face another stretch of the wilderness.',
    ),
    7: (
        'You settle into a calm, ordinary sleep. On waking, you take a moment to listen to the trees before getting to your feet.',
        'Your breathing slows and the hours pass unnoticed. You rise feeling steady, with the same familiar aches in your limbs.',
        'For several hours there is only quiet. You wake clear enough to think, neither especially refreshed nor weighed down by the sleep.',
    ),
    8: (
        'Sleep finally reaches deep enough to ease the strain in your body. You open your eyes with a little strength restored and a clearer mind.',
        'The wilderness fades into a long, peaceful sleep. When you wake, your limbs feel lighter and the day ahead seems a little more manageable.',
        'You sink into proper rest. By the time you stir, some of the ache has left your muscles and your resolve has begun to return.',
    ),
    9: (
        'You give yourself over to a long, deep sleep. When you finally rise, strength has crept back into your limbs and your thoughts feel sharp again.',
        'For once, you do not hurry back to the waking world. The long rest leaves you feeling renewed, with more energy to meet the wilderness.',
        'You sleep until the tension slowly loosens its grip. Waking comes gently, bringing a welcome sense of strength and steadiness.',
    ),
}

ACTIVITIES = {
    'gather': {'minutes': 60, 'description': 'Collect wood and stone, with a chance of finding coal. A stone axe increases the wood you gather.'},
    'scavenge': {'minutes': 90, 'description': 'Search an abandoned trail for 1 to 3 cloth, metal, coal, raw meat, or stone.'},
    'hunt': {'minutes': 120, 'description': 'Try to catch a rabbit and store a portion of raw meat, with a chance of collecting raw hide. A bow improves your chances.'},
    'forage': {'minutes': 45, 'description': 'Harvest up to 15 cattail stalks and store them for later meals. The pond has a limited supply.'},
    'investigate': {'minutes': 90, 'description': 'Follow circling crows to salvage meat from a frozen animal. Large carcasses may attract wolves.'},
    'cook': {'minutes': 30, 'description': 'Cook 1 portion of raw meat over a campfire and store 1 portion of cooked meat. Eat it separately when you are ready.'},
    'eat': {'minutes': 15, 'description': 'Choose cattails, raw meat, or cooked meat from your stored food.'},
    'rest': {'minutes': 150, 'description': 'Rest at camp for 2.5 hours to recover up to 8 health. Resting still counts as time awake.'},
    'bandage': {'minutes': 15, 'description': 'Use 1 crafted bandage to recover up to 20 health.'},
    'explore': {'minutes': 180, 'description': 'Spend several hours searching for campsites, food caches, or the ranger lookout needed for rescue. You may encounter wolves.'},
    'signal': {'minutes': 240, 'description': 'Travel to the ranger lookout, build a signal fire, and tend it. Each signal uses 8 wood and 2 coal. Light 3 signals to be rescued.'},
    'sleep': {'minutes': 0, 'description': 'Find a place to lie down and close your eyes. Set how long you want to sleep, then click Sleep.'},
}

STORY_DURATIONS = {
    'start': {'clearing': 120, 'cave': 60, 'forest': 120},
    'corpse_choice': {'take': 30, 'leave': 15},
    'cave_choice': {'enter': 60, 'retreat': 30},
    'bear_shelter': {'dig': 120, 'trees': 30, 'disregard': 15},
    'shelter_choice': {'hut': 240, 'igloo': 30},
    'igloo_size': {'small': 180, 'big': 240},
    'dinner': {'rabbit': 120, 'cattails': 45, 'investigate': 90},
    'evening': {'relax': 120, 'prepare': 180, 'both': 150},
}

# Opening choices fill the afternoon and evening instead of ending the day early.
STORY_MILESTONES = {
    'corpse_choice': {'take': 16 * 60, 'leave': 16 * 60},
    'cave_choice': {'enter': 16 * 60},
    'bear_shelter': {'dig': 16 * 60, 'trees': 16 * 60, 'disregard': 16 * 60},
    'shelter_choice': {'hut': 16 * 60},
    'igloo_size': {'small': 16 * 60, 'big': 16 * 60},
    'dinner': {'rabbit': 19 * 60, 'cattails': 19 * 60, 'investigate': 19 * 60},
    'evening': {'relax': 22 * 60, 'prepare': 22 * 60, 'both': 22 * 60},
}

RECIPES = {
    'torch': {'name': 'Torch', 'cost': {'wood': 2, 'cloth': 1}, 'description': 'Protects against wolf packs; burns out during some encounters.'},
    'knife': {'name': 'Stone knife', 'cost': {'wood': 1, 'stone': 3}, 'description': 'Greatly improves your odds against predators.'},
    'axe': {'name': 'Stone axe', 'cost': {'wood': 3, 'stone': 4}, 'description': 'Increases wood gathered.'},
    'bow': {'name': 'Bow', 'cost': {'wood': 4, 'cloth': 2}, 'description': 'Improves hunting success.'},
    'backpack': {'name': 'Backpack', 'cost': {'cloth': 3, 'hide': 2}, 'description': 'Adds more room for gathered supplies.'},
    'bandage': {'name': 'Bandage', 'cost': {'cloth': 2}, 'description': 'Can be used to heal 20 health.'},
    'fur_cloak': {'name': 'Fur cloak', 'cost': {'hide': 3, 'wolf_hide': 1}, 'description': 'Reduces overnight cold damage.'},
    'fire': {'name': 'Campfire', 'cost': {'wood': 3, 'stone': 2}, 'description': 'Warms the camp and allows cooking.'},
    'shelter': {'name': 'Reinforce shelter', 'cost': {'wood': 6, 'stone': 4}, 'description': 'Improves protection during winter nights.'},
}
CRAFT_DURATIONS = {
    'torch': 30, 'knife': 60, 'axe': 90, 'bow': 120, 'backpack': 90,
    'bandage': 15, 'fur_cloak': 180, 'fire': 45, 'shelter': 240,
}
for recipe_key, recipe in RECIPES.items():
    recipe['minutes'] = CRAFT_DURATIONS[recipe_key]

RESOURCES = ('wood', 'stone', 'cloth', 'coal', 'hide', 'metal', 'wolf_hide', 'cattails', 'raw_meat', 'cooked_meat')
SKILLS = ('defense', 'attack', 'scavenging', 'cooking', 'crafting', 'hunting', 'survival')
