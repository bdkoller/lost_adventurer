"""Server-side game rules for Lost Adventurer. No HTML or Flask dependency."""
from dataclasses import dataclass, field, asdict
import random
from math import ceil
from dialogue import ORIGINAL_DIALOGUE
from items import (
    ACTIVITIES, FOODS, MAX_AWAKE_MINUTES, RECIPES, RESOURCES, SKILLS,
    SLEEP_HEALTH, SLEEP_NARRATIVES, STORY_DURATIONS, STORY_MILESTONES,
)


def duration_label(minutes):
    hours, minutes = divmod(minutes, 60)
    return ' '.join(part for part in (f'{hours}h' if hours else '', f'{minutes}m' if minutes else '') if part) or '0m'


@dataclass
class Game:
    name: str = 'Adventurer'
    day: int = 1
    health: int = 75
    hunger: int = 66
    warmth: int = 65
    clock_minutes: int = 8 * 60
    awake_minutes: int = 0
    hunger_minutes: int = 0
    resume_scene: str = 'day'
    location: str = 'Wilderness'
    shelter: str = 'None'
    fire: bool = False
    cattails: int = field(default_factory=lambda: random.randint(15, 74))
    bear: bool = field(default_factory=lambda: random.random() < 2/3)
    corpse: bool = field(default_factory=lambda: random.random() < .2)
    scene: str = 'start'
    seen_corpse: bool = False
    bear_encountered: bool = False
    discovered_signal: bool = False
    signal_progress: int = 0
    ended: bool = False
    victory: bool = False
    items: dict = field(default_factory=dict)
    resources: dict = field(default_factory=lambda: {key: 0 for key in RESOURCES})
    skills: dict = field(default_factory=lambda: {key: 0 for key in SKILLS})
    journal: list = field(default_factory=list)
    message: str = ''

    def __post_init__(self):
        legacy_food = self.resources.pop('food', 0)
        for resource in RESOURCES:
            self.resources.setdefault(resource, 0)
        self.resources['raw_meat'] += legacy_food
        if not self.journal:
            self.log(ORIGINAL_DIALOGUE['awakening'])

    @classmethod
    def from_save(cls, data):
        data = dict(data)
        old_actions = data.pop('actions', 6)
        data.pop('crafts', None)
        if 'clock_minutes' not in data:
            used_minutes = max(0, min(6, 6 - int(old_actions))) * 120
            data['clock_minutes'] = 8 * 60 + used_minutes
            data['awake_minutes'] = used_minutes
        game = cls(**data)
        if game.day == 1 and game.scene == 'sleep' and game.resume_scene == 'day':
            remaining_evening = max(0, 22 * 60 - game.clock_minutes)
            if remaining_evening and game.consume(remaining_evening):
                game.log('You spend the remaining evening settling the camp and preparing for the night before lying down.')
                game.finish_activity(remaining_evening)
        return game

    @property
    def clock(self):
        return f'{self.clock_minutes // 60:02d}:{self.clock_minutes % 60:02d}'

    @property
    def awake_remaining(self):
        return max(0, MAX_AWAKE_MINUTES - self.awake_minutes)

    def log(self, line):
        self.message = line
        self.journal.append({'day': self.day, 'time': self.clock, 'text': line})
        self.journal = self.journal[-70:]

    def heal(self, amount, death_message='Your strength fails. Your story ends here.'):
        self.health = max(0, min(100, self.health + amount))
        if self.health <= 0:
            self.ended = True
            self.scene = 'dead'
            self.log(death_message)

    def improve(self, key, odds=.5):
        if random.random() < odds:
            self.skills[key] += 1
            return f'\n\n{key.title()} skill increased to {self.skills[key]}.'
        return ''

    def advance_time(self, minutes):
        days, self.clock_minutes = divmod(self.clock_minutes + minutes, 24 * 60)
        self.day += days

    def consume(self, minutes):
        if minutes > self.awake_remaining:
            return False
        self.advance_time(minutes)
        self.awake_minutes += minutes
        hunger_cost, self.hunger_minutes = divmod(self.hunger_minutes + minutes, 30)
        self.hunger = max(0, self.hunger - hunger_cost)
        return True

    def require_sleep(self, resume_scene, preceding=''):
        self.resume_scene = resume_scene
        self.scene = 'sleep'
        if self.awake_remaining == 0:
            passage = ('Twenty hours awake have left you stumbling over things you would normally step around. '
                       'You stop before your legs give way and settle as best you can. Whatever comes next will have to wait until you have slept.')
        else:
            passage = ('At last you put the work aside and make ready to lie down. '
                       'There is more to do when you rise, but for now you draw your clothing close and settle as comfortably as you can.')
        self.log((preceding + '\n\n' if preceding else '') + passage)

    def finish_activity(self, minutes):
        if self.ended:
            return
        if self.hunger == 0:
            damage = max(1, ceil(minutes / 30))
            self.log(f'You are starving (-{damage} health).')
            self.heal(-damage)
            if self.ended:
                return
        if self.awake_remaining == 0 and self.scene != 'sleep':
            self.require_sleep(self.scene)

    def eat_food(self, key, amount=None, context=''):
        food = FOODS[key]
        amount = min(self.resources[key], food['portion'] if amount is None else amount)
        if amount <= 0:
            return f"You have no {food['name'].lower()} stored."
        self.resources[key] -= amount
        self.hunger = min(100, self.hunger + round(amount * food['hunger_per_unit']))
        if key == 'cattails':
            unit = food['unit'] if amount == 1 else food['units']
            passage = ORIGINAL_DIALOGUE['eat_cattails'].format(amount=amount, unit=unit)
        elif key == 'cooked_meat':
            passage = ORIGINAL_DIALOGUE['eat_cooked_meat']
        else:
            passage = ORIGINAL_DIALOGUE['eat_raw_meat']
        message = context + passage
        if key == 'raw_meat' and random.random() < .15:
            self.heal(-15, death_message=message + ' A violent sickness takes hold. You collapse before it passes, and do not rise again. Your story ends here.\n\nHealth -15.')
            if self.ended:
                return self.message
            message += ' Before long your stomach begins to cramp. You wait for the sickness to pass, wishing you had cooked it first.\n\nHealth -15.'
        return message

    def food(self, kind, ending='', meal=False):
        notes = ''
        if kind == 'rabbit':
            chance = min(.91, .62 + self.skills['hunting']*.04 + (.16 if self.items.get('bow') else 0))
            if random.random() < chance:
                if random.random() < 1/3:
                    self.resources['hide'] += 1
                self.resources['raw_meat'] += 1
                msg = ORIGINAL_DIALOGUE['rabbit_caught']
                if meal:
                    meal_key = 'raw_meat'
                    if self.fire:
                        self.resources['raw_meat'] -= 1
                        self.resources['cooked_meat'] += 1
                        meal_key = 'cooked_meat'
                        msg += ' You cook a portion over the campfire.'
                    msg = self.eat_food(meal_key, context=msg + '\n\n')
                    if self.ended:
                        return self.message
                else:
                    msg += ' You wrap one portion of raw meat and set it aside with your supplies.'
                notes += self.improve('hunting')
                if meal and self.fire:
                    notes += self.improve('cooking', .4)
            else:
                msg = ORIGINAL_DIALOGUE['rabbit_missed']
                notes += self.improve('hunting')
        elif kind == 'cattails':
            qty = min(self.cattails, 15)
            self.cattails -= qty
            self.resources['cattails'] += qty
            if qty:
                picked = (f'You free the last {qty} stalks and find nothing more worth taking along the bank.' if self.cattails == 0 else
                          f'You gather {qty} stalks before turning back, leaving the rest for another visit.')
                msg = ORIGINAL_DIALOGUE['pick_cattails'] + ' ' + picked
                msg += ' You bundle the stalks and carry them back to camp.'
                if meal:
                    msg = self.eat_food('cattails', amount=qty, context=msg + '\n\n')
                else:
                    msg += ' They go into your food stores, ready to eat when you need them.'
            else:
                msg = ('You return to the pond and search along the bank, but only broken stems remain where the cattails grew. '
                       'After brushing snow from a few more empty patches, you turn back toward camp.')
            notes += self.improve('scavenging') if qty else ''
        else:
            animal = random.choices(['doe', 'elk', 'rabbit'], weights=[1, 1, 2])[0]
            amt = {'doe': 4, 'elk': 5, 'rabbit': 1}[animal]
            self.resources['raw_meat'] += amt
            amount = f'{amt} portions' if amt != 1 else 'one portion'
            msg = ORIGINAL_DIALOGUE[animal] + f' You wrap {amount} of salvaged meat for the journey back.'
            if amt >= 4 and random.random() < (.18 if self.items.get('torch') else .36):
                return_to_camp = '\n\nYou make the rest of the journey back to camp, watching the trees along the way.'
                msg = self.wolves(pack=(random.random() < .4), context=msg + '\n\nA growl stops you on the way back. ', ending=return_to_camp + ending)
                if self.ended:
                    return self.message
                ending = ''
            else:
                msg += ' You bring the bundle back to camp and stow it with your supplies.'
            notes += self.improve('scavenging')
        return msg + ending + notes

    def wolves(self, pack=False, context='', ending=''):
        if self.ended:
            return self.message
        salvage_hide = False
        if pack:
            context += ORIGINAL_DIALOGUE['wolf_pack']
            if self.items.get('torch'):
                self.items.pop('torch', None)
                damage = random.randint(0, 20)
                survived = ORIGINAL_DIALOGUE['pack_torch']
                fatal = ORIGINAL_DIALOGUE['pack_torch_fatal']
            elif self.items.get('knife'):
                damage = random.randint(24, 55)
                survived = ORIGINAL_DIALOGUE['pack_knife']
                fatal = ORIGINAL_DIALOGUE['pack_knife_fatal']
                salvage_hide = True
            else:
                damage = random.randint(65, 95)
                survived = ORIGINAL_DIALOGUE['pack_unarmed']
                fatal = ORIGINAL_DIALOGUE['pack_unarmed_fatal']
        else:
            if self.items.get('knife'):
                damage = random.randint(8, 25)
                survived = ORIGINAL_DIALOGUE['wolf_knife']
                fatal = ORIGINAL_DIALOGUE['wolf_knife_fatal']
            else:
                damage = random.randint(25, 45)
                survived = ORIGINAL_DIALOGUE['wolf_rock']
                fatal = ORIGINAL_DIALOGUE['wolf_rock_fatal']
        damage = max(0, damage - self.skills['defense'] * 2)
        if damage >= self.health:
            message = f'{context}{fatal} Your story ends here.\n\nHealth -{damage}.'
            self.heal(-damage, death_message=message)
            return message
        self.heal(-damage)
        if salvage_hide:
            self.resources['wolf_hide'] += 1
        damage_note = f'Health -{damage}.' if damage else 'You escape without injury.'
        return context + survived + ending + '\n\n' + damage_note + self.improve('defense', .35)

    def enter(self, choice):
        if choice == 'clearing':
            self.location = 'Frozen clearing'
            self.scene = 'shelter_choice'
            self.log(ORIGINAL_DIALOGUE['clearing'])
        elif choice == 'forest':
            self.location = 'Deep forest'
            if self.corpse and not self.seen_corpse:
                self.scene = 'corpse_choice'
                self.seen_corpse = True
                self.log(ORIGINAL_DIALOGUE['body'])
            else:
                self.scene = 'shelter_choice'
                self.log(ORIGINAL_DIALOGUE['forest'])
        elif choice == 'cave':
            self.location = 'Cave entrance'
            self.scene = 'cave_choice'
            self.log(ORIGINAL_DIALOGUE['cave_entrance'])

    def choose(self, choice, sleep_hours=8, food_key=None):
        if self.ended:
            return
        story_minutes = STORY_DURATIONS.get(self.scene, {}).get(choice)
        if story_minutes is not None and self.day == 1:
            milestone = STORY_MILESTONES.get(self.scene, {}).get(choice, 0)
            story_minutes = max(story_minutes, milestone - self.clock_minutes)
        if story_minutes is not None and not self.consume(story_minutes):
            self.require_sleep(self.scene)
            return
        if self.scene == 'start' and choice in ('clearing', 'cave', 'forest'):
            self.enter(choice)
        elif self.scene == 'corpse_choice' and choice in ('take', 'leave'):
            if choice == 'take':
                self.items['parka'] = 1
                self.resources['cloth'] += 3
                self.heal(5)
                msg = ORIGINAL_DIALOGUE['take_clothes']
            else:
                msg = ORIGINAL_DIALOGUE['leave_clothes']
            self.shelter = 'Abandoned tipi'
            self.fire = True
            self.scene = 'dinner'
            self.log(msg + '\n\n' + ORIGINAL_DIALOGUE['tipi'])
        elif self.scene == 'cave_choice' and choice in ('enter', 'retreat'):
            if choice == 'retreat':
                self.scene = 'start'
                self.log(ORIGINAL_DIALOGUE['cave_retreat'])
            elif self.bear or random.random() < .5:
                self.bear_encountered = True
                damage = random.randint(35, 50)
                self.heal(-damage, death_message=ORIGINAL_DIALOGUE['bear_fatal'] + f'\n\nHealth -{damage}.')
                if not self.ended:
                    self.scene = 'bear_shelter'
                    self.log(ORIGINAL_DIALOGUE['bear_escape'] + '\n\n' + ORIGINAL_DIALOGUE['bear_shelter'] + f'\n\nHealth -{damage}.')
            else:
                self.shelter = 'Cave'
                self.scene = 'dinner'
                self.log(ORIGINAL_DIALOGUE['empty_cave'])
        elif self.scene == 'bear_shelter' and choice in ('dig', 'trees', 'disregard'):
            self.shelter = {'dig': 'Snow hollow', 'trees': 'Pine cover', 'disregard': 'None'}[choice]
            self.scene = 'dinner'
            shelter_text = {'dig': 'snow_hollow', 'trees': 'pine_cover', 'disregard': 'open_sky'}[choice]
            self.log(ORIGINAL_DIALOGUE[shelter_text])
        elif self.scene == 'shelter_choice' and choice in ('hut', 'igloo'):
            if choice == 'igloo':
                self.scene = 'igloo_size'
                self.log(ORIGINAL_DIALOGUE['igloo_choice'])
            else:
                self.shelter = 'Wooden hut'
                self.fire = True
                self.scene = 'dinner'
                self.log(ORIGINAL_DIALOGUE['wooden_hut'] + '\n\n' + ORIGINAL_DIALOGUE['dinner_prompt'])
        elif self.scene == 'igloo_size' and choice in ('small', 'big'):
            self.shelter = 'Small igloo' if choice == 'small' else 'Large igloo'
            self.fire = True
            if choice == 'big' and random.randrange(26) == 24:
                self.shelter = 'Small igloo'
                msg = ORIGINAL_DIALOGUE['igloo_collapse']
            else:
                msg = ORIGINAL_DIALOGUE['large_igloo' if choice == 'big' else 'small_igloo']
            self.log(msg + '\n\n' + ORIGINAL_DIALOGUE['dinner_prompt'])
            self.scene = 'dinner'
        elif self.scene == 'dinner' and choice in ('rabbit', 'cattails', 'investigate'):
            msg = self.food(choice, ending='\n\n' + ORIGINAL_DIALOGUE['evening_prompt'], meal=True)
            if self.ended:
                return
            self.scene = 'evening'
            self.log(msg)
        elif self.scene == 'evening' and choice in ('relax', 'prepare', 'both'):
            if choice == 'relax':
                self.heal(10)
                msg = ORIGINAL_DIALOGUE['relax']
            else:
                factor = 1 if choice == 'prepare' else .65
                self.resources['wood'] += int(15*factor)
                self.resources['stone'] += int(15*factor)
                self.resources['coal'] += 3 if choice == 'prepare' else 2
                if choice == 'both':
                    self.heal(5)
                msg = ORIGINAL_DIALOGUE['both' if choice == 'both' else 'prepare']
            self.require_sleep('day', preceding=msg)
        elif self.scene in ('day', 'sleep'):
            self.take_action(choice, sleep_hours, food_key)
            return
        else:
            self.log('That choice is not available right now.')
        if story_minutes is not None:
            self.finish_activity(story_minutes)

    def sleep_exposure(self, hours):
        exposure = {'None': 24, 'Pine cover': 17, 'Snow hollow': 12, 'Wooden hut': 7,
                    'Small igloo': 3, 'Large igloo': 2, 'Cave': 5, 'Abandoned tipi': 7, 'Reinforced hut': 2}
        cold = exposure.get(self.shelter, 12)
        if self.fire:
            cold = max(0, cold - 5)
        if self.items.get('parka'):
            cold = max(0, cold - 6)
        if self.items.get('fur_cloak'):
            cold = max(0, cold - 5)
        if self.hunger < 25:
            cold += 10
        if self.hunger == 0:
            cold += 12
        return ceil(cold * hours / 8)

    def sleep(self, hours=8):
        if type(hours) is not int or hours not in SLEEP_HEALTH:
            self.log('Choose a sleep duration from 4 to 9 hours.')
            return
        started = f'day {self.day}, {self.clock}'
        cold = self.sleep_exposure(hours)
        rest_health = SLEEP_HEALTH[hours]
        hungry = self.hunger < 25
        had_fire = self.fire
        self.advance_time(hours * 60)
        self.awake_minutes = 0
        self.hunger = max(0, self.hunger - hours)
        self.warmth = max(0, min(100, self.warmth + round((10 if self.fire else -15) * hours / 8) - cold))
        self.fire = False
        self.scene = self.resume_scene if self.scene == 'sleep' else 'day'
        self.resume_scene = 'day'
        self.health = max(0, min(100, self.health + rest_health - cold))
        if self.health == 0:
            if hungry:
                cause = 'Cold and hunger follow you into sleep, and your weakened body never finds the strength to stir again.'
            elif cold:
                cause = 'The cold reaches you while you sleep. Your body is too exhausted to endure it, and you never wake.'
            else:
                cause = 'You drift into a shallow sleep, too worn down for the brief rest to sustain you. Your breathing weakens until you no longer stir.'
            self.heal(0, death_message=cause + f' You lie still where you settled at {started}. Your story ends here.')
            return
        passage = random.choice(SLEEP_NARRATIVES[hours])
        if cold:
            passage += (' Your empty stomach and the cold have made the rest harder on your body.' if hungry else
                        ' Cold has seeped into your bedding, leaving you stiff and sore despite the rest.')
        if had_fire:
            passage += ' The campfire has faded to cold ashes.'
        self.log(f'{passage}\n\nRested {hours} hours, from {started} to day {self.day}, {self.clock}.')

    def take_action(self, action, sleep_hours=8, food_key=None):
        if action == 'sleep':
            self.sleep(sleep_hours)
            return
        if self.scene == 'sleep':
            self.log('You must sleep before continuing.')
            return
        if action.startswith('craft:'):
            recipe = RECIPES.get(action.split(':', 1)[1])
            if not recipe:
                self.log('Unknown recipe.')
                return
            minutes = recipe['minutes']
        elif action in ACTIVITIES:
            minutes = ACTIVITIES[action]['minutes']
        else:
            self.log('Unknown activity.')
            return
        if minutes > self.awake_remaining:
            self.log(f'This activity needs {duration_label(minutes)}, but you can only stay awake for '
                     f'{duration_label(self.awake_remaining)} more. Choose a shorter activity or sleep.')
            return
        if action.startswith('craft:'):
            key = action.split(':', 1)[1]
            recipe = RECIPES.get(key)
            if not recipe:
                self.log('Unknown recipe.')
                return
            if key == 'shelter' and self.shelter == 'None':
                self.log('There is no shelter to reinforce.')
                return
            if key not in ('bandage', 'fire', 'shelter') and self.items.get(key):
                self.log('You already have one of those.')
                return
            if any(self.resources[res] < qty for res, qty in recipe['cost'].items()):
                self.log('You lack the resources for ' + recipe['name'] + '.')
                return
            for res, qty in recipe['cost'].items():
                self.resources[res] -= qty
            if key == 'fire':
                self.fire = True
            elif key == 'shelter':
                self.shelter = 'Reinforced hut'
            else:
                self.items[key] = self.items.get(key, 0) + 1
            self.consume(minutes)
            self.log('You craft: ' + recipe['name'] + '.' + self.improve('crafting'))
        elif action == 'gather':
            self.consume(minutes)
            wood = random.randint(2, 5) + (3 if self.items.get('axe') else 0)
            stone = random.randint(1, 4)
            self.resources['wood'] += wood
            self.resources['stone'] += stone
            if random.random() < .30:
                self.resources['coal'] += 1
            self.log(f'You gather {wood} wood and {stone} stone.' + self.improve('scavenging'))
        elif action == 'scavenge':
            self.consume(minutes)
            found = random.choice(['cloth', 'metal', 'coal', 'raw_meat', 'stone'])
            qty = random.randint(1, 3)
            self.resources[found] += qty
            self.log(f"You scavenge an abandoned trail and find {qty} {found.replace('_', ' ')}." + self.improve('scavenging'))
        elif action == 'hunt':
            self.consume(minutes)
            message = self.food('rabbit')
            if self.ended:
                return
            self.log(message)
        elif action == 'forage':
            self.consume(minutes)
            self.log(self.food('cattails'))
        elif action == 'investigate':
            self.consume(minutes)
            message = self.food('investigate')
            if self.ended:
                return
            self.log(message)
        elif action == 'cook':
            if not self.fire: return self.log('You need a campfire to cook.')
            if self.resources['raw_meat'] <= 0: return self.log('You have no raw meat to cook.')
            self.consume(minutes)
            self.resources['raw_meat'] -= 1
            self.resources['cooked_meat'] += 1
            self.log(ORIGINAL_DIALOGUE['cook_meat'] + self.improve('cooking'))
        elif action == 'eat':
            if food_key not in FOODS:
                return self.log('Choose which food to eat: cattails, raw meat, or cooked meat.')
            if self.resources[food_key] <= 0:
                return self.log(f"You have no {FOODS[food_key]['name'].lower()} stored.")
            self.consume(minutes)
            message = self.eat_food(food_key)
            if self.ended:
                return
            self.log(message)
        elif action == 'rest':
            self.consume(minutes)
            self.heal(8)
            self.log('You rest for a while, recovering 8 health.')
        elif action == 'bandage':
            if not self.items.get('bandage'): return self.log('You have no bandages.')
            self.consume(minutes)
            self.items['bandage'] -= 1
            if not self.items['bandage']: self.items.pop('bandage')
            self.heal(20)
            self.log('You dress your wounds and recover 20 health.')
        elif action == 'explore':
            self.consume(minutes)
            roll = random.random()
            if roll < .24:
                message = self.wolves(pack=random.random() < .23, context='You hear snarling beyond the trees. ')
                if self.ended:
                    return
                self.log(message)
            elif roll < .49:
                self.resources['cloth'] += 2
                self.resources['metal'] += 1
                self.log('You find an abandoned campsite: +2 cloth, +1 metal.')
            elif roll < .72:
                self.discovered_signal = True
                self.log('On a distant ridge, you glimpse an old ranger lookout. A large signal fire might attract rescue. Build it with the Signal action once you have wood and coal.')
            else:
                self.resources['cooked_meat'] += 2
                self.log('You uncover an old supply cache and find two portions of cooked meat wrapped inside. You add them to your food stores.')
            self.improve('survival', .3)
        elif action == 'signal':
            if not self.discovered_signal:
                return self.log('You have not found a suitable lookout. Explore first.')
            if self.resources['wood'] < 8 or self.resources['coal'] < 2:
                return self.log('A signal fire needs 8 wood and 2 coal per attempt.')
            self.consume(minutes)
            self.resources['wood'] -= 8
            self.resources['coal'] -= 2
            self.signal_progress += 1
            if self.signal_progress >= 3:
                self.ended = True
                self.victory = True
                self.scene = 'won'
                self.log('A helicopter spots the third towering signal from the ridge. You are rescued! You survived ' + str(self.day) + ' days in the wilderness.')
            else:
                self.log(f'Your signal fire rises above the forest. No aircraft respond yet. Signals lit: {self.signal_progress}/3.')
        else:
            self.log('Unknown action.')
        self.finish_activity(minutes)

    def choices(self):
        if self.ended:
            return []
        scenes = {
            'start': [('clearing', 'Explore the clearing'), ('cave', 'Enter the cave area'), ('forest', 'Head into the forest')],
            'corpse_choice': [('take', 'Take the parka and clothes'), ('leave', 'Leave the body alone')],
            'cave_choice': [('enter', 'Go inside'), ('retreat', 'Turn back')],
            'bear_shelter': [('dig', 'Dig a snow hollow'), ('trees', 'Sleep beneath the pines'), ('disregard', 'Sleep in the open')],
            'shelter_choice': [('hut', 'Build a wooden hut'), ('igloo', 'Build an igloo')],
            'igloo_size': [('small', 'Small igloo'), ('big', 'Large igloo')],
            'dinner': [('rabbit', 'Hunt a rabbit'), ('cattails', 'Gather cattails'), ('investigate', 'Investigate the crows')],
            'evening': [('relax', 'Rest and recover'), ('prepare', 'Gather supplies'), ('both', 'A little of both')],
            'sleep': [('sleep', 'Sleep')],
        }
        if self.scene == 'day':
            return [('gather','Gather wood and stone'), ('scavenge','Scavenge for supplies'), ('hunt','Hunt rabbits'),
                    ('forage','Gather cattails'), ('investigate','Investigate crows'), ('cook','Cook raw meat'),
                    ('eat','Eat food'), ('rest','Rest (+8 HP)'), ('bandage','Use bandage (+20 HP)'),
                    ('explore','Explore the wilderness'), ('signal','Build rescue signal'), ('sleep','Sleep')]
        return scenes.get(self.scene, [])

    def public(self):
        d = asdict(self)
        d['choices'] = self.choices()
        d['recipes'] = RECIPES
        d['activities'] = ACTIVITIES
        d['foods'] = {
            key: {**food, 'available': self.resources[key],
                  'serving': min(food['portion'], self.resources[key]),
                  'hunger_gain': round(min(food['portion'], self.resources[key]) * food['hunger_per_unit'])}
            for key, food in FOODS.items()
        }
        d['clock'] = self.clock
        d['awake_limit'] = MAX_AWAKE_MINUTES
        d['awake_remaining'] = self.awake_remaining
        d['sleep_range'] = {'min': min(SLEEP_HEALTH), 'max': max(SLEEP_HEALTH), 'step': 1}
        return d
