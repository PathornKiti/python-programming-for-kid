"""
families.py -- a critter FACTORY!  80 families, 3 critters in each.
====================================================================

🧒 KID ZONE: this is the best file to change. Invent your OWN critters!

Every line of FAMILIES makes a whole family: a baby, a teenager and a
grown-up. The computer builds their pictures out of parts:

    names    baby, teenager, grown-up
    type     leaf, fire, water, rock, spark, ice, shadow, wild or star
    style    "tough", "strong", "quick" or "even"
    lands    where the baby lives         when   "day", "night" or "any"
    body     round, tall, wide, drop, square or ghost
    tops     what's on its head, for each age. "+" puts on two things!
             cat bunny bear horns antler leaf flame fin crown antenna
             shroom tuft star crystal horn feather bow halo
             curl none
    side     wings, bat, fins, arms, leaves, spikes, legs or none
    mark     belly, stripes, spots, mask, plates or none
    colours  (red, green, blue) for the body, then for the special bits

Your turn: copy a line, change everything, and go find your new critter!
"""

FAMILIES = [
    # names                                  type     style     lands                     when     body      tops                              side      mark       colours
    # ---- leaf
    (("Mossling", "Mossprowl", "Mossarch"), "leaf", "quick", ["forest"], "any", "round", ("cat", "cat", "cat+leaf"), "none", "stripes", (110, 150, 84), (190, 210, 100), "Purrs like wind in the grass."),
    (("Acornib", "Oakroot", "Elderoak"), "leaf", "tough", ["forest", "meadow"], "day", "drop", ("tuft", "leaf", "antler+leaf"), "none", "plates", (176, 122, 72), (100, 160, 70), "Plants one tree every single day."),
    (("Petalyn", "Bloomara", "Florempress"), "leaf", "even", ["meadow"], "day", "round", ("leaf", "shroom", "shroom+crown"), "leaves", "belly", (156, 208, 116), (244, 130, 180), "Smells like the first day of spring."),
    (("Fernip", "Fernoth", "Fernadon"), "leaf", "strong", ["forest"], "any", "tall", ("tuft", "fin", "fin+horns"), "leaves", "stripes", (84, 164, 108), (212, 230, 110), "Its family is older than the mountains."),
    (("Bambub", "Bamboxer", "Bambruin"), "leaf", "strong", ["forest", "mountain"], "day", "round", ("bear", "bear", "bear+leaf"), "arms", "mask", (236, 236, 224), (70, 90, 66), "Practises karate on trees. Trees win."),
    (("Capling", "Sporrel", "Fungarden"), "leaf", "tough", ["forest"], "night", "square", ("shroom", "shroom", "shroom+crystal"), "none", "belly", (240, 224, 196), (214, 82, 76), "Glows softly so nobody gets lost."),
    (("Cabbun", "Cabbagehog", "Brusselbeast"), "leaf", "tough", ["meadow"], "day", "wide", ("bunny", "bunny+leaf", "horns+leaf"), "leaves", "plates", (150, 204, 120), (92, 158, 84), "Hides in vegetable gardens. Very well."),
    # ---- fire
    (("Matchick", "Flarebeak", "Sunroc"), "fire", "quick", ["desert", "volcano"], "day", "round", ("tuft", "flame", "flame+crown"), "wings", "belly", (244, 152, 66), (255, 214, 80), "Wakes the sun up every morning."),
    (("Toastoad", "Grillfrog", "Magmoad"), "fire", "tough", ["volcano", "desert"], "any", "wide", ("none", "horns", "flame+horns"), "legs", "spots", (204, 98, 62), (255, 186, 70), "Marshmallows follow it around."),
    (("Wixling", "Candelux", "Chandragon"), "fire", "even", ["volcano"], "night", "tall", ("flame", "flame", "flame+horns"), "none", "belly", (244, 232, 204), (255, 160, 60), "Never, ever blow on it."),
    (("Sizzlamb", "Scorchram", "Infernorn"), "fire", "strong", ["volcano", "desert"], "any", "round", ("horns", "horns", "horns+flame"), "none", "mask", (250, 206, 166), (208, 74, 46), "Its wool is warm toast."),
    (("Kindlemur", "Blazelem", "Pyrilla"), "fire", "strong", ["volcano"], "any", "tall", ("bear", "bear+tuft", "bear+flame"), "arms", "belly", (176, 82, 62), (255, 176, 84), "Swings from volcano to volcano."),
    (("Emberfly", "Cinderwing", "Phoenova"), "fire", "quick", ["volcano", "desert"], "any", "drop", ("antenna", "tuft", "flame+crown"), "wings", "stripes", (232, 86, 70), (255, 200, 90), "Every spark it drops becomes a wish."),
    # ---- water
    (("Puddlit", "Rippleton", "Lakelord"), "water", "tough", ["beach", "meadow"], "any", "wide", ("none", "fin", "fin+crown"), "none", "belly", (100, 170, 226), (180, 230, 250), "Jump in it! It likes that."),
    (("Clamby", "Shellguard", "Fortressea"), "water", "tough", ["beach"], "any", "wide", ("none", "shroom", "shroom+horns"), "spikes", "plates", (242, 184, 178), (120, 140, 210), "Keeps a pearl, a secret and a sandwich inside."),
    (("Squidget", "Inkraken", "Krakenaut"), "water", "strong", ["beach"], "any", "tall", ("fin", "fin", "fin+crown"), "legs", "spots", (190, 120, 210), (250, 190, 220), "Has ten arms and is still always late."),
    (("Otterby", "Riverotter", "Otteroar"), "water", "quick", ["beach", "forest"], "day", "tall", ("bear", "bear", "bear+fin"), "arms", "belly", (150, 108, 80), (90, 170, 220), "Holds hands when it sleeps."),
    (("Seapup", "Harborseal", "Sealord"), "water", "even", ["beach", "snow"], "any", "drop", ("none", "tuft", "crown"), "fins", "spots", (156, 176, 198), (70, 100, 150), "Claps for everybody, even in fights."),
    (("Frogbert", "Croakus", "Toadmiral"), "water", "quick", ["beach", "meadow"], "any", "wide", ("bear", "bear", "bear+crown"), "legs", "belly", (112, 190, 110), (240, 210, 90), "Sings bass in the pond choir."),
    (("Jellybop", "Medusway", "Jellossus"), "water", "even", ["beach"], "night", "ghost", ("none", "star", "star+crown"), "none", "spots", (170, 200, 250), (250, 160, 210), "Wobbles when it laughs."),
    # ---- rock
    (("Cobbit", "Cobblem", "Monolitho"), "rock", "tough", ["mountain", "desert"], "any", "square", ("none", "horns", "crystal+horns"), "arms", "plates", (150, 144, 140), (230, 180, 90), "Has been thinking for a hundred years."),
    (("Crystub", "Geodon", "Prismadon"), "rock", "even", ["mountain"], "any", "round", ("crystal", "crystal", "crystal+crown"), "spikes", "none", (130, 116, 150), (120, 230, 230), "Plain outside, rainbow inside."),
    (("Dustmole", "Digadier", "Excavore"), "rock", "strong", ["mountain", "desert"], "any", "drop", ("none", "tuft", "horn"), "arms", "belly", (132, 98, 78), (240, 170, 150), "Knows every tunnel, forgets every birthday."),
    (("Claykit", "Terracot", "Claylossus"), "rock", "tough", ["desert"], "any", "square", ("cat", "cat", "cat+crown"), "arms", "stripes", (212, 132, 92), (110, 190, 180), "Somebody made it a long time ago, with love."),
    (("Armadilly", "Boulderoll", "Armageddillo"), "rock", "tough", ["desert"], "day", "wide", ("bunny", "bunny", "bunny+horns"), "spikes", "plates", (196, 164, 122), (140, 98, 72), "Rolls downhill. Walks back up. Again!"),
    (("Fossilet", "Relicore", "Ancestaur"), "rock", "strong", ["desert", "mountain"], "any", "tall", ("horns", "horns", "horns+fin"), "arms", "mask", (232, 220, 190), (150, 110, 80), "Remembers when the sea was here."),
    # ---- spark
    (("Fizzbug", "Buzzbolt", "Voltitan"), "spark", "quick", ["meadow", "desert"], "day", "round", ("antenna", "antenna", "antenna+horns"), "wings", "stripes", (250, 210, 70), (70, 64, 84), "Hums the island's favourite song."),
    (("Staticat", "Amplion", "Thunderpaw"), "spark", "strong", ["desert", "mountain"], "any", "round", ("cat", "cat+tuft", "cat+flame"), "none", "stripes", (110, 120, 170), (255, 230, 90), "Do not pet it on a dry day."),
    (("Plugsy", "Socketeer", "Generatron"), "spark", "tough", ["mountain"], "any", "square", ("antenna", "antenna", "antenna+crown"), "arms", "plates", (206, 210, 220), (250, 190, 60), "Charges up by hugging."),
    (("Zaplet", "Zapphire", "Tempestor"), "spark", "even", ["mountain", "snow"], "any", "drop", ("tuft", "crystal", "crystal+horns"), "fins", "belly", (90, 130, 230), (250, 236, 120), "Was born inside a thundercloud."),
    (("Glowfly", "Lumenwing", "Auroramoth"), "spark", "quick", ["meadow", "forest"], "night", "drop", ("antenna", "antenna", "antenna+star"), "wings", "belly", (90, 110, 96), (236, 255, 130), "Writes its name in light."),
    (("Wattle", "Kilowatt", "Megawattle"), "spark", "tough", ["desert"], "any", "wide", ("fin", "fin", "fin+crown"), "legs", "spots", (240, 180, 80), (90, 200, 220), "Waddles. Crackles. Waddles."),
    # ---- ice
    (("Chillpip", "Penguard", "Glacierking"), "ice", "tough", ["snow"], "any", "tall", ("none", "tuft", "crown"), "fins", "belly", (72, 92, 130), (250, 190, 80), "Slides everywhere. Stops nowhere."),
    (("Slushlet", "Snowmound", "Avalanchor"), "ice", "tough", ["snow"], "any", "wide", ("none", "crystal", "crystal+horns"), "arms", "belly", (226, 240, 250), (120, 190, 236), "Gets bigger when it rolls."),
    (("Icicub", "Polarbrute", "Blizzbear"), "ice", "strong", ["snow", "mountain"], "any", "round", ("bear", "bear", "bear+crystal"), "arms", "mask", (238, 244, 250), (120, 160, 210), "Gives cold hugs. Cold but good."),
    (("Frostfin", "Narwhisk", "Narwhaltz"), "ice", "even", ["snow", "beach"], "any", "drop", ("horn", "horn", "horn+fin"), "fins", "belly", (130, 180, 220), (240, 246, 255), "Dances under the frozen lake."),
    (("Hailhog", "Sleetboar", "Tuskberg"), "ice", "strong", ["snow"], "any", "wide", ("tuft", "horns", "horns+crystal"), "legs", "stripes", (170, 190, 214), (110, 130, 170), "Sneezes snowballs."),
    (("Flakefox", "Crystalvix", "Auroravix"), "ice", "quick", ["snow"], "night", "round", ("cat", "cat", "cat+star"), "none", "mask", (206, 226, 246), (150, 130, 230), "Follow its tracks to find the northern lights."),
    # ---- shadow
    (("Flapling", "Nightflap", "Vampyrion"), "shadow", "quick", ["forest", "mountain"], "night", "round", ("cat", "cat", "cat+horns"), "bat", "belly", (104, 84, 134), (226, 90, 120), "Only drinks tomato juice."),
    (("Inklet", "Smudgeist", "Phantasmear"), "shadow", "even", ["beach", "snow"], "night", "ghost", ("none", "tuft", "horns"), "none", "none", (66, 60, 92), (180, 240, 230), "It fell out of somebody's drawing."),
    (("Murkit", "Gloamcat", "Eclipsion"), "shadow", "strong", ["forest", "volcano"], "night", "round", ("cat", "cat", "cat+crown"), "none", "spots", (78, 66, 104), (250, 200, 90), "Has nine lives and nine naps a day."),
    (("Boneling", "Skellop", "Rattlord"), "shadow", "strong", ["desert", "volcano"], "night", "square", ("none", "horns", "horns+crown"), "arms", "plates", (236, 230, 214), (120, 90, 150), "Always looking for its left foot."),
    (("Duskling", "Owlumbra", "Midnightowl"), "shadow", "even", ["forest", "snow"], "night", "tall", ("cat", "cat", "horns+star"), "wings", "mask", (116, 98, 120), (244, 206, 110), "Asks 'who?' but already knows."),
    (("Webby", "Spinshade", "Arachnyx"), "shadow", "quick", ["mountain", "desert"], "night", "round", ("none", "antenna", "crown"), "legs", "spots", (92, 70, 110), (240, 110, 150), "Knits tiny sweaters for flies."),
    # ---- wild
    (("Nutkin", "Squirrely", "Squirrelord"), "wild", "quick", ["meadow", "forest"], "day", "round", ("cat", "cat+tuft", "cat+crown"), "none", "belly", (202, 122, 74), (250, 220, 170), "Hid 1000 nuts. Found 3."),
    (("Pipsparrow", "Skylarker", "Windwarden"), "wild", "quick", ["meadow", "beach"], "day", "round", ("tuft", "tuft", "fin+tuft"), "wings", "belly", (156, 130, 110), (120, 170, 220), "Tells the clouds where to go."),
    (("Snufflet", "Truffalo", "Boarbarian"), "wild", "strong", ["forest", "meadow"], "any", "wide", ("bear", "horns", "horns+tuft"), "legs", "mask", (180, 130, 110), (110, 76, 66), "Can smell a berry from two lands away."),
    (("Mousekin", "Ratscal", "Rodentleman"), "wild", "even", ["meadow", "desert"], "any", "drop", ("bear", "bear", "bear+crown"), "arms", "belly", (178, 172, 180), (244, 170, 180), "Always says please. Still takes the cheese."),
    (("Cluckle", "Roostar", "Cockatyrant"), "wild", "strong", ["meadow"], "day", "round", ("tuft", "fin", "fin+crown"), "wings", "none", (246, 240, 226), (224, 74, 66), "Crows at sunrise, lunch and bedtime."),
    # ---- star
    (("Twinklet", "Cometail", "Galaxion"), "star", "even", ["mountain", "snow", "volcano"], "night", "drop", ("star", "star+horn", "star+crown"), "wings", "spots", (96, 92, 180), (255, 236, 140), "Fell from the sky and decided to stay."),
    # ---- more leaf, fire and water
    (("Thistlet", "Bristlebur", "Thornarch"), "leaf", "strong", ["meadow", "desert"], "any", "round", ("tuft", "tuft+leaf", "crown+leaf"), "spikes", "spots", (120, 160, 100), (200, 110, 200), "Hugs are its favourite thing. Ouch."),
    (("Pumpkid", "Gourdling", "Jackolord"), "leaf", "tough", ["forest"], "night", "wide", ("leaf", "leaf", "leaf+crown"), "none", "stripes", (238, 140, 54), (110, 160, 70), "Glows from the inside when it is proud."),
    (("Clovie", "Cloverhoof", "Fortunicorn"), "leaf", "quick", ["meadow"], "day", "tall", ("leaf", "horn", "horn+leaf"), "none", "belly", (140, 214, 140), (250, 240, 170), "Bring one along and you will find lost socks."),
    (("Lilypip", "Lotusea", "Pondessa"), "leaf", "even", ["beach", "meadow"], "day", "drop", ("bow", "shroom", "shroom+crown"), "leaves", "belly", (110, 190, 170), (250, 170, 200), "Floats on ponds and gives rides to frogs."),
    (("Smokit", "Smoulder", "Smogarth"), "fire", "even", ["volcano"], "any", "ghost", ("curl", "curl", "curl+horns"), "none", "spots", (134, 124, 134), (255, 130, 60), "Is late for everything. Smoke takes its time."),
    (("Peppip", "Chilliam", "Habanerox"), "fire", "quick", ["desert"], "day", "tall", ("leaf", "leaf", "leaf+horns"), "none", "none", (226, 62, 52), (110, 180, 80), "Hot-headed, but says sorry."),
    (("Lanternip", "Beaconet", "Pharosaur"), "fire", "tough", ["beach", "volcano"], "night", "square", ("flame", "flame", "flame+crown"), "none", "plates", (180, 90, 80), (255, 222, 120), "Shows little boats the way home."),
    (("Coralette", "Reefling", "Atollant"), "water", "tough", ["beach"], "day", "wide", ("antler", "antler", "antler+crown"), "none", "spots", (250, 140, 130), (255, 214, 190), "Small fish rent rooms on its head."),
    (("Raindrip", "Drizzard", "Monsoonix"), "water", "strong", ["forest", "beach"], "any", "drop", ("curl", "fin", "fin+horns"), "fins", "stripes", (84, 122, 200), (160, 220, 250), "When it is happy, take an umbrella."),
    (("Crabbit", "Clawdia", "Crustagon"), "water", "strong", ["beach"], "any", "wide", ("antenna", "antenna", "horns+crown"), "arms", "plates", (230, 96, 76), (255, 200, 160), "Walks sideways, thinks straight."),
    # ---- more rock, spark and ice
    (("Dominip", "Megalid", "Stonehinge"), "rock", "tough", ["mountain", "meadow"], "any", "square", ("none", "crown", "crown+tuft"), "none", "spots", (166, 170, 160), (110, 170, 110), "Nobody knows who put it there. It won't tell."),
    (("Magnip", "Polarock", "Lodestorm"), "rock", "even", ["mountain"], "any", "round", ("horns", "horns", "horns+star"), "arms", "plates", (190, 70, 80), (220, 224, 236), "Forks and spoons love it."),
    (("Snailet", "Spiralith", "Helixgon"), "rock", "tough", ["forest", "beach"], "any", "wide", ("antenna", "antenna+curl", "antenna+crystal"), "none", "belly", (190, 160, 130), (150, 110, 190), "Arrives tomorrow. Always tomorrow."),
    (("Neonewt", "Glimmander", "Laserdrake"), "spark", "quick", ["mountain", "desert"], "night", "tall", ("fin", "fin", "fin+horns"), "legs", "stripes", (60, 70, 110), (90, 250, 200), "Draws glowing pictures with its tail."),
    (("Beepsy", "Robolt", "Automax"), "spark", "even", ["mountain"], "any", "square", ("antenna", "antenna", "antenna+star"), "arms", "belly", (150, 180, 200), (250, 110, 90), "Speaks in beeps. Beep means yes. Beep means no."),
    (("Pompuff", "Staticlump", "Cumulord"), "spark", "tough", ["snow", "meadow"], "any", "ghost", ("none", "curl", "curl+crown"), "none", "belly", (236, 236, 246), (250, 220, 90), "A cloud that got tired of flying."),
    (("Snoozel", "Hibernox", "Winterdoze"), "ice", "tough", ["snow"], "night", "round", ("bear", "bear", "bear+halo"), "none", "belly", (150, 170, 200), (250, 250, 255), "Fights with its eyes closed. Wins anyway."),
    (("Popsip", "Sorbette", "Gelatitan"), "ice", "even", ["snow", "beach"], "day", "tall", ("none", "bow", "bow+crown"), "none", "stripes", (250, 170, 190), (160, 230, 220), "Tastes like strawberry. Don't check."),
    (("Skatelet", "Pirouice", "Balletross"), "ice", "quick", ["snow"], "any", "drop", ("feather", "feather", "feather+crown"), "wings", "belly", (190, 210, 240), (250, 190, 90), "Practises one jump a thousand times."),
    # ---- more shadow, wild and star
    (("Moondrop", "Crescat", "Lunarch"), "shadow", "even", ["snow", "mountain"], "night", "round", ("cat", "cat+halo", "cat+star"), "none", "mask", (70, 80, 130), (240, 236, 190), "Keeps the moon company."),
    (("Shiverling", "Shuddern", "Wraithorn"), "shadow", "strong", ["forest", "volcano"], "night", "ghost", ("tuft", "horns", "horns+flame"), "none", "mask", (100, 120, 130), (170, 250, 170), "Is scared of you, too."),
    (("Ravelin", "Corvane", "Nevermourn"), "shadow", "quick", ["forest", "desert"], "any", "round", ("feather", "feather", "feather+crown"), "wings", "none", (56, 54, 76), (130, 120, 210), "Collects shiny things and good jokes."),
    (("Hedgeroll", "Quillow", "Porcupeer"), "wild", "tough", ["forest", "meadow"], "night", "wide", ("tuft", "tuft", "tuft+horns"), "spikes", "mask", (150, 116, 92), (232, 206, 170), "Rolls into a ball when somebody sings to it."),
    (("Giddyup", "Gallopede", "Stallionheart"), "wild", "quick", ["meadow", "desert"], "day", "tall", ("cat+tuft", "cat+tuft", "cat+feather"), "legs", "none", (170, 110, 74), (70, 50, 50), "Races the wind. The wind cheats."),
    (("Quackling", "Ducktor", "Swandlord"), "wild", "even", ["beach", "meadow"], "day", "drop", ("none", "feather", "feather+halo"), "wings", "belly", (250, 224, 110), (244, 150, 60), "Knows first aid. Prescribes ponds."),
    (("Koalull", "Slumbear", "Dreamoth"), "wild", "tough", ["forest"], "any", "round", ("bear", "bear", "bear+antenna"), "arms", "belly", (160, 166, 180), (240, 190, 200), "Sleeps twenty hours, then takes a nap."),
    (("Monklet", "Chimpunch", "Orangutank"), "wild", "strong", ["forest", "volcano"], "day", "tall", ("bear", "bear+tuft", "bear+crown"), "arms", "mask", (200, 110, 64), (244, 200, 160), "Peels its bananas from the wrong end."),
    (("Wishlet", "Stargazelle", "Constellord"), "star", "quick", ["snow", "desert"], "night", "tall", ("star", "horns+star", "antler+star"), "none", "spots", (130, 110, 200), (250, 240, 190), "Every spot on its back is a real star."),
    (("Orbit", "Satellite", "Planetar"), "star", "tough", ["mountain", "volcano"], "any", "round", ("halo", "halo", "halo+star"), "none", "stripes", (220, 150, 110), (150, 200, 250), "Goes round and round and is never dizzy."),
    (("Aurabbit", "Halohare", "Celestibun"), "star", "even", ["meadow", "forest"], "night", "round", ("bunny", "bunny", "bunny+star"), "none", "belly", (240, 220, 250), (250, 200, 120), "If you see one, somebody is thinking of you."),
]

STYLES = {      # (hp, attack, defense, speed) of a baby
    "tough":  (34, 27, 36, 20),
    "strong": (30, 35, 28, 27),
    "quick":  (27, 31, 25, 39),
    "even":   (31, 31, 30, 30),
}
AGE_POWER = [1.0, 1.28, 1.62]           # teenagers and grown-ups are stronger
AGE_CATCH = [0.75, 0.4, 0.15]           # ...and harder to catch
TYPE_MOVES = {
    "leaf": ("leaf_slap", "vine_whirl", "forest_fury"), "fire": ("ember_puff", "flame_dash", "volcano_roar"),
    "water": ("bubble_pop", "wave_crash", "tidal_smash"), "rock": ("pebble_toss", "rock_roll", "mountain_slam"),
    "spark": ("static_zap", "thunder_dash", "lightning_storm"), "ice": ("snowball", "frost_bite", "blizzard_spin"),
    "shadow": ("spook", "shadow_claw", "nightmare"), "star": ("star_beam", "thunder_dash", "nightmare"),
    "wild": ("static_zap", "headbutt", "mountain_slam"),
}
STYLE_MOVE = {"tough": "harden", "strong": "roar", "quick": "nap", "even": "nap"}


def key(name):
    return name.lower().replace(" ", "_")


def build_family(row):
    """Turn one line of FAMILIES into three critter dictionaries."""
    names, kind, style, lands, when, _, _, _, _, _, _, about = row
    shoot, touch, burst = TYPE_MOVES[kind]
    moves = {1: "tackle", 4: shoot, 10: STYLE_MOVE[style], 16: touch, 32: burst}
    grow_at = (18, 36) if style in ("tough", "strong") else (16, 34)
    family = {}
    for age, name in enumerate(names):
        hp, attack, defense, speed = (int(n * AGE_POWER[age]) for n in STYLES[style])
        family[key(name)] = {
            "name": name, "type": kind, "hp": hp, "attack": attack, "defense": defense, "speed": speed,
            "catch": AGE_CATCH[age], "lands": lands if age == 0 else [], "when": when, "moves": moves, "about": about}
        if age < 2:
            family[key(name)]["evolves"] = {"into": key(names[age + 1]), "level": grow_at[age]}
    family[key(names[1])]["evolves"]["needs"] = "evo_crystal"
    return family


# ================================================================ drawing them from parts
# Each part is the LEFT HALF of a picture (the right edge is the middle).
# You don't need outlines: the computer adds them.
BODIES = {      # how wide the body is, from top to bottom
    "round":  [3, 5, 6, 6, 6, 6, 6, 6, 5, 4],
    "tall":   [3, 4, 5, 5, 4, 5, 5, 5, 5, 4],
    "wide":   [3, 5, 6, 7, 7, 7, 7, 7, 7, 6],
    "drop":   [2, 3, 4, 5, 6, 6, 7, 7, 6, 5],
    "square": [5, 6, 6, 6, 6, 6, 6, 6, 6, 6],
    "ghost":  [3, 5, 6, 6, 6, 6, 6, 6, 6, 6],
}
TOPS = {
    "none":    [],
    "cat":     ["..1.....", "..11....", "..141..."],
    "bunny":   ["..11....", "..14....", "..14....", "..14....", "..11...."],
    "bear":    [".11.....", ".141....", "..11...."],
    "horns":   [".4......", ".44.....", "..44....", "...4...."],
    "antler":  ["4..4....", "4.44....", ".44.....", "..44...."],
    "leaf":    ["...44...", "..4444.4", "....4444", ".......4"],
    "flame":   [".......5", ".....4.5", "....4455", "...44555", "...44445"],
    "fin":     [".......4", "......44", ".....444", ".....444"],
    "crown":   ["...5...5", "...55.55", "...55555"],
    "antenna": ["...5....", "...44...", ".....4..", ".....4.."],
    "shroom":  [".....444", "...44544", "..444444", ".4544454", ".4444444"],
    "tuft":    [".....4.4", "....4444", ".....444"],
    "star":    [".......5", ".....555", "......55", ".....5.."],
    "crystal": ["...4....", "..44..45", "..454.45", "...44445"],
    "feather": ["......4.", ".....45.", "....445.", ".....44."],
    "bow":     ["..44....", ".4544..5", ".45444.5", "..44...."],
    "halo":    ["....5555", "...5....", "....5555", "........"],
    "curl":    ["....44..", "...4..4.", "......4.", ".....44."],
    "horn":    [".......5", ".......5", "......55", "......55"],
}
SIDES = {
    "none":   [],
    "wings":  ["4.......", "44......", "444.....", "4544....", "44544...", ".4444...", "..444..."],
    "bat":    ["4.......", "44.4....", "44444...", "44444...", "4.44....", "...4...."],
    "fins":   ["44......", "444.....", ".444....", "..44...."],
    "arms":   ["11......", "111.....", "121.....", "111.....", "555....."],
    "leaves": [".44.....", "4444....", ".4444...", "...44..."],
    "spikes": ["5.......", ".4......", "........", "5.......", ".4......"],
    "legs":   ["1.......", "11......", ".2......", "1.......", "11......", ".2......"],
}


def build_picture(row, age):
    """Stack the parts on a 16 x 8 grid, then draw an outline around them."""
    _, _, _, _, _, body, tops, side, mark, _, _, _ = row
    height = [8, 10, 11][age]
    widest = [5, 6, 7][age] - (1 if side in ("wings", "bat", "leaves", "arms", "legs", "fins") else 0)
    shape = BODIES[body]
    widths = [max(1, round(shape[int(y * len(shape) / height)] * widest / max(shape))) for y in range(height)]
    first = 15 - height                                 # the row where the head starts
    grid = [["."] * 8 for _ in range(16)]

    def paint(part, top):
        for y, line in enumerate(part):
            for x, letter in enumerate(line):
                if letter != "." and 0 <= top + y < 16:
                    grid[top + y][x] = letter

    paint(SIDES[side], first + height // 2 - 2)
    for y, w in enumerate(widths):
        for x in range(8 - w, 8):
            part = y / height
            letter = "1"
            if part > 0.86 or x == 8 - w and part > 0.4:
                letter = "2"                                          # shadow
            elif mark == "belly" and part > 0.55 and x >= 8 - w + 2:
                letter = "3"
            elif mark == "mask" and 0.25 < part < 0.62 and x >= 8 - w + 1:
                letter = "3"
            elif mark == "stripes" and y % 3 == 1 and x < 8 - w + 3 and part > 0.1:
                letter = "4"
            elif mark == "spots" and (x * 3 + y * 5) % 11 == 0:
                letter = "4"
            elif mark == "plates" and y % 3 == 2 and part > 0.5:
                letter = "2"
            grid[first + y][x] = letter
    if body == "ghost":                                               # a wavy bottom
        for x in (1, 2, 5, 6):
            grid[first + height - 1][x] = "."
    for name in tops[age].split("+"):
        paint(TOPS[name], first + 1 - len(TOPS[name]))

    # The face: big cute eyes for babies, serious eyes for grown-ups.
    eye = first + max(2, int(height * 0.36))
    left = 8 - min(widths[eye - first], 6) + 1
    left = min(left, 4)
    if age == 0:
        grid[eye][left], grid[eye][left + 1] = "k", "w"
        grid[eye + 1][left], grid[eye + 1][left + 1] = "k", "k"
        grid[eye + 2][left] = "5"
    elif age == 1:
        grid[eye][left], grid[eye][left + 1] = "w", "k"
        grid[eye + 1][left], grid[eye + 1][left + 1] = "k", "k"
    else:
        grid[eye - 1][left], grid[eye - 1][left + 1] = "k", "k"
        grid[eye][left], grid[eye][left + 1], grid[eye][left + 2] = "w", "k", "k"
    mouth = eye + (2 if age == 0 else 3)
    if side == "wings" and mark in ("belly", "none"):                 # birds get a beak
        grid[mouth - 1][7], grid[mouth][7] = "5", "5"
        grid[mouth - 1][6] = "5"
    elif age == 2:
        grid[mouth][5], grid[mouth][6], grid[mouth][7] = "w", "k", "k"
    else:
        grid[mouth][7] = "k"

    # Outline: every empty pixel that touches the critter turns dark.
    def filled(x, y):
        x = 15 - x if x > 7 else x
        return 0 <= x < 8 and 0 <= y < 16 and grid[y][x] != "."
    edge = [(x, y) for y in range(16) for x in range(8) if not filled(x, y)
            and any(filled(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
    for x, y in edge:
        grid[y][x] = "k"
    return ["".join(line) for line in grid]


def build_colours(main, special, age):
    """Five colours out of two: older critters are a little darker."""
    def mix(a, b, part):
        return tuple(int(p + (q - p) * part) for p, q in zip(a, b))
    main = mix(main, (30, 24, 50), 0.10 * age)
    return [main, mix(main, (40, 30, 60), 0.32), mix(main, (255, 252, 240), 0.62),
            mix(special, (30, 24, 50), 0.06 * age), mix(special, (255, 250, 200), 0.45)]


# Final forms for the families in critters.py that only had two critters.
EXTRA = [
    ("hoppalop", (("a", "b", "Moonhopper"), "wild", "quick", [], "day", "round", ("bunny", "bunny", "bunny+crown"), "arms", "belly", (180, 134, 110), (130, 180, 240), "Jumped over the moon. Twice.")),
    ("voltlynx", (("a", "b", "Thundrix"), "spark", "quick", [], "any", "round", ("cat", "cat", "cat+crystal"), "spikes", "stripes", (246, 184, 50), (90, 210, 255), "The storm follows where it leads.")),
    ("frostag", (("a", "b", "Glaciorn"), "ice", "even", [], "any", "tall", ("antler", "antler", "antler+crown"), "none", "mask", (150, 196, 230), (110, 230, 246), "Winter bows when it walks by.")),
    ("duskwing", (("a", "b", "Nocturnyx"), "shadow", "quick", [], "night", "drop", ("antenna", "antenna", "antenna+star"), "bat", "belly", (96, 66, 150), (240, 120, 190), "Holds up the night sky with its wings.")),
    ("scorchclaw", (("a", "b", "Cinderok"), "fire", "strong", [], "any", "wide", ("horns", "horns", "flame+horns"), "arms", "plates", (150, 56, 52), (255, 140, 50), "The volcano asks IT for permission.")),
]
# The one at the end of the story...
HUSHMAW = (("a", "b", "Hushmaw"), "shadow", "strong", [], "any", "ghost", ("none", "none", "horns+star"), "bat", "spots",
           (44, 38, 66), (150, 170, 230), "It took every sound, because it had no song of its own.")


def add_families(critters):
    """Put every family into the CRITTERS dictionary."""
    for row in FAMILIES:
        critters.update(build_family(row))
    for before, row in EXTRA:
        name = key(row[0][2])
        critters[name] = build_family(row)[name]
        critters[name]["moves"] = critters[before]["moves"]
        critters[before]["evolves"] = {"into": name, "level": 38, "needs": "evo_crystal"}
    critters["hushmaw"] = build_family(HUSHMAW)["hushmaw"]
    critters["hushmaw"].update(hp=85, attack=42, defense=54, speed=46, catch=0.0)


def add_pictures(art, colours):
    """Put every family's picture into CRITTER_ART (unless you drew your own there)."""
    rows = [(row, age, key(row[0][age])) for row in FAMILIES for age in range(3)]
    rows += [(row, 2, key(row[0][2])) for _, row in EXTRA] + [(HUSHMAW, 2, "hushmaw")]
    for row, age, name in rows:
        if name not in art:
            art[name] = build_picture(row, age)
            colours[name] = build_colours(row[9], row[10], age)
