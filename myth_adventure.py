#!/usr/bin/env python3
"""Another Fine Refund - a MythAdventures-inspired text adventure.

A fan game set in the world of Robert Asprin's MythAdventures.
You are Skeeve, apprentice magician. Your mentor Aahz, a Pervect with no
powers and plenty of opinions, has been swindled by a Deveel. Chase the
crook across five dimensions (Klah, Deva, Trollia, Perv and Limbo) and get
the money back, with help from Tananda and Chumley (and a visit from Markie).

Standard library only. Run:  python myth_adventure.py
"""

import json
import os
import random
import textwrap

SAVE_FILE = "myth_save.json"
MAX_SCORE = 170

DIMENSIONS = {  # name -> arrival room
    "klah": "yard",
    "deva": "plaza",
    "trollia": "glen",
    "perv": "perv_street",
    "limbo": "limbo_square",
}

# --------------------------------------------------------------------------
# Game state
# --------------------------------------------------------------------------

def new_state():
    return {
        "room": "cottage",
        "inv": [],
        "flags": [],
        "known": ["klah", "deva"],
        "disguise": None,
        "party": [],
        "score": 0,
        "turns": 0,
        "items": {},
    }


S = new_state()


def flag(name):
    return name in S["flags"]


def set_flag(name, points=0):
    if name not in S["flags"]:
        S["flags"].append(name)
        S["score"] += points
        if points:
            say(f"[+{points} points]")


def say(text):
    for para in text.split("\n"):
        print(textwrap.fill(para, 78) if para else "")


def aahz(line):
    say(f'Aahz: "{line}"')


def here():
    return S["items"].setdefault(S["room"], [])


def has(item):
    return item in S["inv"]


def give_item(item):
    if item not in S["inv"]:
        S["inv"].append(item)


def in_party(name):
    return name in S["party"]


def join(name, points=5):
    if name not in S["party"]:
        S["party"].append(name)
        set_flag(f"joined_{name}", points)


# --------------------------------------------------------------------------
# Rooms
# --------------------------------------------------------------------------

def desc_cottage():
    t = ("GARKIN'S COTTAGE (Klah)\nThe late magician Garkin's cottage still smells of candle "
         "wax and burnt eyebrows. Dusty books sag on a HIGH SHELF above the fireplace. A "
         "battered DESK stands by the window, and an iron-bound CHEST squats in the corner.")
    if not flag("key_down"):
        t += " Something brass glints at the very top of the shelf, well out of reach."
    t += (" MARKIE, the small girl who came to live with you after a certain card game, is "
          "sitting cross-legged on the hearth, making the candle flames dance in little circles.")
    return t + "\nExits: out."


def desc_yard():
    return ("THE YARD (Klah)\nWeeds, a dry WELL, and a sky that looks far too ordinary for a "
            "dimension with a demon in it. A STABLE stands to the east. A path leads south to "
            "the village.\nExits: in, east, south.")


def desc_stable():
    t = "THE STABLE (Klah)\nStraw, a broken harness, and a chewed-up nest of blankets."
    if flag("crystal_free"):
        t += " GLEEP, your small and very affectionate dragon, is licking his chops in the corner."
    else:
        t += (" GLEEP, your small and very affectionate dragon, is curled on the nest. "
              "Something sparkles blue under his tail.")
    return t + "\nExits: west."


def desc_village():
    return ("THE VILLAGE SQUARE (Klah)\nA muddy square where Klahds argue about turnips. A "
            "SAUSAGE VENDOR works a smoky grill and watches you as if you might turn him into "
            "a frog.\nExits: north.")


def desc_plaza():
    t = ("THE BAZAAR AT DEVA\nThe greatest marketplace in all the dimensions. Stalls stretch "
         "to the horizon, selling everything from cursed teacups to slightly used "
         "thunderstorms. DEVEELS in fine clothes haggle in every direction.")
    if S["disguise"] != "deveel":
        t += " Several of them glance at you, recognise a Klahd, and lose interest at once."
    if not in_party("tananda"):
        t += (" At a nearby weapons stall, a green-haired woman with a wicked grin is testing "
              "the balance of a dagger. It's TANANDA!")
    return t + "\nExits: north (stalls), east (alley)."


def desc_stall():
    if flag("vexx_fled"):
        return ("VEXX'S DIMENSIONAL DEVICES (Deva)\nThe stall is empty. The banners flap over "
                "an abandoned display case. A few Deveels are already arguing over who gets "
                "the spot.\nExits: south.")
    return ("VEXX'S DIMENSIONAL DEVICES (Deva)\nA gaudy stall hung with banners: 'QUALITY "
            "D-HOPPERS! NO REFUNDS! (THEY NEVER BREAK!)'. VEXX, a red-skinned Deveel with an oily "
            "smile and very well-kept horns, polishes a display case.\nExits: south.")


def desc_alley():
    t = "BEHIND THE STALLS (Deva)\nA narrow alley stacked with crates. A flap leads into a storage TENT."
    if flag("imp_gone"):
        t += " The entrance is unguarded now."
    else:
        t += (" An IMP GUARD leans on a spear in front of the flap, munching from a SACK of "
              "sugared beetles.")
    return t + "\nExits: west, in."


def desc_tent():
    if not flag("tent_lit"):
        return "INSIDE THE TENT (Deva)\nIt's pitch black. Something drips.\nExits: out."
    t = ("INSIDE THE TENT (Deva)\nYour magic flame lights up a storeroom with a CRATE marked "
         "'GENUINE POWER CRYSTALS'. The word 'GENUINE' is spelled three different ways.")
    if not flag("strongbox_open"):
        t += " An iron STRONGBOX is bolted to the floor, with a very complicated lock."
    elif not has("ledger"):
        t += " The STRONGBOX stands open, and a thick LEDGER sits inside."
    return t + "\nExits: out."


def desc_glen():
    desc = ("THE MISTY GLEN (Trollia)\nGrey-green hills roll off into the fog. Several of the "
            "boulders look suspiciously like sleeping trolls, and one of them is snoring. A "
            "smoke-stained hut stands to the north with a sign: GRUNK'S GLASSWORKS.")
    t = desc
    if not in_party("chumley"):
        t += (" One boulder sits up, yawns, and turns out to be CHUMLEY, Tananda's enormous "
              "shaggy brother, reading a slim volume of poetry.")
    return t + "\nExits: north."


def desc_glassworks():
    t = ("GRUNK'S GLASSWORKS (Trollia)\nShelves of bottles, beads and lumpy blue baubles. "
         "GRUNK, a huge shaggy troll in a scorched leather apron, sits beside a great stone KILN.")
    if flag("kiln_lit"):
        t += " The kiln roars happily, and Grunk is humming."
    else:
        t += " The kiln is stone cold, and Grunk is sulking."
    return t + "\nExits: south."


def desc_perv_street():
    t = ("THE STREETS OF PERV\nLoud, crowded and smelling like a swamp cooking itself. "
         "PERVECTS shoulder past: green, scaly, toothy and in a hurry. A grimy door on the "
         "right is painted: GRIZZ & SONS - DEBT COLLECTION. WE ALWAYS COLLECT.")
    if S["disguise"] != "pervect":
        t += (" Several of the locals are looking at you the way you look at a sausage.")
    return t + "\nExits: in."


def desc_office():
    return ("GRIZZ & SONS (Perv)\nA cramped office full of ledgers, broken chairs and a stuffed "
            "something on the wall. GRIZZ, an enormous old Pervect with a monocle, glares at "
            "you over a mountain of paperwork.\nExits: out.")


def desc_limbo_square():
    t = ("LIMBO\nA grey square under a sky that can't decide whether it's dusk or midnight. "
         "Thin fog curls around your ankles. Across the way, an inn called THE LAST DROP has "
         "candles in every window.")
    if flag("door_open"):
        t += " The DOORMAN holds the door open for you with a stiff bow."
    else:
        t += (" A very pale DOORMAN in an immaculate cape blocks the entrance and looks at your "
              "neck with professional interest.")
    return t + "\nExits: in."


def desc_inn():
    return ("THE LAST DROP (Limbo)\nA candlelit taproom of dusty velvet and quiet vampires "
            "drinking something red from crystal goblets. In the corner booth, behind a very "
            "large menu, VEXX is trying not to be seen.\nExits: out.")


ROOMS = {
    "cottage": (desc_cottage, {"out": "yard"}),
    "yard": (desc_yard, {"in": "cottage", "east": "stable", "south": "village"}),
    "stable": (desc_stable, {"west": "yard"}),
    "village": (desc_village, {"north": "yard"}),
    "plaza": (desc_plaza, {"north": "stall", "east": "alley"}),
    "stall": (desc_stall, {"south": "plaza"}),
    "alley": (desc_alley, {"west": "plaza", "in": "tent"}),
    "tent": (desc_tent, {"out": "alley"}),
    "glen": (desc_glen, {"north": "glassworks"}),
    "glassworks": (desc_glassworks, {"south": "glen"}),
    "perv_street": (desc_perv_street, {"in": "office"}),
    "office": (desc_office, {"out": "perv_street"}),
    "limbo_square": (desc_limbo_square, {"in": "inn"}),
    "inn": (desc_inn, {"out": "limbo_square"}),
}

ITEM_DESC = {
    "key": "A small brass key with a ward shaped like a sneering face. Garkin's sense of humour.",
    "coin": "A single copper coin. On Klah, that counts as savings.",
    "hopper": "A D-hopper: a rod that carries you between dimensions.",
    "sausage": "A greasy sausage on a stick. Gleep would trade his own tail for it.",
    "crystal": "A blue power crystal, slightly damp with dragon drool.",
    "fake crystal": "Blue-painted glass. The paint comes off on your thumb. This is evidence.",
    "ledger": ("Vexx's private ledger. Three entries are underlined: 'Glass - Grunk's Glassworks, "
               "TROLLIA (pay in buttons)','Owed - Grizz & Sons, PERV (do NOT pay)', and "
               "'Emergency hideout - The Last Drop, LIMBO'. Dimensional coordinates are "
               "scribbled beside each."),
    "statement": ("A statement in big blocky troll letters: 'GRUNK MAKE BLUE GLASS FOR VEXX. "
                  "VEXX SAY IT FOR DECORATION. VEXX LIE. - GRUNK (his mark)'. There's a "
                  "thumbprint the size of a dinner plate."),
    "notice": ("An official Pervish COLLECTION NOTICE with a wax seal: 'The bearer acts for "
               "Grizz & Sons in the matter of one Vexx, Deveel. Obstruct at your peril.'"),
}

SCENERY = {
    "shelf": "Books on beginner levitation, intermediate levitation, and advanced 'oops'.",
    "desk": "A scarred wooden desk with one DRAWER.",
    "drawer": "A small drawer in the desk.",
    "chest": "An iron-bound chest with a brass lock.",
    "well": "Dry. A frog looks up at you with an expression of tired betrayal.",
    "gleep": "Gleep! He thumps his tail when he sees you, and his breath could strip paint.",
    "vendor": "A Klahd with a grill, a cleaver, and a strong dislike of magicians.",
    "vexx": "Vexx counts coins as if they might get away. His smile has too many teeth.",
    "imp": "A stout imp guarding the tent and his snacks, mostly the snacks.",
    "guard": "A stout imp guarding the tent and his snacks, mostly the snacks.",
    "sack": "A sack of sugared beetles. Crunchy, sticky and apparently delicious.",
    "crate": "A crate full of 'power crystals' that look a lot like painted glass.",
    "deveels": "Merchants with horns, sharp clothes and even sharper prices.",
    "grunk": "A troll the size of a haystack, with gentle eyes and singed eyebrows.",
    "kiln": "A great stone kiln. Troll glass needs serious heat.",
    "trolls": "Probably boulders. Probably.",
    "pervects": "Aahz's people. Imagine a hundred Aahzes, all in a hurry. Now stop imagining it.",
    "grizz": "Old, huge and green, with a monocle and the expression of someone owed money.",
    "doorman": "A vampire in a perfect cape. He looks at your neck the way a wine critic looks at a bottle.",
    "vampires": "Very polite, very pale, and very interested in your circulation.",
    "strongbox": "An iron strongbox, bolted down, with a lock that looks like it bites.",
    "markie": ("Markie looks about six years old, with pigtails and a gap-toothed smile. She "
               "is also one of the most powerful magicians you have ever met. Both things are "
               "true, and you've stopped arguing with either of them."),
    "tananda": ("Tananda: green hair, a wicked grin, and more knives than you can count. She's "
                "a Trollop from Trollia, and she's very good at getting into places she "
                "shouldn't be."),
    "chumley": ("Chumley: eight feet of shaggy troll with a gentle, intelligent face. On a job "
                "he's 'Big Crunch' and talks in grunts. In private he quotes poetry."),
    "aahz": ("Aahz: green, scaly, about as tall as you but much wider, with a mouthful of teeth "
             "he likes to show off. Losing his powers has not improved his mood."),
}

# --------------------------------------------------------------------------
# Actions
# --------------------------------------------------------------------------

def look():
    say(ROOMS[S["room"]][0]())
    visible = [i for i in here()]
    if visible:
        say("You see: " + ", ".join(visible) + ".")
    if S["disguise"]:
        say(f"(You are disguised as a {S['disguise'].capitalize()}.)")
    say("(With you: " + ", ".join(["Aahz"] + [n.capitalize() for n in S["party"]]) + ".)")


def go(direction):
    dest = ROOMS[S["room"]][1].get(direction)
    if not dest:
        return say("You can't go that way.")
    room = S["room"]
    if room == "alley" and dest == "tent" and not flag("imp_gone"):
        return say("The imp guard lowers his spear without even stopping chewing. 'Nope.'")
    if room == "perv_street" and dest == "office" and S["disguise"] != "pervect":
        say("Three Pervects step into your path, sniffing. One of them asks whether you come "
            "with sauce. You back away quickly.")
        return aahz("They eat outsiders here, kid. Disguise yourself as a Pervect. You've had "
                    "plenty of time to study the model.")
    if room == "limbo_square" and dest == "inn" and not flag("door_open"):
        return say("The doorman raises one elegant hand. 'Members and guests only. You are "
                   "neither. You are, however, a snack.'")
    S["room"] = dest
    print()
    look()
    if dest == "tent" and not flag("tent_lit"):
        aahz("Don't just stand there in the dark, kid. You're a magician. Make some fire.")


def take(obj):
    if obj == "fake crystals":
        obj = "fake crystal"
    room = S["room"]
    if room == "cottage" and obj == "key" and not flag("key_down"):
        say("You stretch on tiptoe. You jump. A book falls on your head. The key stays where it is.")
        return aahz("You've got magic, kid. LEVITATE. The thing we practised for three weeks?")
    if room == "stable" and obj == "crystal" and not flag("crystal_free"):
        return say("You reach under Gleep. He gives a delighted 'GLEEP!', licks you from chin to "
                   "hairline and settles even more firmly on his prize.")
    if room == "tent" and obj in ("fake crystal", "crystal", "ledger"):
        if not flag("tent_lit"):
            return say("You fumble in the dark and find a tent pole. Nice pole. Not helpful.")
        if obj == "ledger":
            if has("ledger"):
                return say("You already have it.")
            if not flag("strongbox_open"):
                return say("The ledger must be in that strongbox, and the strongbox is locked.")
            give_item("ledger")
            say("You take Vexx's ledger. Three underlined entries have dimensional coordinates "
                "beside them: TROLLIA, PERV and LIMBO.")
            for d in ("trollia", "perv", "limbo"):
                if d not in S["known"]:
                    S["known"].append(d)
            set_flag("got_ledger", 5)
            return aahz("His supplier, his creditor and his hideout. Kid, this is better than gold.")
        if has("fake crystal"):
            return say("One piece of evidence is enough. Greed is for Deveels.")
        give_item("fake crystal")
        say("You pocket one of the 'power crystals'. Blue paint comes off on your fingers.")
        set_flag("evidence", 10)
        return aahz("Painted glass! That's the same junk he put in my hopper.")
    if room == "stall" and obj == "vexx":
        return say("You can't pocket a Deveel. Pity.")
    if obj in here():
        here().remove(obj)
        give_item(obj)
        say(f"Taken: {obj}.")
        if obj == "hopper":
            set_flag("got_hopper", 5)
            aahz("My D-hopper. Useless without a power crystal, and the one that came with it "
                 "was a dud. Where did that fleabag dragon of yours put the spare?")
        if obj == "crystal":
            set_flag("got_crystal", 5)
        return
    say("You already have it." if has(obj) else "You don't see that here.")


def drop(obj):
    if not has(obj):
        return say("You're not carrying that.")
    if obj == "hopper":
        return aahz("Drop the hopper and we're stuck here forever. Pick something else to litter with.")
    S["inv"].remove(obj)
    here().append(obj)
    say(f"Dropped: {obj}.")


def examine(obj):
    if obj in ("", "room", "around"):
        return look()
    if obj == "fake crystals":
        obj = "fake crystal"
    if has(obj) or obj in here():
        say(ITEM_DESC.get(obj, "Nothing special."))
        if obj == "hopper":
            say("Its crystal socket is " + ("glowing a healthy blue." if flag("hopper_fixed")
                                             else "empty."))
            say("Known dimensions: " + ", ".join(d.capitalize() for d in S["known"]) + ".")
        return
    if obj in SCENERY:
        say(SCENERY[obj])
        if obj == "shelf" and S["room"] == "cottage" and not flag("key_down"):
            say("A brass KEY sits on the top shelf, far too high to reach.")
        return
    say("You see nothing like that.")


def open_thing(obj):
    if S["room"] == "cottage" and obj in ("drawer", "desk"):
        if flag("drawer_open"):
            return say("It's already open.")
        set_flag("drawer_open")
        here().append("coin")
        return say("The drawer squeals open. Inside: a copper COIN, three dead moths and an IOU "
                   "from Garkin to 'whoever finds this'.")
    if S["room"] == "cottage" and obj == "chest":
        if flag("chest_open"):
            return say("It's already open.")
        if not has("key"):
            return say("It's locked.")
        set_flag("chest_open")
        here().append("hopper")
        return say("The brass key turns with a click. Inside, wrapped in a moth-eaten robe, "
                   "lies a D-HOPPER.")
    if obj == "crate" and S["room"] == "tent":
        return examine("crate")
    if obj in ("strongbox", "box") and S["room"] == "tent":
        if flag("strongbox_open"):
            return say("It's already open.")
        if in_party("tananda"):
            return talk("tananda", "strongbox")
        say("You rattle the lock. It's the kind with six tumblers, two traps and a rude word engraved on it.")
        return aahz("That's a professional lock. We need a professional. Tananda hangs around "
                    "the Bazaar a lot.")
    say("You can't open that.")


# --------------------------------------------------------------------------
# Magic
# --------------------------------------------------------------------------

DISGUISES = {
    "deveel": "red skin, neat horns, a pointed beard and a shifty smile. You feel an urge to haggle",
    "pervect": ("green scales, yellow eyes and far too many teeth. You suddenly want something "
                "disgusting for lunch"),
    "troll": "grey-green fur, tusks and about four hundred extra pounds of illusion",
}


def cast(arg):
    arg = arg.strip()
    if not arg:
        return say("Spells you know: LEVITATE (cast levitate on <thing>), "
                   "DISGUISE (cast disguise as <deveel/pervect/troll>), FIRE (cast fire [on <thing>]).")
    for sep in (" on ", " as "):
        if sep in arg:
            spell, target = arg.split(sep, 1)
            break
    else:
        spell, _, target = arg.partition(" ")
    spell, target = spell.strip(), target.strip()

    if spell in ("levitate", "levitation", "lift"):
        return levitate(target)
    if spell == "disguise":
        return disguise(target)
    if spell in ("fire", "light", "flame"):
        return fire(target)
    say("You don't know that spell. You know LEVITATE, DISGUISE and FIRE.")


def levitate(target):
    room = S["room"]
    if not target:
        return say("Levitate what? (cast levitate on <thing>)")
    if room == "cottage" and target == "key" and not flag("key_down"):
        say("You reach for the force lines, picture the key as light as a feather, and let it "
            "drift off the shelf into your hand. Only one book falls on you.")
        give_item("key")
        set_flag("key_down", 10)
        return aahz("Not bad, kid. Garkin would have been proud. Then he'd have charged you for the book.")
    if room == "alley" and target in ("sack", "beetles", "snacks") and not flag("imp_gone"):
        say("You lift the sack out of the imp's claws and float it off down the alley. The imp "
            "yells 'MY BEETLES!' and charges after it, spear and all.")
        set_flag("imp_gone", 10)
        return aahz("Ha! Hit 'em where they're hungry. You're learning.")
    if target == "aahz":
        say("You strain. Aahz doesn't budge.")
        return aahz("Pervects are dense, kid. Very dense. Don't take it personally.")
    if target == "markie" and room == "cottage":
        say("You lift Markie gently into the air. She giggles and lifts YOU three feet higher, "
            "then puts you both down.")
        return aahz("Don't start a magic duel with her, kid. You'll lose, and so will the house.")
    if target == "grunk" and room == "glassworks":
        return say("You strain until your ears pop. Grunk rises maybe a hair. He giggles. It tickles.")
    say(f"You float the {target} up a little and let it settle. Good practice, but nothing happens.")


def disguise(target):
    target = target.lower()
    if target in ("off", "none", "self", "skeeve", "klahd", "human"):
        if not S["disguise"]:
            return say("You're already plain old Skeeve.")
        S["disguise"] = None
        return say("You let the illusion go and are yourself again: skinny, Klahdish and slightly "
                   "underwhelming.")
    if target not in DISGUISES:
        return say("Disguise as what? You know these shapes well enough to fake: deveel, pervect, troll.")
    if S["disguise"] == target:
        return say(f"You're already disguised as a {target.capitalize()}.")
    S["disguise"] = target
    say(f"You build the image in your mind: {DISGUISES[target]}.")
    set_flag("disguised", 5)
    if target == "pervect":
        set_flag("disguised_pervect", 5)
        aahz("Hmph. The nose is wrong. Still, it'll fool anyone who isn't me.")
    elif target == "deveel" and S["room"] in ("plaza", "stall", "alley", "tent"):
        aahz("Now you look like a Deveel. Act like one: greedy, smug and slippery.")
    elif target == "troll":
        aahz("Lovely. If you sit on anybody, it's not my fault.")


def fire(target):
    room = S["room"]
    if room == "tent":
        if flag("tent_lit"):
            return say("It's already lit.")
        say("A ball of flickering magic flame blooms above your palm.")
        set_flag("tent_lit")
        return look()
    if room == "glassworks" and target in ("kiln", "") and not flag("kiln_lit"):
        say("You pour every scrap of power you can reach into the kiln. The damp fire-moss "
            "hisses, sputters, then WHOOMPS into a roaring blaze. Grunk claps his enormous hands, "
            "and the shelves rattle.")
        set_flag("kiln_lit", 5)
        say("'Little magician fix Grunk's kiln! Grunk owe you. What you want?'")
        return aahz("Ask him about Vexx, kid. Nicely. He's bigger than both of us put together.")
    if room == "alley" and not flag("imp_gone"):
        return say("You make a bright flash. The imp blinks, says 'neat', and keeps chewing.")
    if room == "limbo_square" and not flag("door_open"):
        return say("Your little flame gutters in the fog. The doorman winces at the light, but "
                   "doesn't budge.")
    say("A little flame dances on your fingertip. Pretty, but not useful here.")


# --------------------------------------------------------------------------
# People and things
# --------------------------------------------------------------------------

def give(obj, target):
    if not has(obj):
        return say("You don't have that.")
    room = S["room"]
    if target == "gleep" and room == "stable":
        if obj == "sausage":
            S["inv"].remove("sausage")
            here().append("crystal")
            say("Gleep's eyes go huge. He scrambles off the nest, gulps the sausage stick "
                "and all, and lets out a joyful, sulphurous belch. The blue CRYSTAL lies "
                "abandoned in the straw.")
            return set_flag("crystal_free", 5)
        return say("Gleep sniffs it, licks it and gives it back. Wetter.")
    if target == "aahz":
        if obj == "coin":
            return aahz("One copper? Kid, I'm insulted. Go buy something useful with it.")
        return aahz("Hang on to it. I'm management. I don't carry things.")
    show(obj, target)


def show(obj, target):
    if not has(obj):
        return say("You don't have that.")
    room = S["room"]
    if target == "vexx" and room == "stall" and not flag("vexx_fled"):
        if S["disguise"] != "deveel":
            return say("Vexx looks straight through you. Deveels don't do business with Klahds.")
        if obj == "fake crystal":
            say("You set the painted crystal on the counter and scrape it with a thumbnail. Blue "
                "paint flakes off. Vexx's smile freezes. Then, with a yelp, he snatches a hopper "
                "from under the counter, twists it and vanishes with a POP.")
            set_flag("vexx_fled", 5)
            if has("ledger"):
                return aahz("He ran! That ledger of his says where he hides: Limbo. But he'll "
                            "only laugh at painted glass. Get proof from his supplier, and a way "
                            "past whoever guards that hideout.")
            return aahz("He ran! A crook like that keeps records. Check that tent behind the stalls again.")
        return say("Vexx sniffs. 'Lovely. No refunds.'")
    if target == "grunk" and room == "glassworks":
        return talk("grunk")
    if target == "grizz" and room == "office":
        return talk("grizz")
    if target == "doorman" and room == "limbo_square":
        if obj == "notice":
            if flag("door_open"):
                return say("He's already holding the door.")
            say("The doorman reads the notice, and his pale face goes paler. 'Grizz and Sons... "
                "Of course, sir. Do come in. And please mention to Mr Grizz that my account is "
                "fully paid up.'")
            return set_flag("door_open", 10)
        return say("The doorman glances at it. 'Charming. Still no.'")
    if target == "vexx" and room == "inn":
        if obj in ("statement", "fake crystal"):
            if has("statement") and has("fake crystal"):
                if not in_party("chumley"):
                    say("Vexx glances at the statement, then at the back door, and bolts. He's "
                        "out into the fog before you can move. A minute later he slinks back to "
                        "his booth, smirking. He can keep that up all night.")
                    return aahz("We need somebody big blocking that back door. Somebody like Chumley.")
                return win()
            if obj == "fake crystal":
                return say("Vexx sneers from behind his menu. 'Painted glass? Anyone could paint "
                           "glass. Prove I sold it.'")
            return say("Vexx reads it and sweats a little, but rallies. 'A troll's word? Where's "
                       "the actual merchandise? Hmm?' You need the fake crystal too.")
        if obj == "notice":
            return say("Vexx goes grey at the sight of the Pervish seal, but he clings to his "
                       "menu. 'Debts are one thing. Fraud? You can't prove a thing.'")
        return say("Vexx shrugs. 'And?'")
    say("They don't seem interested.")


def buy(obj):
    if S["room"] != "village":
        return say("There's nothing for sale here, or nothing you can afford.")
    if obj not in ("sausage", ""):
        return say("The vendor only sells sausages. He's very clear about that.")
    if has("sausage"):
        return say("You've already got one. The vendor would like to keep it that way.")
    if not has("coin"):
        return say("'One copper,' grunts the vendor. 'And no magic tricks.' You don't have a copper.")
    S["inv"].remove("coin")
    give_item("sausage")
    say("You trade the coin for a sausage on a stick. The vendor counts his fingers afterwards.")
    set_flag("got_sausage", 5)


def fix_hopper():
    if flag("hopper_fixed"):
        return say("The hopper's already humming along nicely.")
    if not (has("hopper") and has("crystal")):
        return say("You need both the hopper and a crystal.")
    S["inv"].remove("crystal")
    say("You click the crystal into the socket. The D-hopper hums and glows a healthy blue.")
    set_flag("hopper_fixed", 10)
    aahz("Now we're in business. Set it for Deva, kid. I've got a Deveel to see about a refund.")


def hop(dest):
    if not has("hopper"):
        return say("You need a D-hopper to travel between dimensions.")
    if not flag("hopper_fixed"):
        return say("You twist the hopper. Nothing happens. Its crystal socket is empty.")
    known = ", ".join(d.capitalize() for d in S["known"])
    if not dest:
        return say(f"Hop where? Known dimensions: {known}. (hop <dimension>)")
    if dest not in DIMENSIONS:
        return say(f"You don't know the way there. Known dimensions: {known}.")
    if dest not in S["known"]:
        return aahz("You can't just hop at random, kid. Without coordinates you'd end up "
                    "somewhere with teeth. More teeth than me.")
    if DIMENSIONS[dest] == S["room"] or current_dimension() == dest:
        return say("You're already there.")
    say("Aahz grabs your shoulder. You twist the hopper, and the world folds up like a cheap "
        "tent, then unfolds somewhere else entirely.")
    S["room"] = DIMENSIONS[dest]
    if dest != "klah":
        set_flag(f"visited_{dest}", 5)
    print()
    look()
    arrival_comment(dest)


def current_dimension():
    return {
        "cottage": "klah", "yard": "klah", "stable": "klah", "village": "klah",
        "plaza": "deva", "stall": "deva", "alley": "deva", "tent": "deva",
        "glen": "trollia", "glassworks": "trollia",
        "perv_street": "perv", "office": "perv",
        "limbo_square": "limbo", "inn": "limbo",
    }[S["room"]]


def arrival_comment(dest):
    if dest == "perv" and S["disguise"] != "pervect":
        aahz("Home sweet home. Stay close, kid, and do something about looking so edible.")
    elif dest == "limbo":
        aahz("Limbo. Vampires. Keep your collar up and don't accept any drinks.")
    elif dest == "trollia":
        aahz("Trollia. Mind your step. Half these rocks are somebody's uncle.")


def talk(target, topic=""):
    room = S["room"]
    if target in ("aahz", ""):
        return hint()
    if target == "markie":
        if room == "cottage":
            say("'Can I come? Pleeeease?' Markie asks. 'I'll be good. I won't even knock down "
                "anything big.'")
            aahz("Absolutely not. Last time you helped, kid, a whole street needed rebuilding.")
            return say("Markie pouts, then brightens. 'Garkin's desk drawer has money in it. I "
                       "saw. You can buy something nice.' She goes back to juggling candle flames.")
        return say("Markie isn't here. Probably.")
    if target == "tananda":
        return talk_tananda(topic)
    if target in ("chumley", "crunch", "big"):
        return talk_chumley(topic)
    if target == "gleep" and room == "stable":
        return say("'Gleep!' says Gleep. That seems to cover everything.")
    if target == "vendor" and room == "village":
        return say("'Sausage. One copper. No spells,' says the vendor. That's all he has to say.")
    if target in ("imp", "guard") and room == "alley" and not flag("imp_gone"):
        return say("'Move along,' the imp says through a mouthful of beetle. 'Nobody gets in.'")
    if target == "vexx" and room == "stall" and not flag("vexx_fled"):
        if S["disguise"] != "deveel":
            say("Vexx looks straight through you. 'Klahds,' he mutters. 'They let anyone in these days.'")
            return aahz("He won't deal with a Klahd, kid. Look like somebody worth cheating.")
        say("'Ah, a fellow professional!' Vexx beams. 'Faulty hoppers? From me? Never. Prove "
            "it, and I'll eat my own horns.'")
        return aahz("You heard him. Go find proof.")
    if room == "plaza" and target in ("deveel", "deveels", "merchant", "merchants"):
        if S["disguise"] == "deveel":
            return say("A Deveel winks at you. 'Nice horns. Watch out for Vexx's hoppers, "
                       "friend. Word is he sells more glass than crystal.'")
        return say("The Deveels look past you as if you were furniture. Cheap furniture.")
    if target == "grunk" and room == "glassworks":
        if not flag("kiln_lit"):
            say("Grunk sniffs miserably. 'Kiln go out. Fire-moss wet. No fire, no glass, no "
                "money. Grunk sad.'")
            return aahz("Sounds like a job for a magician with a FIRE spell. Know any?")
        if has("statement"):
            return say("'Grunk already make mark. Grunk honest troll!' He goes back to his glass, humming.")
        say("You ask about Vexx. Grunk's face darkens like a thundercloud. 'Vexx buy blue glass. "
            "Say for decoration. Then Grunk hear he sell it as power crystal! Bad Deveel. Grunk "
            "write it down for you.' He scrawls a STATEMENT in enormous letters and stamps it "
            "with his thumb.")
        give_item("statement")
        set_flag("got_statement", 10)
        return aahz("Sworn testimony from his supplier. Vexx is going to hate this.")
    if target == "grizz" and room == "office":
        if has("notice"):
            return say("'You've got my notice. Go collect, and don't come back without my cut.'")
        if not (has("ledger") or flag("vexx_fled")):
            return say("'Who are you and why are you wasting my time?' Grizz grunts, and goes "
                       "back to his paperwork.")
        say("You mention Vexx. Grizz's monocle pops out. 'VEXX! That horned weasel owes me two "
            "thousand in gold! You're after him?' He stamps a sheet of paper so hard the desk "
            "cracks. 'Take this COLLECTION NOTICE. No vampire in Limbo will cross Grizz and "
            "Sons. Bring me ten percent and we're square.'")
        give_item("notice")
        set_flag("got_notice", 10)
        return aahz("Ten percent? Grizz always was a soft touch.")
    if target == "doorman" and room == "limbo_square":
        if flag("door_open"):
            return say("'Do go in, sir.' He bows.")
        return say("'The Last Drop is for members and guests,' the doorman says, smiling with "
                   "far too many fangs. 'Unless you have official business.'")
    if target == "vexx" and room == "inn":
        return say("Vexx peeks over the menu. 'You! How did you get in here? You can't prove "
                   "anything. Go away!' He clearly thinks you can't prove anything.")
    if target in ("vampire", "vampires") and room == "inn":
        return say("A vampire raises her goblet politely. 'We don't get many Klahds in here. "
                   "We don't get many Klahds out of here, either.'")
    say("Nobody here by that name wants to talk.")


def talk_tananda(topic):
    room = S["room"]
    if not in_party("tananda"):
        if room != "plaza":
            return say("Tananda isn't here.")
        say("'Skeeve! Aahz!' Tananda gives you a hug that leaves you slightly dizzy. 'What brings "
            "you two to Deva?' Aahz explains, at length and with feeling. Her eyes narrow. 'Vexx? "
            "He sold my cousin a cloak of invisibility that was just a very thin cloak. Count me in.'")
        join("tananda")
        return aahz("Good. If anybody needs a lock picked or a guard sweet-talked, she's our girl.")
    if room == "tent" and not flag("strongbox_open"):
        if not flag("tent_lit"):
            return say("'I can pick a lock in the dark, sweetie,' Tananda says, 'but I'd rather "
                       "not pick your pocket by mistake. Make a light.'")
        say("Tananda kneels by the strongbox, pulls two slim picks from her hair, and hums. Click. "
            "Click. A tiny needle springs out of the lock and she catches it between two fingers. "
            "'Amateur,' she sniffs, and the lid swings open. Inside is a thick LEDGER.")
        return set_flag("strongbox_open", 5)
    if room == "alley" and not flag("imp_gone"):
        say("Tananda saunters up to the imp. 'Is that a sack of sugared beetles? I know a stall "
            "that does them in honey...' Ten seconds later the imp is jogging off down the alley "
            "with directions, and Tananda is waving after him.")
        set_flag("imp_gone", 10)
        return aahz("Show-off. The kid could have done that with magic.")
    if room == "inn":
        return say("'Chumley's got the door,' Tananda murmurs, toying with a knife. 'Go ahead "
                   "and show Vexx what we've got.'")
    lines = [
        "'Need a lock opened, a guard distracted, or a Deveel reminded about manners? Just ask.'",
        "'Aahz is being very brave about this,' Tananda whispers. 'He's furious. It's adorable.'",
        "'Don't worry, sweetie. I've been thrown out of nicer places than this.'",
    ]
    say("Tananda: " + random.choice(lines))


def talk_chumley(topic):
    room = S["room"]
    if not in_party("chumley"):
        if room != "glen":
            return say("Chumley isn't here.")
        say("Chumley closes his book. 'Skeeve, old chap! And Aahz. Splendid. I was just "
            "contemplating a sonnet, but it was rather a dull one.' You explain about Vexx. "
            "'A swindler on the run? Oh, I say. Big Crunch hasn't had a proper outing in ages.'")
        if in_party("tananda"):
            say("Tananda grins. 'Hi, big brother.' 'Hello, little sister. Who are we "
                "intimidating today?'")
        join("chumley")
        return aahz("Good. Nobody runs off when there's eight feet of troll standing in the doorway.")
    if room == "inn":
        return say("Chumley has planted himself in front of the back door, arms folded. 'CRUNCH "
                   "WATCH DOOR,' he rumbles, then winks at you.")
    if room == "glassworks":
        return say("Chumley murmurs, 'Grunk's a decent sort. A bit literal. Be direct with him, "
                   "and do mind the kiln.'")
    lines = [
        "'Remember, in public I'm Big Crunch. CRUNCH SMASH, and so on. It's terribly good for business.'",
        "'Fascinating dimension, this. Dreadful catering, though.'",
        "'If anybody needs looming over, do let me know.'",
    ]
    say("Chumley: " + random.choice(lines))


def hint():
    if not flag("key_down"):
        return aahz("The chest key's on the top shelf. You can't reach it, but you don't need to. LEVITATE it.")
    if not flag("got_hopper"):
        return aahz("You've got the key. The chest isn't going to open itself, and neither am I.")
    if not flag("hopper_fixed"):
        if not flag("got_sausage"):
            return aahz("The spare crystal is under your overgrown lizard in the stable. He won't "
                        "move for less than a sausage, and sausages cost money. Check Garkin's desk.")
        if not flag("got_crystal"):
            return aahz("Go give that sausage to Gleep before I eat it myself.")
        return aahz("Put the crystal in the hopper. It's not complicated.")
    if not flag("visited_deva"):
        return aahz("Hop us to Deva. Now. Before Vexx spends my money.")
    if not in_party("tananda"):
        return aahz("Is that Tananda over at the weapons stall? Go TALK to her. We could use a "
                    "professional.")
    if not flag("evidence"):
        if S["disguise"] != "deveel":
            return aahz("Cast DISGUISE AS DEVEEL. Nobody here deals with Klahds.")
        if not flag("imp_gone"):
            return aahz("Vexx keeps his stock behind the stalls. That imp loves his beetles more "
                        "than his job. Make the snacks go somewhere else, or let Tananda sweet-talk him.")
        return aahz("The tent's open. Get in there, make some FIRE so you can see, and find proof.")
    if not flag("vexx_fled"):
        return aahz("You've got the fake crystal. Go SHOW it to Vexx, and look like a Deveel when you do.")
    if not flag("got_ledger"):
        if not flag("strongbox_open"):
            return aahz("His records will be in that strongbox in the tent. Ask Tananda to open it.")
        return aahz("Take the ledger, kid. That's the whole point.")
    if not in_party("chumley") and flag("visited_trollia"):
        return aahz("That boulder reading poetry is Chumley. TALK to him. We'll want some muscle "
                    "before this is over.")
    if not flag("got_statement"):
        return aahz("Hop to Trollia and find his glassblower. Bring a FIRE spell. Trolls "
                    "appreciate a good fire.")
    if not flag("got_notice"):
        return aahz("Vexx is holed up in Limbo, and vampires don't open doors for Klahds. But "
                    "he owes money on Perv, and nobody argues with a Pervish debt collector. "
                    "Disguise as a PERVECT before you go.")
    if not flag("door_open"):
        return aahz("Hop to Limbo and SHOW that notice to the doorman.")
    if not in_party("chumley"):
        return aahz("Vexx will bolt the second we corner him. We need someone big at the back "
                    "door. Chumley's on Trollia.")
    return aahz("Inside the inn. SHOW Vexx the statement. Make sure you still have the fake crystal.")


def win():
    say("\nYou slap Grunk's statement down on the table and set the painted crystal on top of it.")
    say("Vexx reads it. His eyes flick to the back door, where Big Crunch is standing with his "
        "arms folded. 'CRUNCH SAY SIT,' Chumley rumbles. Vexx sits. Tananda perches on the "
        "table beside him and starts cleaning her nails with a very sharp knife.")
    say("Then a small voice behind you says, 'Is this the bad man?'")
    say("Markie is standing in the doorway, holding a lollipop and looking very pleased with "
        "herself. She followed you here on her own, which shouldn't be possible.")
    aahz("Kid, how did you even...")
    say("'You left the hopper settings written down,' Markie says. She looks at Vexx, wiggles "
        "her fingers, and a tiny whirlwind lifts his menu, his hat and most of his dignity up "
        "into the rafters. Every candle in the room flares. Vexx goes white under his red.")
    say("'All right!' Vexx wails. 'Full refund! Plus damages! Plus whatever Grizz wants! Just take "
        "the statement away before a Merchants' Guild inspector sees it!'")
    say("A heavy purse of gold lands in Aahz's claws. He weighs it, counts out Grizz's ten "
        "percent with some pain, and grins with every one of his teeth.")
    say("On the way out, Markie takes your hand. 'I helped, didn't I?' You have to admit she did.")
    aahz("Five dimensions, one crook, and only one small whirlwind. Kid, I'm almost proud of you. "
         "Don't let it go to your head. Now, about your apprenticeship fees...")
    set_flag("won", 20)
    say(f"\n*** THE END ***\nFinal score: {S['score']}/{MAX_SCORE} in {S['turns']} turns.")


# --------------------------------------------------------------------------
# Parser
# --------------------------------------------------------------------------

DIRS = {"n": "north", "s": "south", "e": "east", "w": "west", "north": "north",
        "south": "south", "east": "east", "west": "west", "in": "in", "out": "out",
        "enter": "in", "exit": "out", "leave": "out", "inside": "in", "outside": "out"}
ARTICLES = {"the", "a", "an", "some", "my"}

HELP = """Commands:
  look (l), examine (x) <thing>, inventory (i)
  n/s/e/w/in/out (or go <direction>)
  take <thing>, drop <thing>, open <thing>, buy <thing>
  give <thing> to <someone>, show <thing> to <someone>
  put crystal in hopper
  cast levitate on <thing>
  cast disguise as <deveel/pervect/troll/off>
  cast fire [on <thing>]
  hop <dimension>   (travel with the D-hopper)
  talk to <someone>, ask <someone> to <do something>
  hint (ask Aahz)   helpers: Tananda (locks, guards), Chumley (muscle)
  score, save, load, quit"""


def clean(words):
    return " ".join(w for w in words.split() if w not in ARTICLES)


def save_game():
    with open(SAVE_FILE, "w") as f:
        json.dump(S, f)
    say("Game saved.")


def load_game():
    global S
    if not os.path.exists(SAVE_FILE):
        return say("No saved game found.")
    with open(SAVE_FILE) as f:
        S = json.load(f)
    say("Game loaded.\n")
    look()


def handle(line):
    line = clean(line.lower().strip())
    if not line:
        return True
    verb, _, rest = line.partition(" ")
    rest = rest.strip()

    if verb in DIRS and not rest:
        go(DIRS[verb])
    elif verb == "go":
        go(DIRS.get(rest, rest))
    elif verb in ("look", "l"):
        examine(rest.replace("at ", "", 1)) if rest else look()
    elif verb in ("examine", "x", "inspect", "read"):
        examine(rest)
    elif verb in ("take", "get", "grab", "pick"):
        take(rest.replace("up ", "", 1))
    elif verb == "drop":
        drop(rest)
    elif verb in ("inventory", "i", "inv"):
        say("You carry: " + (", ".join(S["inv"]) if S["inv"] else "nothing") + ".")
        if S["disguise"]:
            say(f"You are disguised as a {S['disguise'].capitalize()}.")
    elif verb in ("open", "unlock"):
        open_thing(rest.split(" with ")[0])
    elif verb == "cast":
        cast(rest)
    elif verb in ("levitate", "lift"):
        cast("levitate on " + rest)
    elif verb == "disguise":
        cast("disguise as " + rest.replace("as ", "", 1))
    elif verb in ("fire", "light", "burn"):
        cast("fire on " + rest if rest else "fire")
    elif verb in ("give", "feed"):
        if " to " in rest:
            obj, target = rest.split(" to ", 1)
        elif verb == "feed" and rest.startswith("gleep"):
            obj, target = "sausage", "gleep"
        else:
            say("Give what to whom? (give <thing> to <someone>)")
            return True
        give(obj.strip(), target.strip())
    elif verb == "show":
        if " to " not in rest:
            say("Show what to whom? (show <thing> to <someone>)")
            return True
        obj, target = rest.split(" to ", 1)
        show(obj.strip(), target.strip())
    elif verb == "buy":
        buy(rest)
    elif verb in ("hop", "teleport", "travel", "jump"):
        hop(rest.replace("to ", "", 1).strip())
    elif verb in ("use", "twist") and "hopper" in rest and "crystal" not in rest:
        parts = rest.split(" to ", 1)
        hop(parts[1].strip() if len(parts) > 1 else "")
    elif verb in ("put", "insert", "fix", "repair", "use"):
        if "crystal" in rest or verb in ("fix", "repair"):
            fix_hopper()
        else:
            say("That doesn't do anything useful.")
    elif verb in ("talk", "speak", "ask", "call"):
        words = rest.split()
        while words and words[0] in ("to", "with"):
            words = words[1:]
        if words and words[0] == "big" and len(words) > 1 and words[1] == "crunch":
            words = words[1:]
        target = words[0] if words else ""
        talk(target, " ".join(words[1:]))
    elif verb == "hint":
        hint()
    elif verb == "help":
        say(HELP)
    elif verb == "score":
        say(f"Score: {S['score']}/{MAX_SCORE}. Turns: {S['turns']}.")
    elif verb == "save":
        save_game()
    elif verb in ("load", "restore"):
        load_game()
    elif verb in ("quit", "q"):
        say(f"Aahz sighs. 'Quitters never get refunds, kid.' Final score: {S['score']}/{MAX_SCORE}.")
        return False
    elif verb in ("wait", "z"):
        say(random.choice(["Time passes.", "Aahz drums his claws impatiently."]))
    else:
        say(random.choice([
            "I don't understand that. Try 'help'.",
            "Aahz rolls his eyes. 'Try something that makes sense, kid.' (Type 'help'.)",
        ]))
    return True


def intro():
    say("=" * 60)
    say("ANOTHER FINE REFUND\nA MythAdventures fan game")
    say("=" * 60)
    say("\nYou are Skeeve, apprentice magician. Your mentor Aahz is a demon. Well, a "
        "Pervect, as he'll tell you, loudly. He has just found out that the D-hopper he "
        "bought at the Bazaar at Deva came with a fake power crystal.")
    aahz("Nobody swindles a Pervect, kid. We're going to Deva and getting my money back. "
         "First, find my hopper. It's in Garkin's chest somewhere.")
    say("(Type 'help' for commands, or 'hint' to ask Aahz.)\n")


def main():
    intro()
    look()
    while True:
        try:
            line = input("\n> ")
        except (EOFError, KeyboardInterrupt):
            print()
            break
        S["turns"] += 1
        if not handle(line) or flag("won"):
            break


if __name__ == "__main__":
    main()
