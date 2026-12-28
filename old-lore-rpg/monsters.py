"""Monster bestiary for the game.

Every monster is inspired by old lore and mythology. Each entry carries:
  name, title, lore, hp, ac, initiative bonus, attacks (list of dicts),
  abilities (list of dicts), xp reward, and whether it is a boss.
"""

# ---------------------------------------------------------------------------
# Typical monsters (random encounters)
# ---------------------------------------------------------------------------

TYPICAL_MONSTERS = [
    {
        "id": "goblin",
        "name": "Goblin",
        "title": "the Scar-Faced Sneak",
        "lore": ("From European folklore: small, cruel cave-dwellers that hate "
                 "sunlight and steal anything shiny. Tolkien's goblins of the "
                 "Misty Mountains descend from the same old root."),
        "hp": 14, "ac": 13, "init": 2,
        "attacks": [
            {"name": "Rusty Shiv", "bonus": 4, "dice": "1d6+2", "desc": "A jagged blade wielded with spite."}
        ],
        "abilities": [
            {"name": "Nimble Escape", "desc": "Once per battle, may disengage and flee the fight.", "uses": 1}
        ],
        "xp": 25, "boss": False,
    },
    {
        "id": "kobold",
        "name": "Kobold",
        "title": "the Candle in the Dark",
        "lore": ("From German mining folklore: small dragon-kin spirits of the "
                 "mines, said to sabotage tunnels or guide lucky miners, "
                 "depending on their mood."),
        "hp": 10, "ac": 12, "init": 1,
        "attacks": [
            {"name": "Pit Trap Snap", "bonus": 3, "dice": "1d4+2", "desc": "A spring-loaded snare hidden in the dark."}
        ],
        "abilities": [
            {"name": "Pack Tactics", "desc": "Gains +2 to attack when an ally is adjacent.", "uses": 0}
        ],
        "xp": 20, "boss": False,
    },
    {
        "id": "skeleton",
        "name": "Skeleton",
        "title": "the Rattling Risen",
        "lore": ("Universal old-lore figure: the animated bones of the dead, found "
                 "in every tradition from Egyptian tomb guardians to the Danse "
                 "Macabre of medieval Europe."),
        "hp": 16, "ac": 12, "init": 1,
        "attacks": [
            {"name": "Bone Club", "bonus": 4, "dice": "1d6+2", "desc": "A femur swung like a cudgel."},
            {"name": "Rusty Short Sword", "bonus": 4, "dice": "1d8+1", "desc": "A blade that never needed sharpening."}
        ],
        "abilities": [
            {"name": "Undying", "desc": "Immune to poison and fear.", "uses": 0}
        ],
        "xp": 30, "boss": False,
    },
    {
        "id": "giant_spider",
        "name": "Giant Spider",
        "title": "the Silk Widow of the Web",
        "lore": ("Echoes Arachne of Greek myth and Ungoliant of Tolkien's deep "
                 "dark: a many-eyed weaver whose bite numbs the limbs."),
        "hp": 22, "ac": 14, "init": 3,
        "attacks": [
            {"name": "Venomous Bite", "bonus": 5, "dice": "1d8+3", "desc": "Paralytic venom burns like cold fire."}
        ],
        "abilities": [
            {"name": "Web Wrap", "desc": "On a hit, the target is restrained (disadvantage on next attack).", "uses": 2}
        ],
        "xp": 40, "boss": False,
    },
    {
        "id": "dire_wolf",
        "name": "Dire Wolf",
        "title": "the Winter Maw",
        "lore": ("Descended in legend from Fenrir, the great wolf of Norse myth: "
                 "a predator big enough to swallow a horse whole."),
        "hp": 26, "ac": 13, "init": 4,
        "attacks": [
            {"name": "Crushing Bite", "bonus": 5, "dice": "2d6+3", "desc": "Jaws like a bear trap."}
        ],
        "abilities": [
            {"name": "Pack Howl", "desc": "Howls for advantage on its next attack roll.", "uses": 1}
        ],
        "xp": 45, "boss": False,
    },
    {
        "id": "ghoul",
        "name": "Ghoul",
        "title": "the Grave-Robber",
        "lore": ("From Arabic folklore, the ghul: a shape-shifting demon that haunts "
                 "graveyards and devours the dead (and the living)."),
        "hp": 24, "ac": 12, "init": 2,
        "attacks": [
            {"name": "Claws", "bonus": 4, "dice": "2d4+2", "desc": "Long nails that reek of the tomb."}
        ],
        "abilities": [
            {"name": "Stench of the Grave", "desc": "Target must save or be sickened (-2 on next roll).", "uses": 2},
            {"name": "Feast", "desc": "Heals 1d6 HP when it hits a living foe.", "uses": 0}
        ],
        "xp": 40, "boss": False,
    },
    {
        "id": "orc",
        "name": "Orc Raider",
        "title": "the Green Scourge",
        "lore": ("Old English 'orc' meant a demon of the underworld before Tolkien "
                 "made them the disciplined soldier-race we know."),
        "hp": 32, "ac": 15, "init": 1,
        "attacks": [
            {"name": "Notched Axe", "bonus": 5, "dice": "1d10+3", "desc": "A heavy blade for hacking through mail."},
            {"name": "Javelin", "bonus": 4, "dice": "1d8+2", "desc": "Thrown before the charge."}
        ],
        "abilities": [
            {"name": "Aggressive Charge", "desc": "May close distance and attack in the same turn.", "uses": 0}
        ],
        "xp": 55, "boss": False,
    },
    {
        "id": "giant_rat",
        "name": "Giant Rat",
        "title": "the Sewer King",
        "lore": ("Every old city has them: rats grown huge on refuse and dark, "
                 "said to be the familiars of witches in European folk tales."),
        "hp": 12, "ac": 12, "init": 3,
        "attacks": [
            {"name": "Gnawing Bite", "bonus": 3, "dice": "1d6+1", "desc": "Diseased teeth."}
        ],
        "abilities": [
            {"name": "Skitter", "desc": "Hard to pin down: +2 AC against one attacker.", "uses": 0}
        ],
        "xp": 15, "boss": False,
    },
    {
        "id": "cultist",
        "name": "Cultist Acolyte",
        "title": "the Veiled Chanter",
        "lore": ("From the age-old fear of secret societies: robed figures chanting "
                 "in dead languages to powers that should stay asleep."),
        "hp": 20, "ac": 12, "init": 2,
        "attacks": [
            {"name": "Ceremonial Dagger", "bonus": 4, "dice": "1d6+2", "desc": "A blade etched with forbidden words."}
        ],
        "abilities": [
            {"name": "Dark Bolt", "desc": "Hurls a bolt of necrotic energy for 2d6 damage.", "uses": 2}
        ],
        "xp": 35, "boss": False,
    },
]

# ---------------------------------------------------------------------------
# Boss monsters
# ---------------------------------------------------------------------------

BOSS_MONSTERS = [
    {
        "id": "ancient_red_dragon",
        "name": "Ancient Red Dragon",
        "title": "Scorchmaw, the Wyrm of the Mountain",
        "lore": ("The archetypal dragon of old lore: Beowulf's hoard-guard, "
                 "Smaug of the Lonely Mountain, and the Slavic Zmey Gorynych all "
                 "feed the same legend of a fire-breathing tyrant atop its gold."),
        "hp": 220, "ac": 19, "init": 6,
        "attacks": [
            {"name": "Bite", "bonus": 12, "dice": "2d10+7", "desc": "Teeth like black daggers."},
            {"name": "Claw Rake", "bonus": 12, "dice": "2d8+7", "desc": "Talons that open wounds that do not close."}
        ],
        "abilities": [
            {"name": "Fire Breath", "desc": "Exhales a cone of flame: 8d6 fire damage, DEX save for half.", "uses": 3, "recharge": 2},
            {"name": "Wing Buffet", "desc": "Beats its wings, knocking all nearby foes prone and dealing 2d8 damage.", "uses": 2},
            {"name": "Frightful Presence", "desc": "At battle start, enemies must save or be frightened (-2 to attacks) for 3 rounds.", "uses": 1}
        ],
        "xp": 1500, "boss": True,
    },
    {
        "id": "lich",
        "name": "Lich",
        "title": "Veythar the Deathless",
        "lore": ("From the Slavic 'lichiy' and the Koschei the Deathless of Russian "
                 "tales: a sorcerer who cheated death by hiding his soul, now a "
                 "withered king in a tower of bones."),
        "hp": 180, "ac": 17, "init": 8,
        "attacks": [
            {"name": "Paralyzing Touch", "bonus": 10, "dice": "3d6", "desc": "Cold that stops the heart; target must save or be paralyzed."}
        ],
        "abilities": [
            {"name": "Power Word: Pain", "desc": "Necrotic word deals 6d8 damage and weakens the target.", "uses": 2},
            {"name": "Summon Skeletons", "desc": "Raises 2 skeletons to fight beside it.", "uses": 2},
            {"name": "Soul Cage", "desc": "Once per battle, when reduced below 40 HP, becomes immune to damage for 1 round as its soul retreats to its phylactery.", "uses": 1}
        ],
        "xp": 2000, "boss": True,
    },
    {
        "id": "beholder",
        "name": "Beholder",
        "title": "Gloomfang, the Many-Eyed Tyrant",
        "lore": ("Born from the deep imagination of old weird fiction: a floating orb "
                 "of ten eyestalks, each eye a different ray of ruin, hated by all "
                 "who gaze upon it."),
        "hp": 160, "ac": 16, "init": 7,
        "attacks": [
            {"name": "Bite", "bonus": 9, "dice": "2d8+5", "desc": "A maw of needle teeth at the orb's center."}
        ],
        "abilities": [
            {"name": "Eye Rays", "desc": "Fires 3 random eye rays per turn: sleep, paralysis, fear, disintegration (5d10), or death.", "uses": 0},
            {"name": "Anti-Magic Cone", "desc": "Suppresses all magic in a cone for 1 round.", "uses": 2}
        ],
        "xp": 1800, "boss": True,
    },
    {
        "id": "vampire_lord",
        "name": "Vampire Lord",
        "title": "Count Vraescu, the Pale Aristocrat",
        "lore": ("Forged from the Slavic strigoi and the historical terrors of "
                 "Transylvania, immortalized by Stoker's Dracula: a noble predator "
                 "who drinks blood and cannot abide the sun."),
        "hp": 170, "ac": 17, "init": 9,
        "attacks": [
            {"name": "Rake Claws", "bonus": 10, "dice": "2d6+6", "desc": "Fingers like scalpels."},
            {"name": "Bite", "bonus": 10, "dice": "1d10+6", "desc": "Fangs that drain life itself."}
        ],
        "abilities": [
            {"name": "Charm", "desc": "Target must save or be charmed and unable to harm the vampire for 2 rounds.", "uses": 2},
            {"name": "Misty Escape", "desc": "Turns to mist, becoming untargetable for 1 round.", "uses": 2},
            {"name": "Children of the Night", "desc": "Summons 1d4 giant rats or wolves.", "uses": 1},
            {"name": "Regeneration", "desc": "Regain 10 HP at the start of each of its turns (unless hit by radiant damage).", "uses": 0}
        ],
        "xp": 1700, "boss": True,
    },
    {
        "id": "balor",
        "name": "Balor of the Evil Eye",
        "title": "the One-Eyed Demon of the Deep",
        "lore": ("From Celtic myth, slayer of the High King Nuada: a giant Fomorian "
                 "demon whose single evil eye unleashes a deadly ray, wielding a "
                 "whip of living flame."),
        "hp": 240, "ac": 19, "init": 5,
        "attacks": [
            {"name": "Flame Whip", "bonus": 12, "dice": "3d8+7", "desc": "A lash of living fire that wraps and burns."},
            {"name": "Demon Sword", "bonus": 12, "dice": "2d10+7", "desc": "A blade that drinks the souls it slays."}
        ],
        "abilities": [
            {"name": "Death Throes", "desc": "When slain, explodes for 10d6 fire damage to everything nearby.", "uses": 0},
            {"name": "Evil Eye Ray", "desc": "The baleful eye deals 6d10 damage; save for half.", "uses": 3},
            {"name": "Teleport", "desc": "May vanish and reappear anywhere on the battlefield.", "uses": 0}
        ],
        "xp": 2200, "boss": True,
    },
    {
        "id": "hydra",
        "name": "Lernaean Hydra",
        "title": "the Many-Headed Serpent of the Mire",
        "lore": ("From Greek legend: the serpent slain by Heracles in the marshes of "
                 "Lerna, whose heads regrew two for each one cut off."),
        "hp": 200, "ac": 16, "init": 4,
        "attacks": [
            {"name": "Multi-Bite", "bonus": 9, "dice": "3d8+5", "desc": "Several heads strike at once."}
        ],
        "abilities": [
            {"name": "Regrowing Heads", "desc": "Regrows 1d2 heads (and 10 HP each) at the start of its turn, up to its maximum.", "uses": 0},
            {"name": "Poison Breath", "desc": "Sprays venom: 4d8 poison damage in a cloud.", "uses": 2}
        ],
        "xp": 1600, "boss": True,
    },
]

ALL_MONSTERS = {m["id"]: m for m in TYPICAL_MONSTERS + BOSS_MONSTERS}
