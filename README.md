# rts-project
Real time strategy live coding with Claude

A 2D real-time strategy game in pixel art, written in Python with pygame-ce.
Pick a faction, recruit your crew and steal the rival's relic, best of three.

## Setting

A fictional present-day metropolis inspired by São Paulo, where orcs, goblins,
elves and other fantasy peoples have always lived alongside humans. Magic
survives only in relics: rare, precious objects hidden in everyday life. Four
factions fight over them. The tone is crime drama with dark humor.

| Faction | Melee | Ranged | Play style | Relic |
|---|---|---|---|---|
| Ferro-Velho | Orc mechanic | Dwarf riveter | Tough and slow | The engine that never stops |
| Galeria | Goblin street vendor | Human with a slingshot | Cheap, fast and fragile | Battery radio |
| Cobertura | Troll bodyguard | Elf sniper | Expensive, long range | The painting that changes owners |
| Polícia | Ogre with a shield | Stun gun officer | Shield against shots | The seized saint card |

## Rules

- Choose one faction; the rival is drawn at random from the other three.
- Carry the enemy relic to your own base to win the round. Two rounds win the
  match, and each round starts from scratch.
- Money comes in over time and pays for recruits.
- A unit carrying a relic is slower and cannot attack. If it dies, the relic
  drops: its owners return it by touching it, and thieves can pick it up again.

## Getting started

```
pip install -r requirements.txt
python main.py
```

If the original `pygame` package is installed, run `pip uninstall pygame`
first, as it conflicts with `pygame-ce`.

The title screen offers Play, the lore, the tutorial and Quit. The first time
you choose Play, the tutorial runs before the faction selection; you can skip
it.

## Controls

| Action | Input |
|---|---|
| Select a unit | Left click |
| Select a group | Left click and drag |
| Add to selection | Shift + left click or drag |
| Remove a unit from selection | Shift + left click on it |
| Move in formation | Right click |
| Attack an enemy | Right click on it |
| Steal the relic | Right click on it, then move back to your base |
| Recruit | Q (melee), W (ranged), or click the buttons |
| Queue a destination | Shift + right click |
| Stop | S |
| Move the camera | Arrow keys, or click the minimap |
| Pause (resume, tutorial or main menu) | Esc |
| Next / previous page in the lore and tutorial | Click, Space or arrow keys |

## Project structure

| File | Responsibility |
|---|---|
| `main.py` | Entry point, game loop and switching between screens |
| `config.py` | Game settings (speeds, sizes, colors) |
| `factions.py` | The four factions and their units |
| `city.py` | Map layout: buildings, cars, rooftops and bases |
| `match.py` | Rounds, money, recruiting, relics and score |
| `ai.py` | Computer opponent |
| `world.py` | Game state, simulation and unit collision |
| `unit.py` | Unit state and movement |
| `unit_types.py` | Attributes of a unit type |
| `combat.py` | Targeting, chasing, attacks and deaths |
| `commands.py` | Group orders (move, attack, fetch the relic, stop) |
| `terrain.py` | Terrain heights and cliffs |
| `pathfinding.py` | Navigation grid and A* pathfinding |
| `player_input.py` | Mouse and keyboard handling |
| `camera.py` | World/screen coordinate conversion |
| `renderer.py` | Drawing of the match |
| `sprites.py` | Pixel art characters and relics |
| `scenery.py` | Pixel art city |
| `effects.py` | Shots, hits and falls |
| `hud.py` | Score, recruiting, minimap and messages |
| `title.py` | Title screen and pause menu |
| `menu.py` | Faction selection |
| `slides.py` | Animated pages with typed text |
| `lore.py` | Lore scenes and texts |
| `tutorial.py` | Tutorial scenes and texts |
| `stage.py` | City backdrop and actors for those scenes |
| `ui.py` | Panels, buttons and text wrapping |
| `progress.py` | Remembers whether the tutorial has been seen |
| `pixel_font.py` | Pixel font with Portuguese accents |

## What has been done

### Basic movement
- Single, box and additive unit selection
- Group movement in formation
- Destination queue and stop command
- Collision avoidance between units
- Scrollable map with a camera
- Fixed-timestep simulation, independent of the frame rate

### Obstacles and pathfinding
- Rectangular obstacles, defined in `city.py`
- Unit collision with obstacles, sliding along walls
- A* pathfinding on a grid, smoothed into straight segments
- Block routing: nearby units share a single route and follow it in parallel
  lanes, which keeps the group together and orders fast to compute
- Narrow passages: gaps as small as one unit wide are detected anywhere
  on the map, and blocks cross them in single file
- Formation faces the direction of arrival
- Formation slots relocated when they fall on or behind an obstacle
- Idle units give way to moving ones, then return to their slot

### Basic combat
- Two teams, unit health and health bars
- Ranged and melee units, defined for each faction in `factions.py`
- Attack command: the group moves in blocks and attacks once in range
- Units without orders engage nearby enemies, help neighboring allies and
  return to their position afterwards
- Fighting units hold their ground when pushed by others
- Obstacles block shots

### Terrain heights
- Rectangular areas with three height levels above the ground, defined in
  `city.py`; higher areas are darker
- Units move between areas at most one level apart; other edges are cliffs,
  drawn as walls, and pathfinding goes around them
- Ranged attacks have a 25% chance to miss per level the target is above
- Melee attacks reach targets at most one level above or below

### Relic match
- Faction selection, random rival and best-of-three rounds
- Relics that can be stolen, dropped, returned and delivered
- Income and recruiting queue, with up to 24 units per side
- Computer opponent that recruits, defends, raids and chases thieves, with the
  same income as the player

### Pixel art
- Characters, relics, city and font drawn entirely by code, with no image files
- Walking and attack animations in four directions
- Shots, hits, falls, minimap and on-screen messages

### Title screen, lore and tutorial
- Animated title screen, usable with the mouse or the keyboard
- Animated lore in 13 pages: the city, its peoples, the auction, each faction
  and each relic
- Animated tutorial in 8 pages, shown automatically before the first game
- Pause menu with a way back to the main menu

## Known limitations

- Relics have no powers yet: they are only the objective.
- Units on the move ignore enemies until they arrive.
- There is no sound.

- Terrain does not block shots or sight.
- Attacks cannot be queued with Shift.
- Obstacles are static: the navigation grid is built once at startup.
- A block follows one route, so large blocks may queue in narrow passages.
- Collision checks compare every pair of units, which suits up to a few
  hundred units.
