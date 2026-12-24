"""
story.py -- the ADVENTURE: twelve chapters, a twist, a final boss, an ending.
=============================================================================

🧒 KID ZONE: change the words, add quests, or write a whole new ending!

Every chapter has:
    "pages"   the story, one page at a time: (critter to show, words)
    "hush"    0, or how strong wild critters are EVERYWHERE in this chapter
    "quests"  one after another

A quest "need" is (what, which, how many):
    "got"     collect an item             "made"     craft an item
    "placed"  build a thing               "visited"  walk into a building
    "caught"  different critters owned    "evolved"  evolve critters
    "level"   reach a level               "beat"     "arena" = win matches
    "did"     "job" = finish jobs (J)     "cleared"  beat a land's dungeon boss
    "gem"     beat a guardian ("echo forest" = the second fight)
    "won"     finish the story
The counting starts with a new game, so "did 40 jobs" means 40 in total.

HOW LONG IS IT?  Run  python how_long.py  to find out! To make the whole
adventure shorter or longer, change XP_PER_LEVEL in settings.py.
"""


from critters import CRITTERS


def quest(text, need, after=(), **gift):
    """after = story pages to read when the quest is done."""
    return {"text": text, "need": need, "gift": gift, "after": after}


CHAPTERS = [
    {"title": "1. The Quiet Island", "hush": 0, "pages": [
        (None, "You wake up on a warm beach road. There is a village, and a green field, and... no sound. "
               "The birds open their beaks, but nothing comes out."),
        ("bumbun", "\"You can hear me?\" says an old voice. It is the village Elder. \"Then you are the first in a "
                   "hundred days! Something is stealing the songs of Critter Isle. We call it the Hush.\""),
        (None, "\"The critters will follow you,\" says the Elder. \"Learn to live here first. Build. Craft. Make "
               "friends. Then we will find out who took our songs.\"")],
     "quests": [
        quest("Collect 6 wood: face a tree, hold SPACE", ("got", "wood", 6), berry=2),
        quest("Press C and craft a Workbench", ("made", "workbench", 1), wood=5),
        quest("Place the Workbench with E", ("placed", "workbench", 1), wood=3),
        quest("Stand by it and craft a Wood Pickaxe", ("made", "wood_pick", 1), fiber=4),
        quest("Hit a wild critter, then throw a charm (Q)", ("caught", "any", 2), charm=3),
        quest("Craft and place a Healing Nest", ("placed", "nest", 1), potion=2),
        quest("Craft more Leaf Charms (grass + berry)", ("made", "charm", 1), berry=3),
        quest("Visit the Shop in the village", ("visited", "shop", 1), coin=30),
        quest("Smash rocks, craft a Stone Pickaxe", ("made", "stone_pick", 1), coal=3),
        quest("Craft and place a Bed", ("placed", "bed", 1), treat=2,
              after=[(None, "That night you dream of a very long hallway. At the end somebody is humming. When you wake up, you can't remember the tune.")]),
        quest("Press J, pick a job, and finish it", ("did", "job", 1), coin=20),
        quest("Build your own Cabin and go inside", ("visited", "cabin", 1), star_lamp=2),
        quest("Win a match in the Battle Arena", ("beat", "arena", 1), coin=40),
        quest("Raise a critter to level 11", ("level", "any", 11), potion=3)]},

    {"title": "2. The Forest That Forgot", "hush": 0, "pages": [
        ("thornling", "\"Five guardians sleep at five shrines,\" says the Elder. \"Each one keeps a gem. The old "
                      "stories say the gems open the Star Gate. Maybe behind it we can find our songs.\""),
        ("gloomoth", "In Whisper Forest even the leaves don't whisper any more. Something with pale eyes watches "
                     "you from between the trees... and then it is gone.")],
     "quests": [
        quest("Own 8 different critters", ("caught", "any", 8), charm=5),
        quest("Finish 5 jobs in total", ("did", "job", 5), treat=3),
        quest("Raise a critter to level 14", ("level", "any", 14), potion=3),
        quest("Beat the guardian of Whisper Forest", ("gem", "forest", 1), iron_charm=3,
              after=[('thornling', 'The guardian bows and gives you the Leaf Gem. But when you walk away, it follows you to the edge of the trees. It pulls at your sleeve. It seems... worried.')]),
        quest("Clear the Mossy Burrow dungeon", ("cleared", "forest", 1), wake_tea=2,
              after=[('cragmaw', 'On the last wall of the Burrow somebody has cut five lines, like music paper. All five lines are empty.')]),
        quest("Evolve a critter", ("evolved", "any", 1), treat=3,
              after=[('bumbun', '"It grew because it trusts you," says the Elder. They look at your critter for a long time. "I had one just like it, once."')])]},

    {"title": "3. Sand Over Secrets", "hush": 0, "pages": [
        ("dunesnap", "The Leaf Gem hums in your pocket. One tiny note! It is the first music you have heard here."),
        ("scorchclaw", "In the Buried Temple you find a picture on the wall: five guardians standing in a ring. In the "
                       "middle is a big dark shape. The guardians are not looking at you. They are looking at IT.")],
     "quests": [
        quest("Melt iron bars in a Furnace", ("made", "iron", 1), iron=2),
        quest("Own 14 different critters", ("caught", "any", 14), iron_charm=2),
        quest("Finish 12 jobs in total", ("did", "job", 12), treat=3),
        quest("Raise a critter to level 20", ("level", "any", 20), big_potion=2),
        quest("Clear the Buried Temple dungeon", ("cleared", "desert", 1), iron_charm=3,
              after=[('dunesnap', 'Under the temple floor you find a tiny flute made of bone. It is a hundred years old. On it are two letters: E. J.')]),
        quest("Beat the guardian of the Golden Desert", ("gem", "desert", 1), big_potion=2,
              after=[('scorchclaw', 'The guardian drops the Sand Gem and then stands on it. You have to pull and pull. "It really did not want to let go," you tell the Elder. The Elder says nothing.')]),
        quest("Craft an Iron Pickaxe", ("made", "iron_pick", 1), iron_charm=3)]},

    {"title": "4. The Mountain's Heartbeat", "hush": 0, "pages": [
        ("cragmaw", "Boom... boom... boom. Deep under Rumble Mountains something is knocking, slowly, like a heart."),
        ("titanox", "A miner's old note says: \"We dug too deep and heard it cry. Not a scary cry. A lonely one. "
                    "We put the stones back.\"")],
     "quests": [
        quest("Own 20 different critters", ("caught", "any", 20), treat=5),
        quest("Win 5 matches in the Battle Arena", ("beat", "arena", 5), coin=100),
        quest("Finish 20 jobs in total", ("did", "job", 20), evo_crystal=1),
        quest("Raise a critter to level 26", ("level", "any", 26), big_potion=2),
        quest("Clear the Echo Mines dungeon", ("cleared", "mountain", 1), big_potion=3,
              after=[('titanox', 'At the bottom of the Echo Mines you shout HELLO. The echo answers: "hello... hello... is somebody there?"  You did not shout the last part.')]),
        quest("Beat the guardian of Rumble Mountains", ("gem", "mountain", 1), evo_crystal=1,
              after=[('titanox', 'Three gems. The knocking under the mountain is faster now, like footsteps running up a very long stair.')])]},

    {"title": "5. Letters in the Snow", "hush": 0, "pages": [
        ("frostag", "Someone has written in the snow, in letters as tall as houses: PLEASE STOP."),
        ("bumbun", "\"The Hush wants to scare us,\" says the Elder, but they don't sound sure. \"Keep going. Only two "
                   "gems left.\"")],
     "quests": [
        quest("Craft a Warm Coat for the snow", ("made", "warm_coat", 1), berry_pie=2),
        quest("Own 27 different critters", ("caught", "any", 27), iron_charm=5),
        quest("Finish 30 jobs in total", ("did", "job", 30), treat=5),
        quest("Raise a critter to level 32", ("level", "any", 32), big_potion=3),
        quest("Clear the Frozen Halls dungeon", ("cleared", "snow", 1), star_charm=1,
              after=[('duskwing', 'In the Frozen Halls there is a picture in the ice. A young trainer with a flute, a star dragon, and a lock with five holes. The trainer is crying.')]),
        quest("Beat the guardian of Snowy Peaks", ("gem", "snow", 1), evo_crystal=1,
              after=[('frostag', 'The guardian writes in the snow with one hoof: NOT PRIZES. The wind blows it away before you can ask.')])]},

    {"title": "6. Fire on the Last Shrine", "hush": 0, "pages": [
        ("infernox", "Ember Volcano is awake. Before the last shrine the guardian blocks the path. It cannot speak, "
                     "but it shakes its head: no, no, no."),
        (None, "Four gems are humming in your bag now. Under their song you hear something else. Far below your feet, "
               "something breathes in.")],
     "quests": [
        quest("Craft Lava Boots for the volcano", ("made", "lava_boots", 1), wake_tea=2),
        quest("Own 34 different critters", ("caught", "any", 34), star_charm=1),
        quest("Finish 42 jobs in total", ("did", "job", 42), treat=5),
        quest("Raise a critter to level 38", ("level", "any", 38), big_potion=3),
        quest("Clear the Dragon's Oven dungeon", ("cleared", "volcano", 1), star_charm=1,
              after=[('infernox', 'Behind the treasure, hot letters glow in the rock: "Whoever you are, please leave the last gem where it is. I am sorry. E. J."')]),
        quest("Beat the guardian of Ember Volcano", ("gem", "volcano", 1), star_charm=2,
              after=[('infernox', 'The guardian lets you take the Ember Gem. It lies down and puts its paws over its ears.'), ('bumbun', '"Elder?" you ask. "What is your name?"  They look at their shoes. "Juniper," they say. "Elder Juniper."')])]},

    {"title": "7. The Star Gate", "hush": 0, "pages": [
        (None, "All five gems sing together, and in the meadow the Star Gate begins to shine. Everybody in the village "
               "comes out to look. Tomorrow the songs will come home!"),
        ("aurorix", "Behind the Gate waits a dragon made of starlight. It is not happy to see you.")],
     "quests": [
        quest("Raise a critter to level 43", ("level", "any", 43), big_potion=3),
        quest("Enter the Star Gate in the meadow", ("gem", "star", 1), star_charm=5)]},

    {"title": "8. The Gems Were Locks", "hush": 50, "pages": [
        ("aurorix", "\"Oh, little trainer,\" says Aurorix. \"Those gems were not prizes. They were LOCKS. The guardians "
                    "were not keeping treasure. They were keeping something asleep.\""),
        ("hushmaw", "The ground opens without a sound. Something huge and dark climbs out, looks at you for a long "
                    "time, and walks away. Its name is Hushmaw. Every critter on the island grows wild and strong."),
        ("aurorix", "\"You could not know,\" says Aurorix. \"So let us fix it together. It has taken the guardians' "
                    "voices. Win them back, one by one. The forest first.\"")],
     "quests": [
        quest("Own 42 different critters", ("caught", "any", 42), star_charm=2),
        quest("Finish 56 jobs in total", ("did", "job", 56), evo_crystal=1),
        quest("Raise a critter to level 50", ("level", "any", 50), big_potion=4),
        quest("Free the hollow guardian of the forest", ("gem", "echo forest", 1), star_charm=2,
              after=[('briarbeast', 'The forest sings its first song in a hundred days. It is a song about you, but you are too busy crying to notice.')])]},

    {"title": "9. Voices in the Dark", "hush": 58, "pages": [
        ("briarbeast", "The forest guardian blinks, and rumbles, and SINGS. All over Whisper Forest the leaves begin to "
                       "whisper again."),
        ("inklet", "In a dungeon you find a drawing scratched on the wall. A small dark critter, all alone. Under it "
                   "is one word: LISTEN.")],
     "quests": [
        quest("Clear 7 dungeons in total", ("cleared", "any", 7), evo_crystal=2,
              after=[('smudgeist', 'The wall in this dungeon is warm. You put your hand on it. On the other side, very gently, something puts its hand on yours.')]),
        quest("Own 52 different critters", ("caught", "any", 52), star_charm=2),
        quest("Finish 72 jobs in total", ("did", "job", 72), treat=8),
        quest("Raise a critter to level 57", ("level", "any", 57), big_potion=4),
        quest("Free the hollow guardian of the desert", ("gem", "echo desert", 1), star_charm=2,
              after=[('cinderok', '"I was sixteen," says Elder Juniper, in the evening by the fire. "I had a flute and a star dragon. Everybody was afraid of the quiet. So I built a lock out of music. They called me a hero."')])]},

    {"title": "10. What the Mountain Knew", "hush": 65, "pages": [
        ("titanox", "The Elder opens a very old book. \"I should have read this page to you on the first day,\" they "
                    "say. \"Before there were songs, there was only quiet. And the quiet was somebody.\""),
        ("hushmaw", "\"It lived here first. Then we came, with drums and bells and laughing. Nobody ever asked it "
                    "to join in. So one day it took the noise away.\"")],
     "quests": [
        quest("Win 20 matches in the Battle Arena", ("beat", "arena", 20), coin=500,
              after=[('amplion', 'The whole Arena cheers. But you see one shadow in the very last row. It is clapping without any sound.')]),
        quest("Own 62 different critters", ("caught", "any", 62), star_charm=2),
        quest("Finish 90 jobs in total", ("did", "job", 90), evo_crystal=2),
        quest("Raise a critter to level 64", ("level", "any", 64), big_potion=4),
        quest("Free the hollow guardian of the mountains", ("gem", "echo mountain", 1), star_charm=2,
              after=[('titanox', '"I never asked its name," says Juniper. "I called it Hushmaw because it sounded scary. That was easier than asking."')])]},

    {"title": "11. Snow and Embers", "hush": 72, "pages": [
        ("glaciorn", "Three guardians are singing now. But in the snow there are new letters, smaller this time: "
                     "IT HURTS WHEN YOU ALL SING WITHOUT ME."),
        ("aurorix", "\"We locked it up for being sad,\" says Aurorix quietly. \"I helped. I was wrong. Free the last "
                    "two. Then we need a better plan than a lock.\"")],
     "quests": [
        quest("Clear 11 dungeons in total", ("cleared", "any", 11), evo_crystal=2),
        quest("Own 74 different critters", ("caught", "any", 74), star_charm=3),
        quest("Finish 110 jobs in total", ("did", "job", 110), treat=8),
        quest("Raise a critter to level 72", ("level", "any", 72), big_potion=5),
        quest("Free the hollow guardian of the snow", ("gem", "echo snow", 1), star_charm=2,
              after=[('glaciorn', "The snow falls in time with the guardian's song. Far away, Hushmaw stops walking and listens until the very last note.")]),
        quest("Free the hollow guardian of the volcano", ("gem", "echo volcano", 1), star_charm=2,
              after=[('infernox', 'All five voices are free. "Last time I brought a lock," says Juniper. They press the little bone flute into your hand. "You bring this."')])]},

    {"title": "12. The Silent Song", "hush": 80, "pages": [
        ("aurorix", "Five guardians, five voices, one song. It can open the Star Gate one last time. Hushmaw is "
                    "waiting on the other side."),
        ("hushmaw", "\"It will fight,\" says the Elder. \"It only knows how to take. You must be strong enough to stand "
                    "in front of it... and kind enough not to stop there.\"")],
     "quests": [
        quest("Evolve critters 30 times", ("evolved", "any", 30), evo_crystal=3,
              after=[('aurorix', '"Look how they all grew," says Aurorix. "Not because you won. Because you came back every day."')]),
        quest("Own 85 different critters", ("caught", "any", 85), star_charm=3),
        quest("Finish 130 jobs in total", ("did", "job", 130), treat=10),
        quest("Raise a critter to level 80", ("level", "any", 80), big_potion=6,
              after=[('hushmaw', 'That night it is very quiet outside your door. Not a scary quiet. In the morning there is one flower on the step.')]),
        quest("Face Hushmaw at the Star Gate", ("won", "any", 1), star_charm=9)]},

    {"title": "After the End", "hush": 80, "pages": [
        (None, "The story is over, but the island is yours. Build a town. Fill the Critter Book. Invent a new critter "
               "in families.py and go and find it!")],
     "quests": [
        quest("Fill the whole Critter Book!", ("caught", "any", len(CRITTERS)), star_lamp=10)]},
]

QUESTS = [q for chapter in CHAPTERS for q in chapter["quests"]]
FIRST_QUEST = [sum(len(c["quests"]) for c in CHAPTERS[:i]) for i in range(len(CHAPTERS))]


def chapter_number(quest_number):
    """Which chapter is this quest in? (0 is the first)"""
    return sum(quest_number >= first for first in FIRST_QUEST) - 1


# ---------------------------------------------------------------
# Act two: the guardians again, hollow and much stronger.
# ---------------------------------------------------------------
ECHOES = {
    "forest": {"species": "briarbeast", "level": 51, "friends": ["florempress", "gloamcat"]},
    "desert": {"species": "cinderok", "level": 58, "friends": ["claylossus", "skellop"]},
    "mountain": {"species": "titanox", "level": 65, "friends": ["prismadon", "spinshade"]},
    "snow": {"species": "glaciorn", "level": 71, "friends": ["auroravix", "owlumbra"]},
    "volcano": {"species": "infernox", "level": 74, "friends": ["pyrilla", "eclipsion"]},
}
LAST_BOSS = {"species": "hushmaw", "level": 80, "friends": ["phantasmear", "midnightowl"]}

# ---------------------------------------------------------------
# The ending. You choose what to teach Hushmaw.
# ---------------------------------------------------------------
ENDING = [
    ("hushmaw", "Hushmaw sits down. It is tired. It opens its great dark mouth, and every stolen sound flies out: birds, "
                "rain, bells, and a hundred days of laughing."),
    ("hushmaw", "Then it is quiet again. A sad kind of quiet. Hushmaw looks at you. It has given everything back, and "
                "now it has nothing. It never had a song of its own."),
    ("aurorix", "\"We have no lock any more,\" says Aurorix. \"What do we do?\"  Everybody looks at you. You sit down "
                "next to Hushmaw, and take out the little bone flute."),
]
SONGS = {
    "A brave song": "You drum on the ground: boom, boom, boom. Hushmaw's heart has always known this one. It drums back, "
                    "and the mountains answer.",
    "A funny song": "You sing about a Bumbun who lost its trousers. Hushmaw makes a strange noise. Everybody jumps. "
                    "It is laughing! It has never done that before.",
    "A gentle song": "You hum the song for falling asleep. Hushmaw hums too, so low that the flowers shake. All over "
                     "the island, critters yawn and smile.",
}
LAST_PAGES = [
    ("bumbun", "The Elder cries a little, and says it is only the wind. That night the whole village sings, and there is "
               "a new voice in the choir. It is very deep, and a bit out of tune, and nobody minds."),
    ("bumbun", "Juniper walks up to Hushmaw, very slowly, in an old hat with a hole in it. \"I said I would come back,\" they "
               "say. \"I am a hundred years late.\"  Hushmaw thinks about it. Then it moves over, to make room."),
    ("hushmaw", "Every song needs quiet places, or it is only noise. Now the island has both. Hushmaw is your friend. "
                "It will come with you, if you like."),
]

# ---------------------------------------------------------------
# TALES: a new one after every 5 jobs. Together they tell a secret...
# (Read them again any time: ESC, then Story Book.)
# ---------------------------------------------------------------
JOBS_PER_TALE = 5
TALES = [
    ("The Shopkeeper's Bell", "nutkin", "The shop has a bell on the door. It stopped ringing a hundred days ago. The shopkeeper still says \"ding!\" every time you come in, so that nobody feels sad."),
    ("The Farmer's Notebook", "quackling", "The farmer writes down every hurt paw. On the last page it says: \"Something big came at night. It had a thorn in its foot. It was very polite. It never made a sound.\""),
    ("The Frog Choir", "frogbert", "The pond choir still meets every evening. They open their mouths together and nothing comes out. Then they bow, and go home, and try again the next day."),
    ("Why Bumbuns Hop", "bumbun", "Once, all critters walked. Then somebody played a drum, and one Bumbun could not keep its feet still. It has not stopped since."),
    ("The Lighthouse", "lanternip", "Lanternips stand on the beach and shine. Old sailors say there used to be a song that came with the light. Two parts: a flute, and something very, very low."),
    ("The Five Friends", "sproutle", "The guardians were not always guardians. They were five ordinary critters who said: \"We will stay and watch, so that everybody else can sleep.\" That was a hundred years ago."),
    ("The Star Dragon's Egg", "twinklet", "Aurorix came down as a falling star. A child found the egg on the beach and carried it home in a hat. The child played the flute. The egg wiggled."),
    ("The Night Without Crickets", "glowfly", "The first sound to go was the crickets. People were glad! They slept so well. Nobody asked where the crickets' song had gone."),
    ("The Digger's Lunch", "dustmole", "A miner left a sandwich deep in the Echo Mines. The next day it was gone, and there was a pretty stone in its place. So the miner brought two sandwiches."),
    ("The Painter", "inklet", "All the drawings in the dungeons are by the same hand. The first ones show many people dancing. The painter always draws itself outside the circle."),
    ("The Snow Letters", "flakefox", "Flakefoxes know who writes the giant letters in the snow. They walk behind the writer and never step on a word."),
    ("The Arena's First Match", "monklet", "The Arena was built for dancing. When the music stopped, people did not know what to do with such a big round floor."),
    ("Two Letters", "ravelin", "A Ravelin once stole a flute with two letters on it. It could not make it sing. It brought the flute back and hid it in the temple, and felt bad about it for years."),
    ("The Promise", "seapup", "\"I will come back and let you out when they are not afraid any more,\" said the child with the flute, to the lock. Then the child grew up, and grew old. It is easy to put off a hard thing."),
    ("What Quiet Is For", "koalull", "Quiet is where you hear your own heart. Quiet is the bit before the surprise. Quiet is the snow. The island had forgotten that quiet was ever nice."),
    ("The Lonely Game", "murkit", "Somebody plays hide and seek in the forest at night. It hides very well. Nobody has ever come to seek. It keeps hiding, just in case."),
    ("The Baker's Mistake", "mousekin", "The baker made a cake and asked who wanted some. It was so quiet that the baker thought nobody did. In the morning the plate was clean, and washed."),
    ("Aurorix Is Sorry", "aurorix", "\"I was the lock's door,\" says Aurorix. \"I held it shut with my own light. Every night I heard it ask why. I told myself it was only the wind.\""),
    ("The Hat", "wishlet", "Elder Juniper keeps an old hat with a burnt hole in it. The hole is just the size of a star dragon's egg."),
    ("The Song in Two Parts", "jellybop", "You find old music paper. The top part says FLUTE. The bottom part has no name, only a small drawing of a dark shape with a smile."),
    ("They Were Friends", "smudgeist", "So that is the secret. Long ago, a child with a flute and a big quiet shape played together on the beach, every evening. Then people came and were afraid of the shape."),
    ("The Day of the Lock", "claykit", "\"Hide in here,\" said the child. \"Only until they calm down.\"  The big shape went in, because it trusted the child. The lock went click."),
    ("One Hundred Years", "snailet", "Down there it counted its own heartbeats. When it lost count it started again from one. It was never angry until it forgot what the flute sounded like."),
    ("Why It Took the Songs", "hushmaw", "It was looking for one song. It took them all to look through them, one by one, like looking for a key in a drawer. It could not find the right one."),
    ("Juniper Can't Sleep", "duskling", "\"I am too old to go through the Gate,\" says Juniper. \"And too ashamed. Will you tell it... no. Just play it the flute part. It will know.\""),
    ("The Missing Note", "orbit", "You practise all night on the little bone flute. One note is always missing. It is a very low one. You smile, because you know who has it."),
]
