import random
import base64
import json
import zlib


def prRed(s): print("\033[91m {}\033[00m".format(s))
def prGreen(s): print("\033[92m {}\033[00m".format(s))
def prYellow(s): print("\033[93m {}\033[00m".format(s))
def prLightPurple(s): print("\033[94m {}\033[00m".format(s))
def prPurple(s): print("\033[95m {}\033[00m".format(s))
def prCyan(s): print("\033[96m {}\033[00m".format(s))
def prLightGray(s): print("\033[97m {}\033[00m".format(s))
def prBlack(s): print("\033[90m {}\033[00m".format(s))

PURPLE = "\033[95m"
END = "\033[0m"


def purple(text):
    return f"{PURPLE}{text}{END}"


# ============ CLASS COLORS ============

CLASS_COLORS = {
    "Mage": prCyan,
    "Warrior": prRed,
    "Rogue": prGreen,
    "Artificer": prYellow,
    "Alchemist": prLightGray,
    "Watcher Acolyte": prPurple,
}


def print_class_line(number, class_name):
    """Print a class menu option in that class's color."""
    color_func = CLASS_COLORS[class_name]
    if class_name == "Watcher Acolyte":
        # Matches the purple Watcher styling elsewhere in the game.
        print(purple(f"{number}. {class_name}"))
    else:
        color_func(f"{number}. {class_name}")


# ============ ACCOUNT SYSTEM ============

ACCOUNTS = {}          # username -> {"username", "password", "character"}
LOGGED_IN = None


def make_save_code(account):
    """Turn an account into a copy-paste code."""
    raw = json.dumps(
        account, separators=(",", ":"), ensure_ascii=False
    ).encode("utf-8")
    compressed = zlib.compress(raw, level=9)
    return base64.b85encode(compressed).decode("ascii")


def load_save_code(code):
    """Turn a save code back into an account. Returns None if invalid."""
    try:
        compressed = base64.b85decode(code.strip().encode("ascii"))
        raw = zlib.decompress(compressed)
        account = json.loads(raw.decode("utf-8"))
        if (
            isinstance(account, dict)
            and "username" in account
            and "password" in account
        ):
            return account
    except Exception:
        pass
    return None


def account_menu():
    """Runs at startup. Returns the username of the logged-in player."""
    while True:
        print("=== Account Menu ===")
        prGreen("1. Create account")
        prCyan("2. Log in")
        prYellow("3. Load account from save code")
        prLightGray("4. Play as guest")
        choice = input("Select 1-4: ").strip()
        if choice == "1":
            username = input("Choose a username: ").strip()
            if not username:
                print("Username can't be empty.")
            elif username in ACCOUNTS:
                print("That username is taken this session. Log in instead, or pick another.")
            else:
                password = input("Choose a password: ").strip()
                ACCOUNTS[username] = {
                    "username": username,
                    "password": password,
                    "character": None,
                }
                prGreen("Account created!")
                return username
        elif choice == "2":
            username = input("Username: ").strip()
            password = input("Password: ").strip()
            acc = ACCOUNTS.get(username)
            if acc and acc["password"] == password:
                prCyan(f"Welcome back, {username}!")
                return username
            prRed("Wrong username or password.")
        elif choice == "3":
            code = input("Paste your save code: ")
            acc = load_save_code(code)
            if acc:
                ACCOUNTS[acc["username"]] = acc
                prYellow(f"Save code loaded. Welcome back, {acc['username']}!")
                return acc["username"]
            prRed("That code is invalid or corrupted.")
        elif choice == "4":
            prLightGray("Playing as guest. Your character won't be saveable.")
            return "guest"
        else:
            prRed("Invalid choice.")


def offer_save():
    """After playing (including on quit), offer the logged-in player a save code."""
    global castMember
    if LOGGED_IN == "guest" or LOGGED_IN not in ACCOUNTS:
        return
    ACCOUNTS[LOGGED_IN]["character"] = castMember
    save = input("Type SAVE to get your save code (anything else to skip): ").strip().lower()
    if save == "save":
        print()
        print("=== YOUR SAVE CODE (copy this somewhere safe) ===")
        print(make_save_code(ACCOUNTS[LOGGED_IN]))
        print("=== Paste it into option 3 next time you play ===")
        print()


def Watching():
    Ask = input("Do you want to " + purple("Watch") + "? ").lower()
    if Ask == "quit":
        print("Your Eye closes, and you return to the hub.")
        return
    if Ask == "yes":
        print("Where?")
        print("1. Bartender")
        print("2. Weaponmaster")
        print("3. Lonely Knight")
        print("4.", purple("Random"))
        who = input("Select an option 1-4: ")
        if who == "quit":
            print("Your Eye closes, and you return to the hub.")
            return
        if who == "1":
            doingwhat = roll()
            if doingwhat == 1:
                print("The Bartender is polishing a sword.")
            elif doingwhat == 2:
                print(
                    "The Bartender is kneeling before an alter of a glowing figure, surrounded by spectral eyes. The figure has a halo similar to the sun."
                )
            elif doingwhat == 3:
                print("He's mixing a drink for a patron.")
            else:
                print("He turns to see your Eye.")
        elif who == "2":
            # TODO: swap in your own Weaponmaster flavor text
            print("The Weaponmaster is sharpening a blade.")
        elif who == "3":
            # TODO: swap in your own Lonely Knight flavor text
            print("The Lonely Knight stares into the fire, saying nothing.")
        elif who == "4":
            who = random.choice(["1", "2", "3"])
            print("(Your Eye drifts of its own accord...)")
            if who == "1":
                doingwhat = roll()
                if doingwhat == 1:
                    print("The Bartender is polishing a sword.")
                elif doingwhat == 2:
                    print(
                        "The Bartender is kneeling before an alter of a glowing figure, surrounded by spectral eyes. The figure has a halo similar to the sun."
                    )
                elif doingwhat == 3:
                    print("He's mixing a drink for a patron.")
                else:
                    print("He turns to see your Eye.")
            elif who == "2":
                print("The Weaponmaster is sharpening a blade.")
            elif who == "3":
                print("The Lonely Knight stares into the fire, saying nothing.")
        else:
            random_error()
    elif Ask == "no":
        return
    else:
        hearit = roll()
        if hearit >= 3:
            print("ℸ ̣⍑ᒷǁ∷ᒷ !¡∷𝙹˧∷ᒷᓭᓭ¦リ˧")
        elif hearit <= 2:
            print("You see a faint outline of an eye.")


gameloop = False


def roll():
    return random.randint(1, 6)


def roll2():
    return random.randint(7, 14)


WLKG = roll2()


def WatcherNameMaker():
    characters = [
        "a",
        "A",
        "b",
        "B",
        "c",
        "d",
        "D",
        "e",
        "E",
        "f",
        "F",
        "g",
        "G",
        "h",
        "H",
        "i",
        "I",
        "j",
        "J",
        "k",
        "K",
        "l",
        "L",
        "m",
        "M",
        "n",
        "N",
        "o",
        "O",
        "p",
        "P",
        "q",
        "Q",
        "r",
        "R",
        "s",
        "S",
        "t",
        "T",
        "u",
        "U",
        "v",
        "V",
        "w",
        "W",
        "x",
        "X",
        "y",
        "Y",
        "z",
        "Z",
        "~",
        "-",
    ]
    Amount = roll()
    WatcherName = "".join(random.sample(characters, Amount))
    return WatcherName


def random_error():
    code = roll()
    if code == 1:
        print("Error Code: ", code)
        print("Reason: Trying to Be Cheeky")
    elif code == 2:
        print("Error Code: ", code)
        print("Reason: Why are you seeing this?")
    elif code == 3:
        print("Error Code: ", code)
        print(purple("ᒷ∷∷𝙹∷"))
    elif code == 4:
        print("Error Code: ", code)
        print("I couldn't think of what to put here")
    else:
        print("Error Code: ", code)
        print(
            "Go read my fics on SpaceBattles, under RandomRobot99 or check out my art on UnVale under the same name."
        )


def Cast_Selector():
    global WLKG
    castMember = {
        "strength": "",
        "speed": "",
        "mana": "",
        "species": "",
        "name": "",
        "class": "",
        "intelligence": "",
        "stat_points": 10,
        "inventory": [],
        "WatcherName": WatcherNameMaker(),
        "health": "",
        "level": "1",
    }
    castMember["name"] = input("What is your first name? ")
    castMember["last_name"] = input("What is your last name? ")
    roll_result = roll()

    while castMember["species"] == "":
        if roll_result <= 5:
            print("What's your species?")
            prCyan("1. Human")
            prGreen("2. Elf")
            prLightGray("3. Orc")
            prGreen("4. Goblin")
            prYellow("5. Golem")
            print(" 6. Hybrid")
            SPECIES = input("Select a number from 1-6: ")
        elif roll_result == 6:
            print("What's your species?")
            print(purple("0. ∴ᔑℸ ̣ᓵ⍑ᒷ∷"))
            prCyan("1. Human")
            prGreen("2. Elf")
            prLightGray("3. Orc")
            prGreen("4. Goblin")
            prYellow("5. Golem")
            print(" 6. Hybrid")
            SPECIES = input("Select a number from 0-6: ")

        if SPECIES == "quit":
            print("Character creation cancelled.")
            return None
        elif SPECIES == "0":
            castMember["speed"] = 20
            castMember["strength"] = 25
            castMember["health"] = 25
            castMember["species"] = "Pureborn Watcher"
            castMember["mana"] = 30
            castMember["intelligence"] = 30
            castMember["inventory"].extend(["Ornate Mask", "Ornate Robes"])
        elif SPECIES == "1":
            castMember["strength"] = 5
            castMember["speed"] = 5
            castMember["mana"] = 25
            castMember["species"] = "Human"
            castMember["intelligence"] = 10
            castMember["health"] = 10
        elif SPECIES == "2":
            castMember["strength"] = 3
            castMember["speed"] = 6
            castMember["mana"] = 40
            castMember["species"] = "Elf"
            castMember["intelligence"] = 12
        elif SPECIES == "3":
            castMember["strength"] = 8
            castMember["speed"] = 3
            castMember["mana"] = 15
            castMember["species"] = "Orc"
            castMember["intelligence"] = 5
            castMember["health"] = 15
        elif SPECIES == "4":
            castMember["strength"] = 4
            castMember["speed"] = 7
            castMember["mana"] = 30
            castMember["species"] = "Goblin"
            castMember["intelligence"] = 8
            castMember["health"] = 5
        elif SPECIES == "5":
            castMember["strength"] = 10
            castMember["speed"] = 2
            castMember["mana"] = 10
            castMember["species"] = "Golem"
            castMember["intelligence"] = 3
            castMember["health"] = 20
        elif SPECIES == "6":
            while castMember["species"] == "":
                print("Which animal:")
                print("1. Avian")
                print("2. Slime")
                print("3. Vex")
                print("4. Deer")
                print("5. Demon")
                print("6. Elemental")
                AnimalChoice = input("Select an option 1-6: ")
                if AnimalChoice == "quit":
                    print("Character creation cancelled.")
                    return None
                elif AnimalChoice == "6":
                    while castMember["species"] == "":
                        print("Which type?")
                        print("1. Water")
                        print("2. Fire")
                        print("3. Earth")
                        print("4. Air")
                        print("5. Lightning")
                        print("6. Metal")
                        ElementalChoice = input("Select an option 1-6: ")
                        if ElementalChoice == "quit":
                            print("Character creation cancelled.")
                            return None
                        elif ElementalChoice == "1":
                            castMember["strength"] = 10
                            castMember["speed"] = 15
                            castMember["mana"] = 25
                            castMember["intelligence"] = 10
                            castMember["health"] = 18
                            castMember["species"] = "Water Elemental Hybrid"
                        elif ElementalChoice == "2":
                            castMember["strength"] = 15
                            castMember["speed"] = 10
                            castMember["mana"] = 25
                            castMember["intelligence"] = 8
                            castMember["health"] = 18
                            castMember["species"] = "Fire Elemental Hybrid"
                        elif ElementalChoice == "3":
                            castMember["strength"] = 15
                            castMember["speed"] = 8
                            castMember["mana"] = 25
                            castMember["intelligence"] = 18
                            castMember["health"] = 17
                            castMember["species"] = "Earth Elemental Hybrid"
                        elif ElementalChoice == "4":
                            castMember["strength"] = 8
                            castMember["speed"] = 15
                            castMember["mana"] = 25
                            castMember["intelligence"] = 18
                            castMember["health"] = 20
                            castMember["species"] = "Air Elemental Hybrid"
                        elif ElementalChoice == "5":
                            castMember["strength"] = 15
                            castMember["speed"] = 18
                            castMember["mana"] = 25
                            castMember["intelligence"] = 15
                            castMember["health"] = 20
                            castMember["species"] = "Lightning Elemental Hybrid"
                        elif ElementalChoice == "6":
                            castMember["strength"] = 20
                            castMember["speed"] = 5
                            castMember["mana"] = 25
                            castMember["intelligence"] = 15
                            castMember["health"] = 25
                            castMember["species"] = "Metal Elemental Hybrid"
                        else:
                            random_error()
                elif AnimalChoice == "1":
                    castMember["species"] = "Avian Hybrid"
                    castMember["speed"] = 15
                    castMember["strength"] = 5
                    castMember["intelligence"] = 10
                    castMember["mana"] = 20
                    castMember["health"] = 10
                elif AnimalChoice == "2":
                    castMember["species"] = "Slime Hybrid"
                    castMember["speed"] = 2
                    castMember["strength"] = 10
                    castMember["intelligence"] = 5
                    castMember["mana"] = 30
                    castMember["health"] = 15
                elif AnimalChoice == "3":
                    castMember["species"] = "Vex Hybrid"
                    castMember["speed"] = 8
                    castMember["strength"] = 7
                    castMember["intelligence"] = 8
                    castMember["mana"] = 25
                    castMember["health"] = 12
                elif AnimalChoice == "4":
                    castMember["species"] = "Deer Hybrid"
                    castMember["speed"] = 12
                    castMember["strength"] = 6
                    castMember["intelligence"] = 7
                    castMember["mana"] = 15
                    castMember["health"] = 8
                elif AnimalChoice == "5":
                    castMember["species"] = "Demon Hybrid"
                    castMember["speed"] = 10
                    castMember["strength"] = 8
                    castMember["intelligence"] = 10
                    castMember["mana"] = 25
                    castMember["health"] = 15
                else:
                    random_error()
        else:
            random_error()

    if SPECIES == "0" and roll_result == 6:
        castMember["strength"] = 10
        castMember["speed"] = 10
        castMember["mana"] = 100
        castMember["species"] = "Pureborn Watcher"
        castMember["intelligence"] = 100

    if roll_result <= 5:
        print_class_line("1", "Mage")
        print_class_line("2", "Warrior")
        print_class_line("3", "Rogue")
        print_class_line("4", "Artificer")
        print_class_line("5", "Alchemist")
        classChoice = input("Select a number 1-5: ")
    elif roll_result == 6:
        print_class_line("1", "Mage")
        print_class_line("2", "Warrior")
        print_class_line("3", "Rogue")
        print_class_line("4", "Artificer")
        print_class_line("5", "Alchemist")
        print_class_line("6", "Watcher Acolyte")
        classChoice = input("Select a number 1-6: ")

    if classChoice == "quit":
        print("Character creation cancelled.")
        return None
    elif classChoice == "1":
        castMember["mana"] += 15
        castMember["intelligence"] += 10
        castMember["class"] = "Mage"
        castMember["inventory"].extend(["Staff", "Old Robes"])
    elif classChoice == "2":
        castMember["speed"] += 5
        castMember["strength"] += 5
        castMember["class"] = "Warrior"
        castMember["inventory"].extend(["Old Sword", "Iron Armor"])
    elif classChoice == "3":
        castMember["speed"] += 10
        castMember["intelligence"] += 5
        castMember["class"] = "Rogue"
        castMember["inventory"].extend(
            ["Basic Daggers", "Tattered Cloak", "Basic Shortbow"]
        )
    elif classChoice == "4":
        castMember["intelligence"] += 15
        castMember["mana"] += 5
        castMember["class"] = "Artificer"
        castMember["inventory"].extend(["Basic Magic Handcannon", "Rune Carving Kit"])
    elif classChoice == "5":
        castMember["class"] = "Alchemist"
        castMember["intelligence"] += 10
        castMember["inventory"].extend(
            ["Basic Healing Tonic", "Basic Damage Potion", "Alchemy Kit"]
        )
    elif classChoice == "6" and roll_result == 6:
        castMember["mana"] += 20
        castMember["intelligence"] += 20
        castMember["class"] = "Watcher Acolyte"
        castMember["inventory"].extend(["Basic Mask", "Robes Of The All Seeing Eye"])
    else:
        print("Invalid class choice, defaulting to Mage.")
        castMember["mana"] += 15
        castMember["intelligence"] += 10
        castMember["class"] = "Mage"
        castMember["inventory"].extend(["Staff", "Old Robes"])

    print("You have chosen your role.")
    print("Name:", castMember["name"], castMember["last_name"])
    if castMember["species"] == "Pureborn Watcher":
        print("Species:", purple(castMember["species"]))
    else:
        print("Species:", castMember["species"])
    # The chosen class prints in its own color.
    print("Class:", end=" ")
    CLASS_COLORS[castMember["class"]](castMember["class"])
    print("Strength:", castMember["strength"])
    print("Speed:", castMember["speed"])
    print("Mana:", castMember["mana"])
    print("Intelligence:", castMember["intelligence"])
    print("Inventory:", ", ".join(castMember["inventory"]))
    if castMember["species"] == "Pureborn Watcher":
        print(purple("True Name: " + castMember["WatcherName"]))
    return castMember


def GAMESTART(begin):
    if begin.lower() == "quit":
        print("You slip back into darkness and return to the hub.")
        return
    if begin.lower() == "begin":
        print("The game of Violet Eyes and many lives has begun.")
        print("You come to in a small alcove.")
        Voices1 = roll()
        if Voices1 == 6:
            print(
                "You hear a faint whispered conversation by the entrance. Craning your head to look you see nothing."
            )
            print("")
            return
        if Voices1 <= 5:
            print(
                "You see a faint outline of a figure before they vanish in a burst of purple light."
            )
            print("")
            return
    else:
        print("You linger in the darkness, unsure how to begin...")
        print("")


def storypart1():
    print("Picking yourself off the ground you take a glance at your surroundings.")
    print("On the nearby wall you see a poster nearby.")


def POSTER():
    print(
        "You see a poster of a",
        castMember["species"].lower(),
        "who looks similar to you.",
    )
    prRed("It reads: Person Missing. Please report any sighting to the police.")
    print("")


def SHAKEHEAD():
    print("Shaking your head to clear your thoughts.")
    INTRUSIVETHOUGHTS = roll()
    if INTRUSIVETHOUGHTS == 6:
        print("You hear something.")
        print(purple("ᓭᒷᒷ ℸ ̣⍑ᒷ ⎓ꖎᒷ⟍̅˧ᒷꖎ¦リ˧ ¦ᓭ ∷ᒷℸ ̣⚍∷リ¦リ˧ ℸ ̣𝙹 ⚍ᓭ リ𝙹 ⍑ᒷ ¦ᓭリℸ ̣."))
        return
    if INTRUSIVETHOUGHTS <= 5 or castMember["species"] == "Pureborn Watcher":
        print("You feel like someone's watching you.")
        return


def StoryPart2():
    print(
        "Glancing up at a bar, you see an human staring at you with obvious fear in their eyes."
    )
    print(
        '"Get out of my bar you purple devil!" The presumed owner of the bar shouts at you, brandishing a sword.'
    )


def response():
    print("What do you say?")
    print("1. I don't mean any harm.")
    print("2. What do you mean?")
    print("3. Fine then.")
    response = input("Select a number 1-3: ")
    if response == "quit":
        print("You back away from the bar and return to the hub.")
        return
    if response == "1":
        print("The bartender gestures with his sword for you to go on.")
        print("1A. I just woke up.")
        print("1B. I came in, looking for shelter from the cold.")
        response1 = input("Select A or B: ").lower()
        if response1 == "a":
            print(
                '"So what you are saying is that you just poofed into existence here." The bartender says.'
            )
        elif response1 == "b":
            if castMember["species"] == "Golem":
                print(
                    "You're a golem made by Them. You don't need shelter. The bartender says."
                )
            else:
                print("Fair. The bartender says.")
        else:
            print(purple("-҉͍͕͇̘̘̜̪͈̳̦̟̟͚̝͈̗̥̖̄͗͑͆̂͆̄́̊̀̂̈́͒ͅͅ-̸̙̳̯̜̩͓̞̖̭̣̦͈̤͚̭̫͚̪͉̳̯̂̉̎̋͆̇̀̇̑̐̓̂̆̉ͅ-̸͖͍̞͈͉͔̦͔̱͙͈͚̳̯̲͙͉͚͔̟̮̲̱̉̋̑͋̇̔̈̒̒̇̒̆̊́̍́́̒̐̄͐̀-҉̭̰̫͍̘͈̞̘̟̳̪̬̤̮̖̖̯͔̇͆̎͗̎͛͌̈́̅̈̉͗́̑̈́̈ͅE̷͖̯̫̩̙̯̳̤̝͔̫̝͓̖̳̭̜̮̦̓́̐̽̇̏̈́́̈̌̎̉̏̔̈̚R҉̲̭̙̲͙͍̝͚̙͓̫̫̖̠̏̋̿́̐̂͋̇̈̔̔̾́R̸̘̰̣̯̩͎̫̜͚͕̰̟̟̬͚̎͛̓̾̈́̎̌̈̔̒͑̑̃͐͛̋͛̚Ö̷̭͈̘̱͈̤͖̪̳̫̥̞̠̑̍̿̓̃̈́͗̓̎͂̾̆͋̊̏̈̀̓̈Ȓ̵͚̙̱̲͉̞̫̦͙̫̜̠̦̝̫̣͍͖̩̩͑̆̃̌̂͐̒̊̂̌̎͂̀͐ͅ-҈͔̱̞͍̟̱͚̳͓̟̠̤̩̜̍̀͆͂̑̎̍͌̌̓̃̆͑̒̋-҉̙̖̤̪̰͎̦̜̟̲̳͇̊̽́͗̿̑̽̾̓̒͂́̀̏̋̿̋̈̀̂-̷͇̭̩͉̩̗͕͔̜̣͔̜̳̣͕̳̜͚͙̲͕̂̋̀̒̀̅͊̄̍̎̓́͑́̇͛͗͋̓͆̒͋̈-̵̯̤̘̭̯̥̗̝̜̘̪̠̯̋͐̋͊́̍͆̎̐̃͋̑̽̈̽̀͋̋̓́"))

    if response == "2":
        print(
            '"By void, this devil acts like they have no clue what I mean." It seems you chose the wrong words.'
        )
    if response == "3":
        print("The bartender seems to be shocked by your acceptance of his words.")
        print("You're really not going to kill me? The owner asks confused.")
        print("What do you say?")
        print("1C. Why would I?")
        print("1D. It doesn't help me, so why would I bother?")
        print("1E. I don't kill.")
        response2 = input("Select a letter C-E: ").lower()
        if response2 == "c":
            print('"Since you\'re a demon." The bartender says.')
            print('"What\'s your name?" You ask the bartender.')
            print('"My name is Xenit." The bart- Xenit says')
        if response2 == "d":
            print("The bartender grabs a sword from an nearby shelf.")
        if response2 == "e":
            print(
                '"You\'re actually leaving... without burning down the building." The bartender says.'
            )
            print('"Wait!? I never got your name."')
            print("My name is", castMember["name"])


def play_violet_eyes():
    """Runs one session of Violet Eyes. Saving happens on quit too."""
    global castMember

    # If the logged-in account has a saved character, offer to load it.
    saved = None
    if LOGGED_IN != "guest" and LOGGED_IN in ACCOUNTS:
        saved = ACCOUNTS[LOGGED_IN].get("character")
    if saved:
        use = input(
            f"Saved character found: {saved['name']} {saved['last_name']}. "
            "Type LOAD to use them, anything else to make a new one: "
        ).strip().lower()
        if use == "load":
            castMember = saved
            print("Character loaded.")
        else:
            castMember = Cast_Selector()
    else:
        castMember = Cast_Selector()

    if castMember is None:
        # Creation was cancelled; any older saved character stays untouched.
        return False

    begin = input("Type Begin to continue (or QUIT to return to the hub) ")
    GAMESTART(begin)
    storypart1()
    POSTER()
    SHAKEHEAD()
    StoryPart2()
    response()
    Watching()

    offer_save()   # runs whether the story was finished or the player quit early
    return False


def main():
    global LOGGED_IN
    print("Welcome to Violet Eyes")
    LOGGED_IN = account_menu()
    play_violet_eyes()


if __name__ == "__main__":
    main()
