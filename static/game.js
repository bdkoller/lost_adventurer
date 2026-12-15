const $ = (id) => document.getElementById(id);
let game = null;
let busy = false;
let craftMenuOpen = false;
let selectedRecipe = null;
let movesMenuOpen = false;
let selectedMove = null;
let selectedFood = null;
let sleepHours = 8;
const browserMode = document.body.dataset.runtime === 'pyodide';
let browserRuntime = null;
let runtimeReady = false;
const savePrefix = browserMode ? 'lost-adventurer.pyodide' : 'lost-adventurer';
const SAVE_KEYS = {
  current: `${savePrefix}.current.v1`,
  checkpoint: `${savePrefix}.checkpoint.v1`,
};
let saveToken = null;

function readBrowserSave(key) {
  try {
    return window.localStorage.getItem(key);
  } catch(error) {
    throw new Error('Your browser is blocking game saves. Allow site storage to keep your progress.');
  }
}
function writeBrowserSave(key, token) {
  try {
    window.localStorage.setItem(key, token);
  } catch(error) {
    throw new Error('Progress could not be saved in this browser. Allow site storage or free some space, then press Save.');
  }
}
function setBusy(value) {
  busy = value;
  for(const id of ['begin', 'save', 'load', 'restart', 'continue', 'load-checkpoint']) {
    $(id).disabled = value || !runtimeReady;
  }
  $('save').disabled = value || !runtimeReady || !saveToken;
  $('runtime-retry').disabled = value;
}
function showGameError(message) {
  if(!$('modal').classList.contains('hidden')) {
    $('start-error').textContent = message;
    $('start-error').hidden = false;
  } else {
    notice(message);
  }
}
function acceptGame(g) {
  if(typeof g.save_token !== 'string' || !g.save_token) {
    throw new Error('The game did not return a restorable journey. Your previous save has been kept.');
  }
  saveToken = g.save_token;
  render(g);
  try {
    writeBrowserSave(SAVE_KEYS.current, saveToken);
    $('continue').hidden = false;
    $('save-status').textContent = 'Progress autosaves in this browser. Save keeps a separate checkpoint; Load restores it.';
    return true;
  } catch(error) {
    $('save-status').textContent = error.message;
    notice(error.message);
    return false;
  }
}
async function loadBrowserSave(key, message) {
  if(busy) return;
  setBusy(true);
  $('start-error').hidden = true;
  try {
    const token = readBrowserSave(key);
    if(!token) throw new Error(key === SAVE_KEYS.checkpoint ? 'No saved checkpoint in this browser yet.' : 'No journey to continue in this browser yet.');
    const g = await request('/api/load', {save_token: token});
    if(acceptGame(g) && message) notice(message);
  } catch(error) {
    // A failed restore must never replace or remove either saved copy.
    showGameError(error.message);
  } finally {
    setBusy(false);
  }
}
async function restoreOnOpen() {
  try {
    const current = readBrowserSave(SAVE_KEYS.current);
    const checkpoint = readBrowserSave(SAVE_KEYS.checkpoint);
    $('continue').hidden = !current;
    $('load-checkpoint').hidden = !checkpoint;
    if(current) await loadBrowserSave(SAVE_KEYS.current, '');
    else if(checkpoint) await loadBrowserSave(SAVE_KEYS.checkpoint, 'Saved checkpoint loaded.');
  } catch(error) {
    $('save-status').textContent = error.message;
    showGameError(error.message);
  }
}
const labels = {wood:'Wood',stone:'Stone',cloth:'Cloth',coal:'Coal',hide:'Raw hide',cattails:'Cattails',raw_meat:'Raw meat',cooked_meat:'Cooked meat',metal:'Metal',wolf_hide:'Wolf hide'};
function foodEntries(g) {
  return ['cattails','raw_meat','cooked_meat'].filter(key => g.foods?.[key]).map(key => [key, g.foods[key]]);
}
function duration(minutes) {
  const hours = Math.floor(minutes / 60);
  const remainder = minutes % 60;
  return [hours ? `${hours}h` : '', remainder ? `${remainder}m` : ''].filter(Boolean).join(' ') || '0m';
}
function clockAt(minutes) {
  minutes %= 1440;
  return `${String(Math.floor(minutes / 60)).padStart(2,'0')}:${String(minutes % 60).padStart(2,'0')}`;
}
function finishesAt(minutes, g=game) {
  const total = g.clock_minutes + minutes;
  return `day ${g.day + Math.floor(total / 1440)}, ${clockAt(total)}`;
}
function moveMinutes(key, g=game) {
  return key === 'sleep' ? sleepHours * 60 : (g.activities?.[key]?.minutes || 0);
}
function hungerCost(minutes, g=game) {
  return Math.min(g.hunger, Math.floor(((g.hunger_minutes || 0) + minutes) / 30));
}
function node(tag, cls, text) { const el = document.createElement(tag); if(cls) el.className=cls; if(text!==undefined) el.textContent=text; return el; }
async function request(path, body={}) {
  if(browserMode) {
    if(!browserRuntime) throw new Error('The game is still loading. Please wait a moment.');
    const data = await browserRuntime.request(path, body);
    if(data.error) throw new Error(data.error);
    return data;
  }
  let res;
  try {
    res = await fetch(path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
  } catch(e) {
    throw new Error('Cannot reach the game server. Your last browser save has been kept. Please try again.');
  }
  let data;
  try { data = await res.json(); }
  catch(e) { throw new Error('The game server returned an unexpected response. Your last browser save has been kept. Please try again.'); }
  if(!res.ok) throw new Error(data.error || 'Request failed');
  return data;
}
function notice(s){$('notice').textContent=s; setTimeout(()=>{if($('notice').textContent===s)$('notice').textContent=''},5000)}
async function act(choice, details={}) {
  if(busy) return;
  setBusy(true);
  try {
    acceptGame(await request('/api/action', {save_token:saveToken, choice, ...details}));
  } catch(error) {
    notice(error.message);
  } finally {
    setBusy(false);
  }
}
function moveRequirements(key, g=game, foodKey=null) {
  const requirements = [];
  const need = (label, have, quantity, issue) => requirements.push({label, have, quantity, met:have >= quantity, issue});
  const prerequisite = (label, met, issue) => requirements.push({label, have:met ? 'Yes' : 'No', quantity:'Yes', met:!!met, issue});
  if(key !== 'sleep') {
    const minutes = moveMinutes(key, g);
    requirements.push({label:'Time before sleep', have:duration(g.awake_remaining), quantity:duration(minutes),
      met:minutes <= g.awake_remaining && g.scene !== 'sleep', issue:`Sleep first: this move needs ${duration(minutes)} before the 20-hour awake limit`});
  }
  if(key === 'cook') prerequisite('Lit campfire', g.fire, 'Light a campfire first');
  if(key === 'cook') need('Raw meat', g.resources.raw_meat || 0, 1, 'You need at least 1 portion of raw meat');
  if(key === 'eat') {
    const food = g.foods?.[foodKey];
    if(food) need(food.name, food.available, food.serving || 1, `No ${food.name.toLowerCase()} stored`);
    else prerequisite('Stored food', Object.values(g.foods || {}).some(food => food.available > 0), 'Gather or hunt for food first');
  }
  if(key === 'bandage') need('Bandages', g.items.bandage || 0, 1, 'Craft a bandage first');
  if(key === 'forage') need('Cattails at pond', g.cattails, 1, 'No cattails left to gather');
  if(key === 'signal') {
    prerequisite('Lookout found', g.discovered_signal, 'Explore to find the ranger lookout first');
    need('Wood', g.resources.wood || 0, 8, 'You need 8 wood for a signal');
    need('Coal', g.resources.coal || 0, 2, 'You need 2 coal for a signal');
  }
  return requirements;
}
function moveIssue(key, g=game, foodKey=null) {
  return moveRequirements(key, g, foodKey).find(requirement => !requirement.met)?.issue || '';
}
function showMoveRequirements(requirements) {
  $('move-cost').replaceChildren();
  requirements.forEach(({label, have, quantity, met}) => {
    const row = node('li', met ? 'met' : 'missing');
    row.append(node('span', '', label), node('b', '', `${have} / ${quantity}`));
    $('move-cost').append(row);
  });
  if(!requirements.length) {
    const row = node('li', 'met');
    row.append(node('span', '', 'No materials or equipment needed.'));
    $('move-cost').append(row);
  }
}
function showFood(key) {
  const food = game.foods?.[key];
  if(!food) return;
  selectedFood = key;
  if($('food-choices')) for(const button of $('food-choices').children) {
    const selected = button.dataset.food === key;
    button.classList.toggle('selected', selected);
    if(selected) button.setAttribute('aria-describedby', 'move-description move-status');
    else button.removeAttribute('aria-describedby');
  }
  $('move-name').textContent = food.name;
  $('move-description').textContent = food.description;
  showMoveRequirements(moveRequirements('eat', game, key));
  const minutes = moveMinutes('eat');
  const unit = food.serving === 1 ? food.unit : food.units;
  $('move-effort').textContent = `Takes ${duration(minutes)}; finishes on ${finishesAt(minutes)}. Time before sleep: ${duration(game.awake_remaining)}.`;
  if(food.available > 0) $('move-effort').textContent += ` Eats ${food.serving} ${unit} and restores up to ${food.hunger_gain} hunger.`;
  const issue = moveIssue('eat', game, key);
  $('move-status').textContent = issue ? `${issue}.` : `Click ${food.name} above to eat it.`;
  $('move-status').classList.toggle('blocked', !!issue);
}
function renderFoodOptions(g) {
  if(!$('food-choices')) return;
  $('food-choices').replaceChildren();
  const foods = foodEntries(g);
  if(!g.foods?.[selectedFood]) selectedFood = g.foods?.cooked_meat?.available > 0 ? 'cooked_meat' : (foods.find(([,food]) => food.available > 0) || foods[0] || [null])[0];
  foods.forEach(([key, food]) => {
    const button = node('button', 'food-choice');
    button.type = 'button';
    button.dataset.food = key;
    button.setAttribute('aria-disabled', String(!!moveIssue('eat', g, key)));
    button.setAttribute('aria-controls', 'move-details');
    const unit = food.available === 1 ? food.unit : food.units;
    button.append(node('strong', '', food.name), node('small', '', `${food.available} ${unit}`));
    button.onpointermove = () => { if(selectedFood !== key) showFood(key); };
    button.onfocus = () => showFood(key);
    button.onclick = () => {
      showFood(key);
      if(!moveIssue('eat', game, key)) act('eat', {food:key});
    };
    $('food-choices').append(button);
  });
}
function showMove(key) {
  const choice = game.choices.find(([choiceKey]) => choiceKey === key);
  if(!choice) return;
  selectedMove = key;
  for(const button of $('moves').children) {
    const selected = button.dataset.move === key;
    button.classList.toggle('selected', selected);
    if(selected) button.setAttribute('aria-describedby', 'move-description move-status');
    else button.removeAttribute('aria-describedby');
    if(button.dataset.move === 'eat') button.setAttribute('aria-expanded', String(key === 'eat'));
  }
  $('move-name').textContent = choice[1];
  $('move-description').textContent = game.activities?.[key]?.description || 'Carry out this move.';
  if($('sleep-options')) $('sleep-options').hidden = key !== 'sleep';
  if($('food-options')) $('food-options').hidden = key !== 'eat';
  if(key === 'eat' && $('food-choices') && selectedFood) {
    showFood(selectedFood);
    return;
  }
  showMoveRequirements(moveRequirements(key));
  const minutes = moveMinutes(key);
  if(key === 'sleep') {
    if($('sleep-hours-value')) $('sleep-hours-value').textContent = `${sleepHours} hours`;
    if($('sleep-hours')) $('sleep-hours').setAttribute('aria-valuetext', `${sleepHours} hours`);
    $('move-effort').textContent = `Sleep for ${sleepHours} hours and wake on ${finishesAt(minutes)}. Resets time awake to zero; your next awake period can last up to 20 hours.`;
  } else {
    $('move-effort').textContent = `Takes ${duration(minutes)}; finishes on ${finishesAt(minutes)}. Hunger decreases by ${hungerCost(minutes)}. Time before sleep: ${duration(game.awake_remaining)}.`;
  }
  if(key === 'signal') $('move-effort').textContent += ` Rescue signals: ${game.signal_progress} / 3.`;
  const issue = moveIssue(key);
  $('move-status').textContent = issue ? `${issue}.` : key === 'sleep' ? `Click Sleep to rest for ${sleepHours} hours.` : 'Click this move to perform it.';
  $('move-status').classList.toggle('blocked', !!issue);
}
function setMovesMenuOpen(open, restoreFocus=false) {
  if(!$('moves-toggle') || !$('moves-menu')) {
    movesMenuOpen = false;
    return;
  }
  movesMenuOpen = open && !$('moves-wrap').hidden;
  $('moves-toggle').setAttribute('aria-expanded', String(movesMenuOpen));
  $('moves-menu').hidden = !movesMenuOpen;
  if(movesMenuOpen) {
    setCraftMenuOpen(false);
    const selected = Array.from($('moves').children).find(button => button.dataset.move === selectedMove);
    if(selected) selected.focus({preventScroll:true});
  } else if(restoreFocus && !$('moves-wrap').hidden) $('moves-toggle').focus({preventScroll:true});
}
function renderMoves(g) {
  if(!$('moves-toggle') || !$('moves-menu')) return;
  const focusedMove = document.activeElement?.dataset?.move;
  const focusedFood = document.activeElement?.dataset?.food;
  const scrollTop = $('moves').scrollTop;
  $('moves-wrap').hidden = !['day','sleep'].includes(g.scene) || g.ended;
  $('moves-count').textContent = `${duration(g.awake_remaining)} LEFT AWAKE`;
  if($('moves-wrap').hidden) {
    setMovesMenuOpen(false);
    return;
  }
  if($('sleep-hours')) {
    const range = g.sleep_range || {min:4, max:9, step:1};
    sleepHours = Math.max(range.min, Math.min(range.max, sleepHours));
    $('sleep-hours').min = String(range.min);
    $('sleep-hours').max = String(range.max);
    $('sleep-hours').step = String(range.step);
    $('sleep-hours').value = String(sleepHours);
    if($('sleep-min')) $('sleep-min').textContent = `${range.min} hours`;
    if($('sleep-max')) $('sleep-max').textContent = `${range.max} hours`;
  }
  renderFoodOptions(g);
  $('moves').replaceChildren();
  if(!g.choices.some(([key]) => key === selectedMove)) selectedMove = (g.choices.find(([key]) => !moveIssue(key, g)) || g.choices[0] || [null])[0];
  g.choices.forEach(([key, label]) => {
    const issue = moveIssue(key, g);
    const button = node('button', 'recipe');
    button.type = 'button';
    button.dataset.move = key;
    button.setAttribute('aria-disabled', String(key !== 'eat' && !!issue));
    button.setAttribute('aria-controls', key === 'eat' ? 'food-options' : 'move-details');
    if(key === 'eat') button.setAttribute('aria-expanded', 'false');
    button.append(node('strong', '', label), node('small', '', key === 'eat' ? 'Hover or click to choose food' : issue || `${duration(moveMinutes(key, g))} · Click to ${key === 'sleep' ? 'sleep' : 'act'}`));
    button.onpointermove = () => { if(selectedMove !== key) showMove(key); };
    button.onfocus = () => showMove(key);
    button.onclick = () => {
      showMove(key);
      if(key === 'eat') {
        const choices = Array.from($('food-choices')?.children || []);
        const first = choices.find(button => button.getAttribute('aria-disabled') === 'false') || choices[0];
        if(first) first.focus({preventScroll:window.innerWidth > 600});
        else notice('Refresh the page to show the food choices.');
        return;
      }
      if(!moveIssue(key)) act(key, key === 'sleep' ? {hours:sleepHours} : {});
    };
    $('moves').append(button);
  });
  if(selectedMove) showMove(selectedMove);
  if(movesMenuOpen && focusedMove) {
    const focused = Array.from($('moves').children).find(button => button.dataset.move === focusedMove);
    if(focused) focused.focus({preventScroll:true});
  } else if(movesMenuOpen && focusedFood && selectedMove === 'eat' && $('food-choices')) {
    const focused = Array.from($('food-choices').children).find(button => button.dataset.food === focusedFood);
    if(focused) focused.focus({preventScroll:true});
  }
  $('moves').scrollTop = scrollTop;
}
function craftIssue(key, g=game) {
  const recipe = g.recipes[key];
  if(!['bandage','fire','shelter'].includes(key) && g.items[key]) return 'Already equipped';
  if(key === 'shelter' && g.shelter === 'None') return 'Build a shelter first';
  if(g.scene === 'sleep' || recipe.minutes > g.awake_remaining) return `Sleep first: crafting needs ${duration(recipe.minutes)}`;
  if(Object.entries(recipe.cost).some(([resource, quantity]) => (g.resources[resource] || 0) < quantity)) return 'Missing materials';
  return '';
}
function showRecipe(key) {
  const recipe = game.recipes[key];
  if(!recipe) return;
  selectedRecipe = key;
  for(const button of $('recipes').children) {
    const selected = button.dataset.recipe === key;
    button.classList.toggle('selected', selected);
    if(selected) button.setAttribute('aria-describedby', 'recipe-description recipe-status');
    else button.removeAttribute('aria-describedby');
  }
  $('recipe-name').textContent = recipe.name;
  $('recipe-description').textContent = recipe.description;
  $('recipe-cost').replaceChildren();
  Object.entries(recipe.cost).forEach(([resource, quantity]) => {
    const have = game.resources[resource] || 0;
    const row = node('li', have >= quantity ? 'met' : 'missing');
    row.append(node('span', '', labels[resource] || resource), node('b', '', `${have} / ${quantity}`));
    $('recipe-cost').append(row);
  });
  $('recipe-effort').textContent = `Takes ${duration(recipe.minutes)}; finishes on ${finishesAt(recipe.minutes)}. Hunger decreases by ${hungerCost(recipe.minutes)}. Time before sleep: ${duration(game.awake_remaining)}.`;
  const issue = craftIssue(key);
  $('recipe-status').textContent = issue ? `${issue}.` : 'Click this item to craft it.';
  $('recipe-status').classList.toggle('blocked', !!issue);
}
function setCraftMenuOpen(open, restoreFocus=false) {
  if(!$('craft-toggle') || !$('craft-menu')) {
    craftMenuOpen = false;
    return;
  }
  craftMenuOpen = open && !$('craft-wrap').hidden;
  $('craft-toggle').setAttribute('aria-expanded', String(craftMenuOpen));
  $('craft-menu').hidden = !craftMenuOpen;
  if(craftMenuOpen) {
    setMovesMenuOpen(false);
    const selected = Array.from($('recipes').children).find(button => button.dataset.recipe === selectedRecipe);
    if(selected) selected.focus({preventScroll:true});
  } else if(restoreFocus && !$('craft-wrap').hidden) $('craft-toggle').focus({preventScroll:true});
}
function renderCrafting(g) {
  if(!$('craft-toggle') || !$('craft-menu')) {
    $('craft-wrap').hidden = true;
    return;
  }
  const focusedRecipe = document.activeElement?.dataset?.recipe;
  const scrollTop = $('recipes').scrollTop;
  $('craft-wrap').hidden = g.scene !== 'day' || g.ended;
  $('craft-count').textContent = `${Object.keys(g.recipes).length} RECIPES`;
  if($('craft-wrap').hidden) setCraftMenuOpen(false);
  $('recipes').replaceChildren();
  const recipes = Object.entries(g.recipes);
  if(!g.recipes[selectedRecipe]) selectedRecipe = (recipes.find(([key]) => !craftIssue(key, g)) || recipes[0] || [null])[0];
  recipes.forEach(([key, recipe]) => {
    const issue = craftIssue(key, g);
    const button = node('button', 'recipe');
    button.type = 'button';
    button.dataset.recipe = key;
    // Keep unavailable items focusable so their requirements can still be inspected.
    button.setAttribute('aria-disabled', String(!!issue));
    button.setAttribute('aria-controls', 'craft-details');
    button.append(node('strong', '', recipe.name), node('small', '', issue || `${duration(recipe.minutes)} · Click to craft`));
    // State updates can move the menu under a stationary pointer after crafting.
    button.onpointermove = () => { if(selectedRecipe !== key) showRecipe(key); };
    button.onfocus = () => showRecipe(key);
    button.onclick = () => {
      showRecipe(key);
      if(!craftIssue(key)) act('craft:' + key);
    };
    $('recipes').append(button);
  });
  if(selectedRecipe) showRecipe(selectedRecipe);
  if(craftMenuOpen && focusedRecipe) {
    const focused = Array.from($('recipes').children).find(button => button.dataset.recipe === focusedRecipe);
    if(focused) focused.focus({preventScroll:true});
  }
  $('recipes').scrollTop = scrollTop;
}
function render(g) {
  const enteringSleep = g.scene === 'sleep' && game?.scene !== 'sleep';
  game=g;
  $('player-name').textContent=g.name;
  $('location').textContent=g.location;
  $('chapter').textContent=g.ended ? (g.victory?'SURVIVED / RESCUED':'GAME OVER') : g.scene === 'day' || (g.scene === 'sleep' && g.resume_scene === 'day' && g.day > 1) ? 'CHAPTER II / ENDURE':'CHAPTER I / THE AWAKENING';
  $('subtitle').textContent=`Northwestern Canada · Day ${String(g.day).padStart(2,'0')} · ${g.clock}`;
  $('daytag').textContent=`DAY ${String(g.day).padStart(2,'0')} · ${g.clock}`;
  for(const k of ['health','hunger','warmth']){$(`${k}-val`).textContent=`${g[k]} / 100`; $(`${k}-bar`).style.width=g[k]+'%'}
  for(const k of ['day','shelter']) $(k).textContent=g[k];
  if($('clock')) $('clock').textContent = g.clock;
  if($('awake')) $('awake').textContent = `${duration(g.awake_minutes)} / 20h`;
  if($('time-left')) $('time-left').textContent = duration(g.awake_remaining);
  if($('sleep-deadline')) $('sleep-deadline').textContent = finishesAt(g.awake_remaining, g);
  if($('fatigue-notice')) {
    $('fatigue-notice').hidden = g.ended || (g.scene !== 'sleep' && g.awake_remaining >= 180);
    $('fatigue-notice').textContent = g.scene === 'sleep'
      ? 'Time to sleep. Open Daily Moves, choose how long to rest, then click Sleep.'
      : `You can stay awake for ${duration(g.awake_remaining)} more. Longer activities require sleep first.`;
  }
  $('fire').textContent=g.fire?'Burning':'Out'; $('signal').textContent=g.signal_progress+' / 3';
  $('story').replaceChildren();
  g.journal.slice(-5).forEach((entry,i)=>{let p=node('p',i===g.journal.slice(-5).length-1?'latest':'',entry.time ? `Day ${entry.day}, ${entry.time} — ${entry.text}` : entry.text);$('story').appendChild(p)});
  $('choices').replaceChildren();
  $('choices-title').textContent=g.ended ? (g.victory?'YOU SURVIVED':'YOUR JOURNEY HAS ENDED') : g.scene === 'sleep' ? 'TIME TO SLEEP' : 'YOUR NEXT MOVE';
  if(g.ended){let b=node('button','choice primary','PLAY AGAIN →'); b.onclick=()=>$('restart').click();$('choices').appendChild(b)}
  else if(!['day','sleep'].includes(g.scene) || !$('moves-toggle') || !$('moves-menu')) g.choices.forEach(([key,label])=>{const b=node('button','choice',label); b.onclick=()=>act(key,key==='sleep'?{hours:sleepHours}:{}); if(g.scene==='day' && moveIssue(key,g)) b.disabled=true; $('choices').appendChild(b)});
  $('resources').replaceChildren();
  Object.entries(g.resources).filter(([key]) => !$('food-stores') || !g.foods?.[key]).forEach(([key, value]) => {
    const entry = node('div', 'resource');
    entry.append(node('span', '', labels[key] || key), node('b', '', String(value)));
    $('resources').append(entry);
  });
  if($('food-stores')) {
    $('food-stores').replaceChildren();
    foodEntries(g).forEach(([key, food]) => {
      const entry = node('div', 'resource');
      entry.append(node('span', '', food.name), node('b', '', String(g.resources[key] || 0)));
      $('food-stores').append(entry);
    });
  }
  $('items').replaceChildren(); const entries=Object.entries(g.items).filter(([k,v])=>v>0); if(!entries.length)$('items').textContent='No equipment yet'; else entries.forEach(([k,v])=>$('items').append(node('span','tag',k.replaceAll('_',' ') + (v>1?' ×'+v:''))));
  $('skills').replaceChildren();Object.entries(g.skills).forEach(([k,v])=>{const e=node('div','kv');e.append(node('span','',k[0].toUpperCase()+k.slice(1)),node('b','',String(v)));$('skills').append(e)});
  renderMoves(g);
  renderCrafting(g);
  if(enteringSleep && !g.ended) setMovesMenuOpen(true);
  $('modal').classList.add('hidden');
}
$('begin').onclick = async () => {
  if(busy) return;
  const button = $('begin');
  const label = button.textContent;
  let error = $('start-error');
  if(!error) {
    error = node('p');
    error.id = 'start-error';
    error.setAttribute('role', 'alert');
    button.after(error);
  }
  error.hidden = true;
  setBusy(true);
  button.textContent = 'STARTING YOUR JOURNEY...';
  try {
    const g = await request('/api/new', {name:$('name').value});
    selectedRecipe = null;
    selectedMove = null;
    selectedFood = null;
    sleepHours = 8;
    setMovesMenuOpen(false);
    setCraftMenuOpen(false);
    acceptGame(g);
  } catch(e) {
    error.textContent = e.message;
    error.hidden = false;
  } finally {
    setBusy(false);
    button.textContent = label;
  }
};
$('name').addEventListener('keydown',e=>{if(e.key==='Enter')$('begin').click()});
$('restart').onclick=()=>{setCraftMenuOpen(false);setMovesMenuOpen(false);selectedRecipe=null;selectedMove=null;selectedFood=null;sleepHours=8;if($('start-error'))$('start-error').hidden=true;$('modal').classList.remove('hidden');$('name').focus()};
$('save').onclick = () => {
  if(busy || !saveToken) return;
  try {
    writeBrowserSave(SAVE_KEYS.checkpoint, saveToken);
    $('load-checkpoint').hidden = false;
    notice('Checkpoint saved in this browser.');
  } catch(error) {
    showGameError(error.message);
  }
};
$('load').onclick = () => loadBrowserSave(SAVE_KEYS.checkpoint, 'Saved checkpoint loaded.');
$('continue').onclick = () => loadBrowserSave(SAVE_KEYS.current, 'Journey continued.');
$('load-checkpoint').onclick = () => loadBrowserSave(SAVE_KEYS.checkpoint, 'Saved checkpoint loaded.');
if($('craft-toggle')) $('craft-toggle').onclick = () => setCraftMenuOpen(!craftMenuOpen);
if($('moves-toggle')) $('moves-toggle').onclick = () => setMovesMenuOpen(!movesMenuOpen);
if($('sleep-hours')) $('sleep-hours').oninput = () => {
  sleepHours = Number($('sleep-hours').value);
  const button = Array.from($('moves').children).find(button => button.dataset.move === 'sleep');
  if(button) button.querySelector('small').textContent = `${duration(sleepHours * 60)} · Click to sleep`;
  showMove('sleep');
};
document.addEventListener('keydown', event => {
  if(event.key === 'Escape' && movesMenuOpen) {
    event.preventDefault();
    setMovesMenuOpen(false, true);
  }
  if(event.key === 'Escape' && craftMenuOpen) {
    event.preventDefault();
    setCraftMenuOpen(false, true);
  }
});
document.addEventListener('pointerdown', event => {
  if(movesMenuOpen && !$('moves-wrap').contains(event.target)) setMovesMenuOpen(false);
  if(craftMenuOpen && !$('craft-wrap').contains(event.target)) setCraftMenuOpen(false);
});
$('runtime-retry').onclick = initializeGame;
async function initializeGame() {
  setBusy(true);
  $('start-error').hidden = true;
  $('runtime-retry').hidden = true;
  try {
    if(browserMode) {
      $('runtime-status').textContent = 'Loading the game. The first visit may take a moment…';
      const runtimeURL = new URL('./browser_runtime.mjs', import.meta.url);
      runtimeURL.search = new URL(import.meta.url).search;
      const {createBrowserRuntime} = await import(runtimeURL.href);
      browserRuntime = await createBrowserRuntime(message => {
        $('runtime-status').textContent = message;
      });
    }
    runtimeReady = true;
    $('runtime-status').textContent = 'Ready to begin.';
    setBusy(false);
    await restoreOnOpen();
  } catch(error) {
    runtimeReady = false;
    $('runtime-status').textContent = 'The game could not load. Check your connection, then retry.';
    $('runtime-retry').hidden = false;
    showGameError(error.message);
    setBusy(false);
  }
}
initializeGame();
