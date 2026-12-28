# Old Lore RPG

A text-based, Dungeons & Dragons-like game. Every monster is designed from old
mythology and folklore.

## Play

```bash
python3 game.py          # interactive: create a hero, fight 6 boss quests
python3 game.py --demo   # headless demo battles
```

## Files

- `monsters.py` — the bestiary: 9 typical monsters and 6 boss monsters, each
  with stats, attacks, abilities, XP, and its lore source.
- `engine.py` — dice (`d20`, `NdM+K`), the `Combatant` class, and attack resolution.
- `game.py` — player classes (Fighter / Rogue / Mage), turn-based combat loop,
  quest progression through all bosses.

## Bestiary highlights

Typical: Goblin, Kobold, Skeleton, Giant Spider, Dire Wolf, Ghoul, Orc Raider,
Giant Rat, Cultist Acolyte.

Bosses: Ancient Red Dragon (Beowulf / Smaug / Zmey Gorynych), Lich (Koschei the
Deathless), Beholder, Vampire Lord (strigoi / Dracula), Balor of the Evil Eye
(Celtic Fomorian), Lernaean Hydra (Greek legend).
