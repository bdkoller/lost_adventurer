"""Journal narration inspired by original_java.txt.

Use present tense and second person. Fragments joined by the engine should read
as a continuous scene without repeating choices or assuming an outcome.
"""

ORIGINAL_DIALOGUE = {
    'awakening': (
        'Wind carries loose snow across your sleeves as you wake beneath the pines. '
        'You push yourself upright and find your coat beside you, torn and stiff with dirt. '
        'It is little protection against the Canadian wilderness, but you pull it on and work your fingers back into the sleeves.\n\n'
        'A pale sun shows through the tree tops. To your right, the forest opens onto a white clearing and a frozen pond; '
        'to your left, a cave mouth disappears into the hillside. Ahead, trees crowd together as far as you can see. '
        'You stand for a moment, listening for something besides the wind, before choosing a direction.'
    ),
    'clearing': (
        'The last branches scrape across your coat as you emerge beside the frozen pond. '
        'Without the trees to break it, the wind finds every gap in your clothing. '
        'You turn your back to it and study the edge of the clearing for somewhere to make camp.\n\n'
        'Fallen sticks and logs could become a crude hut. There is enough packed snow for an igloo, too, '
        'though shaping a roof that will hold is another matter. Either would be better than facing the cold in the open.'
    ),
    'forest': (
        'You pick your way between the trunks until the trees thin around a small clearing. '
        'A rabbit darts into the brush on your left. Beyond it, crows circle a low mound in the snow, '
        'while a frozen pond lies quiet to your right.\n\n'
        'There is food here, if you can get it, and enough fallen wood to begin a shelter. '
        'You set about finding a place to camp, weighing a hut of sticks and logs against the deeper snow where an igloo might stand.'
    ),
    'body': (
        'Rounding a pine larger than the others, you catch your foot on something beneath the snow and fall hard. '
        'You push yourself up, turn to see what tripped you, and find a boot. A man sits against the trunk, '
        'half buried in the drift. He has been dead long enough for the snow to settle undisturbed around him.\n\n'
        'His thick parka and cargo pants look far warmer than your torn coat and jeans. '
        'Your hands ache inside your sleeves as you look from his clothing to his face, reluctant to reach for either.'
    ),
    'take_clothes': (
        'You work the clothing free with stiff fingers, trying not to look at the man longer than you have to. '
        'The parka holds your warmth almost at once. You replace your trousers, tear the old jeans into strips for bandages, '
        'and search the pockets before moving on. There is nothing else to take.'
    ),
    'leave_clothes': (
        'You draw your hands back and leave the clothing where it is. After a moment you brush snow from your own coat '
        'and continue between the trees. Cold works through the torn seams, and you find yourself thinking about the parka '
        'long after the man is out of sight.'
    ),
    'tipi': (
        'Farther on, the trees open around a small, crude tipi and a rough fire pit. '
        'A few embers remain beneath the ash; you nurse them into flame and crouch beside the heat. '
        'Movement in the nearby brush draws your attention to rabbits slipping between the trunks. '
        'With somewhere to shelter at last, you can turn your attention to food.'
    ),
    'cave_entrance': (
        'The ground rises toward a dark opening in the rock. You stop at the mouth and let your eyes adjust, '
        'but the daylight reaches only a short way inside. The entrance offers cover from the wind; '
        'whatever lies beyond it remains hidden. You listen before taking another step.'
    ),
    'empty_cave': (
        'Your footsteps sound loud in the still air. The cave is dry and sheltered, and for the first time '
        'the wind no longer pulls at your coat. You venture only as far as the fading light allows, '
        'then return to the mouth and sit with your back against the wall.\n\n'
        'From here you can watch the trees without sitting in the weather. It could serve as a shelter, '
        'but there is still food to find, a fire to build, and no sign that anyone is coming for you. '
        'You let yourself rest for a moment before getting back to your feet.'
    ),
    'bear_escape': (
        'A heavy shape moves in the darkness, and a bear surges toward the entrance. '
        'You stumble back into the clearing with it close behind. Claws catch your coat and tear across your back and arms '
        'before your hand closes around a loose rock. You hurl it at the bear and keep moving '
        'until the crashing footsteps turn away. Only then do you stop and feel how badly you are shaking.'
    ),
    'bear_shelter': (
        'The cave is out of reach now. You press a hand against your torn sleeve and look for somewhere else to stop: '
        'low pine branches that might break the wind, or a bank of snow deep enough to hollow out. '
        'Lying down where you stand would be easier, but your damaged coat offers little comfort.'
    ),
    'snow_hollow': (
        'You scrape at the snow until your hands ache, working slowly whenever the movement pulls at your wounds. '
        'The hollow is only deep enough to sit in, but its walls take some of the wind off your shoulders. '
        'You pull up your hood and ease yourself inside for a moment before deciding how to find food.'
    ),
    'pine_cover': (
        'You make for the lowest branches, stopping whenever the pain in your back forces you to. '
        'Under the pines, fallen needles show through the snow and the wind loses some of its force. '
        'You clear a space against a trunk and lower yourself carefully onto it. It will have to serve as shelter '
        'while you work out what you can manage for food.'
    ),
    'open_sky': (
        'You draw your coat around you, then feel the ragged opening across its back. '
        'There is no comfortable way to cover it. Too weary to build anything, you stamp down a patch of snow '
        'and decide to make do in the open. The thought of lying there is enough to make you hesitate, '
        'but for now you turn to the more immediate problem of finding food.'
    ),
    'wooden_hut': (
        'Gathering wood takes longer than setting it in place. You drag the heavier pieces to camp, '
        'brace them together, and fill the worst gaps with smaller branches. The finished hut leans enough '
        'to make you uneasy, but it puts a roof between you and the sky. '
        'You coax a small campfire into life nearby and hold your hands over it until feeling returns.'
    ),
    'igloo_choice': (
        'You kneel to test the snow, pressing it between your hands to see how firmly it holds. '
        'A small dome would be quicker to shape and easier to brace. A larger one could give you more room, '
        'but every extra span of roof would have to support its own weight. You mark out a space before beginning.'
    ),
    'large_igloo': (
        'You build the dome a little at a time, packing each new section against the last and pausing '
        'to check the curve above you. By the time the roof closes, your sleeves are wet and your shoulders ache. '
        'The snow still needs to harden, so you leave it alone and turn to a small campfire near the entrance.'
    ),
    'small_igloo': (
        'You keep the dome low, shaping a space just large enough to curl up in. '
        'The narrow roof holds as you pack the final snow into place, and crawling inside takes '
        'your shoulders out of the wind. Once the entrance is clear, you gather enough kindling '
        'to set a campfire going nearby.'
    ),
    'igloo_collapse': (
        'A crack travels across the roof just as you begin to trust it. You scramble clear '
        'and watch the dome fold into the hollow beneath it. After standing over the wreckage for a moment, '
        'you begin again on a smaller circle. The second shelter holds; you leave it to firm up '
        'while you put together a campfire.'
    ),
    'dinner_prompt': (
        'With camp taking shape, you can finally pay attention to your hunger. '
        'Rabbits move through the brush, cattail stalks stand along the frozen pond, '
        'and crows keep returning to the same low mound beyond the clearing. '
        'You watch each in turn, judging which is worth the effort.'
    ),
    'evening_prompt': (
        'You take stock of the camp and the aches you have been ignoring. '
        'There are still useful supplies within reach, but sitting down for a while is becoming difficult to resist. '
        'You weigh what to leave for later against what you can manage before resting.'
    ),
    'relax': (
        'You settle into the most sheltered corner of camp and let your hands lie still in your lap. '
        'Without another task to hurry toward, you notice how sore your shoulders have become. '
        'For a while you simply listen to the wind and give the ache time to ease.'
    ),
    'prepare': (
        'You stay within sight of camp, hauling back fallen wood and working loose stones from the frozen ground. '
        'Dark lumps near the base of a tree turn out to be coal. By the time you carry the last load back, '
        'you have a small stockpile and a much stronger desire to sit down.'
    ),
    'both': (
        'You rest long enough for the trembling in your hands to settle, then get up before you can talk yourself out of it. '
        'A short circuit of the nearby trees yields wood, loose stones, and a few lumps of coal. '
        'You stack them close to camp and return to the place where you were sitting.'
    ),
    'rabbit_caught': (
        'You follow the movement through the brush and wait for a rabbit to pause in the open. '
        'This time your chance holds. You carry it back to camp and work slowly through the unpleasant task of dressing it.'
    ),
    'rabbit_missed': (
        'The rabbits keep just beyond reach, vanishing into cover whenever you find a clear approach. '
        'Eventually you turn back toward camp with empty hands, reluctant to spend any longer chasing tracks through the snow.'
    ),
    'roast_meat': (
        'You turn the meat over the fire until it is cooked through, then eat carefully while it is still hot. '
        'For a few quiet minutes, the warmth of the meal is all you pay attention to.'
    ),
    'cook_meat': (
        'You tend the fire and turn a portion of raw meat over the heat until it is cooked through. '
        'Once it is ready, you wrap it carefully and set it with your supplies for a later meal.'
    ),
    'eat_cooked_meat': (
        'You unwrap a portion of cooked meat and settle down to eat it slowly. '
        'For a few quiet minutes you can pay attention to the meal instead of the work still waiting outside camp.'
    ),
    'eat_raw_meat': (
        'You cut a portion from your stored raw meat and eat it in small, reluctant bites. '
        'It is tough and cold, but for now your hunger wins out over the thought of preparing it.'
    ),
    'eat_cattails': (
        'You take {amount} cattail {unit} from your stores and work through the edible parts at an unhurried pace. '
        'It is a plain meal, but there is comfort in finding something to eat without another chase through the trees.'
    ),
    'pick_cattails': (
        'At the edge of the pond, you brush snow from the cattails and begin working the stalks free. '
        'The ice creaks beneath the bank as you gather what you can reach.'
    ),
    'doe': (
        'The crows lift noisily as you approach a small doe half buried in the snow. '
        'You kneel beside it and clear enough of the drift to see what can be salvaged. '
        'There is usable meat here, though freeing it is cold, awkward work.'
    ),
    'elk': (
        'Beneath the crows lies an elk, its remains scattered across the edge of a drift. '
        'Something has already fed well here. You keep looking toward the trees as you kneel '
        'to work at the meat still frozen against the carcass.'
    ),
    'rabbit': (
        'The mound is smaller than it looked from camp. Beneath the loose snow, you find a frozen rabbit '
        'that the crows have been picking at. You dig it free with your hands and brush away the ice '
        'to see how much is worth carrying back.'
    ),
    'wolf_knife': (
        'A wolf bursts from behind you, jaws snapping at your leg. You twist toward it with your knife drawn '
        'and catch it across the forehead as it comes in again. It recoils, snarling, then backs into the trees. '
        'You keep the blade raised until the movement in the brush has stopped.'
    ),
    'wolf_rock': (
        'A wolf comes at you from behind and knocks you into the snow. You push against its neck, '
        'scrabbling for a grip while its jaws snap close to your sleeve. Your hand finds a loose rock; '
        'you strike with it until the wolf pulls away. By the time you get to your feet, it is disappearing between the trunks.'
    ),
    'wolf_pack': 'Wolves spread out between the trees, cutting across your path until you find yourself inside a tightening circle. ',
    'pack_torch': (
        'You keep the torch between yourself and the nearest muzzle, turning whenever another wolf edges closer. '
        'The flame makes them hesitate, but none will leave. At last you throw it at the largest animal. '
        'It yelps and breaks away, taking the others with it. The torch lands in the snow and gutters out '
        'while you stand listening for their return.'
    ),
    'pack_knife': (
        'You turn with your knife held close, waiting for the first rush. A wolf leaps, and you meet it with the blade; '
        'the others close in while you struggle to keep your feet. When they finally break away, one animal lies still in the snow. '
        'You wait until the pack is gone before kneeling to recover its hide, working quickly and glancing up at every sound.'
    ),
    'pack_unarmed': (
        'With nothing to keep them at a distance, you lash out whenever one comes close. '
        'The pack knocks you down, and for a time there is only snow, fur, and the effort of keeping your arms over your throat. '
        'You force a way through a gap and stagger clear before they can close around you again.'
    ),
    'wolf_knife_fatal': (
        'A wolf lunges from behind you. You reach for your knife, but its weight carries you into the snow '
        'before you can bring the blade around. You struggle to turn beneath it, and your grip loosens '
        'as the attack takes the last of your strength.'
    ),
    'wolf_rock_fatal': (
        'A wolf catches you from behind and drags you down. Your fingers close on a rock, '
        'but the first desperate swing fails to loosen its jaws. You try to lift your arm again '
        'and find you no longer have the strength. The wolf does not let go.'
    ),
    'pack_torch_fatal': (
        'You swing the torch toward the nearest wolf, leaving another an opening at your back. '
        'The flame falls into the snow as you go down. Before you can reach it, '
        'the pack closes over you and your struggle falls still.'
    ),
    'pack_knife_fatal': (
        'You draw your knife and turn toward the first wolf, but another strikes while you are facing away. '
        'You fall beneath the pack with the blade trapped against your side. '
        'Your last attempts to push them back weaken, then stop.'
    ),
    'pack_unarmed_fatal': (
        'You raise your arms as the wolves rush together. Their weight drives you into the snow, '
        'and you cannot keep three sets of jaws away. You fight to rise until there is no strength left to spend.'
    ),
    'bear_fatal': (
        'A bear surges out of the cave before you can back away. You reach for something to throw, '
        'but the first blow sends you into the snow. You try to crawl clear; '
        'its weight comes down again, and you do not rise.'
    ),
    'cave_retreat': (
        'You stand listening to the dark for another moment, then step back into the open. '
        'Cold air catches your face as you return toward the trees, still uncertain whether '
        'you have passed up a shelter or avoided something worse.'
    ),
}
