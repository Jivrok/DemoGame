"""Core game engine: dice, combatants, and turn-based combat."""

import random


def roll_dice(expr):
    """Roll a dice expression like '2d6+3'."""
    expr = expr.replace(" ", "").lower()
    bonus = 0
    if "+" in expr:
        expr, b = expr.split("+")
        bonus = int(b)
    elif "-" in expr:
        expr, b = expr.split("-")
        bonus = -int(b)
    count, sides = expr.split("d")
    total = sum(random.randint(1, int(sides)) for _ in range(int(count)))
    return total + bonus


def d20(mod=0):
    return random.randint(1, 20) + mod


class Combatant:
    def __init__(self, name, hp, ac, init_mod, attacks, abilities=None, xp=0, boss=False, lore="", title="", cid=None):
        self.name = name
        self.id = cid
        self.title = title
        self.lore = lore
        self.max_hp = hp
        self.hp = hp
        self.ac = ac
        self.init_mod = init_mod
        self.attacks = attacks
        self.abilities = abilities or []
        self.xp = xp
        self.boss = boss
        self.alive = True
        self.restrained = False
        self.frightened_rounds = 0
        self.regen = 0
        self.ability_uses = {a["name"]: a.get("uses", 0) for a in self.abilities}
        self.ability_cooldown = {a["name"]: 0 for a in self.abilities}

    def heal(self, amount):
        self.hp = min(self.max_hp, self.hp + amount)

    def take_damage(self, amount):
        self.hp -= amount
        if self.hp <= 0:
            self.hp = 0
            self.alive = False

    def use_ability(self, name):
        if self.ability_uses.get(name, 0) > 0:
            self.ability_uses[name] -= 1
            return True
        return False

    def available_abilities(self):
        return [a for a in self.abilities
                if self.ability_uses.get(a["name"], 0) > 0
                and self.ability_cooldown.get(a["name"], 0) <= 0]


def make_monster(monster_def):
    return Combatant(
        name=monster_def["name"], title=monster_def["title"], lore=monster_def["lore"],
        hp=monster_def["hp"], ac=monster_def["ac"], init_mod=monster_def["init"],
        attacks=monster_def["attacks"], abilities=monster_def["abilities"],
        xp=monster_def["xp"], boss=monster_def["boss"], cid=monster_def["id"],
    )


def attack_roll(attacker, defender, attack, log, advantage=False, disadvantage=False):
    """Resolve one attack. Returns damage dealt (0 on miss)."""
    roll = random.randint(1, 20)
    if advantage and not disadvantage:
        roll = max(roll, random.randint(1, 20))
    if disadvantage and not advantage:
        roll = min(roll, random.randint(1, 20))
    total = roll + attack["bonus"]
    fright_penalty = 2 if attacker.frightened_rounds > 0 else 0
    total -= fright_penalty
    if defender.restrained:
        total += 2  # easier to hit a restrained foe
    if roll == 1:
        log.append(f"{attacker.name} rolls a natural 1 — critical miss!")
        return 0
    if roll == 20 or total >= defender.ac:
        dmg = roll_dice(attack["dice"])
        defender.take_damage(dmg)
        log.append(f"{attacker.name} hits {defender.name} with {attack['name']} for {dmg} damage "
                   f"(roll {roll}+{attack['bonus']} = {total} vs AC {defender.ac}).")
        return dmg
    log.append(f"{attacker.name} misses {defender.name} with {attack['name']} "
               f"(roll {roll}+{attack['bonus']} = {total} vs AC {defender.ac}).")
    return 0
