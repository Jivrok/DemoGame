"""D&D-like game: player creation, exploration, and turn-based combat.

Run interactively:  python3 game.py
Run a demo battle:   python3 game.py --demo
"""

import random
import sys

from monsters import TYPICAL_MONSTERS, BOSS_MONSTERS, ALL_MONSTERS
from engine import Combatant, make_monster, roll_dice, d20, attack_roll

CLASSES = {
    "fighter": {
        "name": "Fighter", "hp": 60, "ac": 17, "init": 2,
        "attacks": [
            {"name": "Longsword", "bonus": 6, "dice": "1d10+4", "desc": "A trusted steel blade."},
            {"name": "Shield Bash", "bonus": 5, "dice": "1d6+3", "desc": "A shield strike that can stagger."}
        ],
        "abilities": [
            {"name": "Second Wind", "desc": "Heal 2d8+4 HP.", "uses": 2},
            {"name": "Action Surge", "desc": "Take one extra attack this turn.", "uses": 1},
        ],
    },
    "rogue": {
        "name": "Rogue", "hp": 44, "ac": 14, "init": 5,
        "attacks": [
            {"name": "Rapier", "bonus": 7, "dice": "1d8+4", "desc": "A slender, precise blade."},
            {"name": "Sneak Attack", "bonus": 7, "dice": "2d6+4", "desc": "A devastating strike against an unaware or flanked foe."}
        ],
        "abilities": [
            {"name": "Cunning Action", "desc": "Disengage or dash, then still attack.", "uses": 2},
            {"name": "Smoke Bomb", "desc": "Vanish from sight; next attack has advantage.", "uses": 1},
        ],
    },
    "mage": {
        "name": "Mage", "hp": 36, "ac": 12, "init": 3,
        "attacks": [
            {"name": "Fire Bolt", "bonus": 7, "dice": "2d10", "desc": "A bolt of arcane flame."},
            {"name": "Dagger", "bonus": 4, "dice": "1d4+2", "desc": "For when the magic runs dry."}
        ],
        "abilities": [
            {"name": "Fireball", "desc": "Hurl an explosive fireball for 4d6 fire damage.", "uses": 3},
            {"name": "Mage Armor", "desc": "Raise AC to 15 for the rest of the battle.", "uses": 1},
            {"name": "Healing Word", "desc": "Restore 1d8+3 HP to yourself.", "uses": 2},
        ],
    },
}

BOSS_ORDER = ["hydra", "vampire_lord", "beholder", "lich", "ancient_red_dragon", "balor"]


def create_player():
    print("=== Character Creation ===")
    print("Choose your class:")
    for key, cls in CLASSES.items():
        print(f"  {key}: {cls['name']} — HP {cls['hp']}, AC {cls['ac']}")
    while True:
        choice = input("Class: ").strip().lower()
        if choice in CLASSES:
            break
        print("Please choose fighter, rogue, or mage.")
    name = input("Hero name: ").strip() or "Nameless Hero"
    cls = CLASSES[choice]
    player = Combatant(
        name=name, title=cls["name"], lore="", hp=cls["hp"], ac=cls["ac"],
        init_mod=cls["init"], attacks=cls["attacks"], abilities=cls["abilities"],
    )
    return player


def print_status(player, enemy):
    print(f"\n  {player.name} [{player.hp}/{player.max_hp} HP, AC {player.ac}]"
          f"  vs  {enemy.name} [{enemy.hp}/{enemy.max_hp} HP, AC {enemy.ac}]")


def player_turn(player, enemy, log):
    print("\nYour turn. Choose an action:")
    options = []
    for i, atk in enumerate(player.attacks, 1):
        options.append((f"Attack: {atk['name']} ({atk['dice']})", "attack", atk))
        print(f"  {i}) {options[-1][0]}")
    for i, ab in enumerate(player.available_abilities(), len(options) + 1):
        options.append((f"Ability: {ab['name']} — {ab['desc']}", "ability", ab))
        print(f"  {i}) {options[-1][0]}")
    potion_idx = len(options) + 1
    print(f"  {potion_idx}) Drink a healing potion (1d10+5 HP)")
    flee_idx = potion_idx + 1
    print(f"  {flee_idx}) Flee")
    while True:
        try:
            pick = int(input("Action: ").strip())
        except ValueError:
            print("Enter a number.")
            continue
        if 1 <= pick <= len(options):
            kind, payload = options[pick - 1][1], options[pick - 1][2]
            if kind == "attack":
                attack_roll(player, enemy, payload, log)
                return "continue"
            else:
                if payload["name"] == "Second Wind":
                    amt = roll_dice("2d8+4")
                    player.heal(amt)
                    log.append(f"{player.name} uses Second Wind and recovers {amt} HP.")
                elif payload["name"] == "Action Surge":
                    log.append(f"{player.name} surges forward and may attack again!")
                    atk = player.attacks[0]
                    attack_roll(player, enemy, atk, log)
                elif payload["name"] == "Cunning Action":
                    log.append(f"{player.name} disengages gracefully, ready to strike with advantage.")
                    attack_roll(player, enemy, player.attacks[1], log, advantage=True)
                elif payload["name"] == "Smoke Bomb":
                    log.append(f"{player.name} vanishes in smoke — next attack has advantage!")
                    attack_roll(player, enemy, player.attacks[1], log, advantage=True)
                elif payload["name"] == "Fireball":
                    dmg = roll_dice("4d6")
                    enemy.take_damage(dmg)
                    log.append(f"{player.name} hurls a Fireball for {dmg} fire damage!")
                elif payload["name"] == "Mage Armor":
                    player.ac = 15
                    log.append(f"{player.name} is wreathed in mage armor (AC 15).")
                elif payload["name"] == "Healing Word":
                    amt = roll_dice("1d8+3")
                    player.heal(amt)
                    log.append(f"{player.name} speaks a word of healing, recovering {amt} HP.")
                player.use_ability(payload["name"])
                return "continue"
        elif pick == potion_idx:
            if player.potions > 0:
                player.potions -= 1
                amt = roll_dice("1d10+5")
                player.heal(amt)
                log.append(f"{player.name} drinks a potion and recovers {amt} HP.")
                return "continue"
            print("No potions left!")
        elif pick == flee_idx:
            roll = d20(player.init_mod)
            if roll >= 12:
                log.append(f"{player.name} flees the battle! (roll {roll})")
                return "fled"
            log.append(f"{player.name} tries to flee but is cut off! (roll {roll})")
            return "continue"
        else:
            print("Invalid choice.")


def enemy_turn(player, enemy, log):
    for ab in enemy.abilities:
        if ab["name"] == "Regeneration" and enemy.alive:
            enemy.heal(10)
            log.append(f"{enemy.name} regenerates 10 HP.")
    avail = enemy.available_abilities()
    if avail and random.random() < 0.45:
        ab = random.choice(avail)
        enemy.use_ability(ab["name"])
        if ab["name"] == "Fire Breath":
            save = d20(player.init_mod)
            dmg = roll_dice("8d6") if save < 15 else roll_dice("4d6")
            player.take_damage(dmg)
            log.append(f"{enemy.name} breathes fire! You {'fail' if save < 15 else 'barely make'} your save — {dmg} damage.")
        elif ab["name"] == "Wing Buffet":
            dmg = roll_dice("2d8")
            player.take_damage(dmg)
            log.append(f"{enemy.name}'s wings buffet you for {dmg} damage and knock you prone!")
        elif ab["name"] == "Frightful Presence":
            save = d20(player.init_mod)
            if save < 13:
                player.frightened_rounds = 3
                log.append(f"{enemy.name}'s terrible presence fills you with dread! (-2 to attacks for 3 rounds)")
            else:
                log.append(f"You steel your heart against {enemy.name}'s presence.")
        elif ab["name"] == "Paralyzing Touch":
            dmg = roll_dice("3d6")
            player.take_damage(dmg)
            save = d20(player.init_mod)
            if save < 14:
                player.restrained = True
                log.append(f"{enemy.name}'s paralyzing touch deals {dmg} damage — you are paralyzed!")
            else:
                log.append(f"{enemy.name}'s touch deals {dmg} damage, but you resist the paralysis.")
        elif ab["name"] in ("Power Word: Pain",):
            dmg = roll_dice("6d8")
            player.take_damage(dmg)
            log.append(f"{enemy.name} speaks a word of agony — {dmg} necrotic damage!")
        elif ab["name"] == "Summon Skeletons":
            log.append(f"{enemy.name} raises skeletons from the ground! (They harry you for 2d6 damage.)")
            player.take_damage(roll_dice("2d6"))
        elif ab["name"] == "Soul Cage":
            log.append(f"{enemy.name}'s soul retreats to its phylactery — it will be immune next round!")
            enemy._soul_cage = True
        elif ab["name"] == "Eye Rays":
            rays = ["sleep", "paralysis", "fear", "disintegration"]
            ray = random.choice(rays)
            if ray == "disintegration":
                dmg = roll_dice("5d10")
                player.take_damage(dmg)
                log.append(f"A ray of disintegration from {enemy.name} hits you for {dmg} damage!")
            else:
                save = d20(player.init_mod)
                if save < 13:
                    if ray == "fear":
                        player.frightened_rounds = 2
                    elif ray == "paralysis":
                        player.restrained = True
                    log.append(f"{enemy.name}'s {ray} ray takes hold! (save failed: {save})")
                else:
                    log.append(f"You resist {enemy.name}'s {ray} ray. (save {save})")
        elif ab["name"] == "Anti-Magic Cone":
            log.append(f"{enemy.name}'s anti-magic cone suppresses all magic nearby!")
        elif ab["name"] == "Charm":
            save = d20(player.init_mod + 2)
            if save < 13:
                log.append(f"{enemy.name}'s gaze charms you — you cannot bring yourself to harm it for 2 rounds!")
                player._charmed = 2
            else:
                log.append(f"You resist {enemy.name}'s charm. (save {save})")
        elif ab["name"] == "Misty Escape":
            log.append(f"{enemy.name} dissolves into mist and re-forms across the field!")
            enemy._mist = True
        elif ab["name"] == "Children of the Night":
            dmg = roll_dice("2d8")
            player.take_damage(dmg)
            log.append(f"Rats and wolves pour from the shadows for {dmg} damage!")
        elif ab["name"] == "Evil Eye Ray":
            save = d20(player.init_mod)
            dmg = roll_dice("6d10") if save < 15 else roll_dice("3d10")
            player.take_damage(dmg)
            log.append(f"{enemy.name}'s evil eye sears you for {dmg} damage!")
        elif ab["name"] == "Poison Breath":
            dmg = roll_dice("4d8")
            player.take_damage(dmg)
            log.append(f"{enemy.name} sprays poison — {dmg} poison damage!")
        elif ab["name"] == "Regrowing Heads":
            heads = roll_dice("1d2")
            enemy.heal(heads * 10)
            log.append(f"{enemy.name} regrows {heads} head(s), recovering {heads * 10} HP.")
        elif ab["name"] == "Web Wrap":
            log.append(f"{enemy.name} wraps you in sticky webbing — you are restrained!")
            player.restrained = True
        elif ab["name"] == "Pack Howl":
            log.append(f"{enemy.name} howls — its next attack has advantage!")
            enemy._howl = True
        elif ab["name"] == "Stench of the Grave":
            save = d20(player.init_mod)
            if save < 12:
                log.append(f"The stench of {enemy.name} sickens you! (-2 on your next roll)")
                player.frightened_rounds = max(player.frightened_rounds, 1)
            else:
                log.append(f"You hold your breath against the grave-stench. (save {save})")
        else:
            log.append(f"{enemy.name} uses {ab['name']}!")
        return
    atk = random.choice(enemy.attacks)
    adv = getattr(enemy, "_howl", False)
    attack_roll(enemy, player, atk, log, advantage=adv)
    if getattr(enemy, "_howl", False):
        enemy._howl = False
    if enemy.name == "Ghoul" and player.alive:
        enemy.heal(roll_dice("1d6"))
        log.append(f"{enemy.name} feasts on your wound, healing.")


def run_battle(player, enemy, demo=False):
    log = []
    print(f"\n=== BATTLE: {enemy.name}, {enemy.title} ===")
    print(enemy.lore)
    if enemy.boss:
        print("*** BOSS ENCOUNTER ***")
    order = sorted([(player, "player"), (enemy, "enemy")], key=lambda c: d20(c[0].init_mod), reverse=True)
    turn = 0
    while player.alive and enemy.alive:
        turn += 1
        log.append(f"\n--- Round {turn} ---")
        for combatant, side in order:
            if not combatant.alive:
                continue
            if combatant.frightened_rounds > 0:
                combatant.frightened_rounds -= 1
            if getattr(combatant, "_soul_cage", False):
                combatant._soul_cage = False
                log.append(f"{combatant.name}'s soul is shielded in its phylactery — immune this round!")
                continue
            if getattr(combatant, "_mist", False):
                combatant._mist = False
                log.append(f"{combatant.name} is untargetable as mist this round!")
                continue
            if side == "player":
                if getattr(player, "_charmed", 0) > 0:
                    player._charmed -= 1
                    log.append(f"{player.name} is charmed and cannot attack {enemy.name}!")
                    continue
                result = player_turn(player, enemy, log) if not demo else "continue"
                if result == "fled":
                    break
                if demo:
                    attack_roll(player, enemy, random.choice(player.attacks), log)
            else:
                enemy_turn(player, enemy, log)
            if player.restrained:
                player.restrained = False
        print_status(player, enemy)
    for line in log:
        print(line)
    if enemy.alive and not player.alive:
        if enemy.boss and enemy.id == "balor":
            dmg = roll_dice("10d6")
            log.append(f"{enemy.name} explodes in death throes for {dmg} fire damage to everything nearby!")
        print(f"\n*** {player.name} has fallen... ***")
        return False
    print(f"\n*** Victory! {enemy.name} is slain! (+{enemy.xp} XP) ***")
    return True


def main():
    demo = "--demo" in sys.argv
    player = create_player() if not demo else Combatant(
        name="Demo Fighter", title="Fighter", hp=60, ac=17, init_mod=2,
        attacks=CLASSES["fighter"]["attacks"], abilities=CLASSES["fighter"]["abilities"])
    player.potions = 3
    xp = 0
    if demo:
        print("Running demo battles (headless)...\n")
        for mon_id in ["goblin", "orc", "dire_wolf"]:
            enemy = make_monster(ALL_MONSTERS[mon_id])
            ok = run_battle(player, enemy, demo=True)
            if not ok:
                player.hp = player.max_hp
                print("(demo: hero revived with full HP)\n")
            else:
                xp += enemy.xp
        boss = make_monster(ALL_MONSTERS["ancient_red_dragon"])
        ok = run_battle(player, boss, demo=True)
        if ok:
            xp += boss.xp
        print(f"\nDemo complete. Total XP earned: {xp}")
        return
    print(f"\nWelcome, {player.name} the {player.title}. The road is dark, and old evils stir.")
    for i, boss_id in enumerate(BOSS_ORDER, 1):
        print(f"\n--- Quest {i}: Defeat {ALL_MONSTERS[boss_id]['name']} ---")
        input("Press Enter to face your destiny...")
        enemy = make_monster(ALL_MONSTERS[boss_id])
        if random.random() < 0.4 and player.alive:
            adds = random.sample(TYPICAL_MONSTERS, 2)
            print("Ambushed on the way! Two monsters join the fight's first rounds!")
        won = run_battle(player, enemy)
        if won:
            xp += enemy.xp
            if player.hp < player.max_hp // 2:
                player.heal(player.max_hp // 3)
                print(f"You catch your breath and recover {player.max_hp // 3} HP.")
        else:
            print(f"\nGame over, {player.name}. Total XP: {xp}. The legends will sing of your attempt.")
            return
    print(f"\n*** All bosses defeated! {player.name} is a legend of the realm! Total XP: {xp} ***")


if __name__ == "__main__":
    main()
