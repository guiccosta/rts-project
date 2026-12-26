# rts-project
Real time strategy live coding with Claude

A 2D real-time strategy game base written in Python with pygame-ce.
It currently covers unit selection, movement commands, obstacles,
pathfinding, terrain heights and basic combat.

## Getting started

```
pip install -r requirements.txt
python main.py
```

If the original `pygame` package is installed, run `pip uninstall pygame`
first, as it conflicts with `pygame-ce`.

## Controls

| Action | Input |
|---|---|
| Select a unit | Left click |
| Select a group | Left click and drag |
| Add to selection | Shift + left click or drag |
| Remove a unit from selection | Shift + left click on it |
| Move in formation | Right click |
| Attack an enemy | Right click on it |
| Queue a destination | Shift + right click |
| Stop | S |
| Move the camera | Arrow keys |

## Project structure

| File | Responsibility |
|---|---|
| `main.py` | Entry point and game loop |
| `config.py` | Game settings (speeds, sizes, colors) |
| `world.py` | Game state, simulation and unit collision |
| `unit.py` | Unit state and movement |
| `unit_types.py` | Unit types and their attributes |
| `combat.py` | Targeting, chasing, attacks and deaths |
| `commands.py` | Group orders (move, attack, stop) |
| `terrain.py` | Terrain heights and cliffs |
| `pathfinding.py` | Navigation grid and A* pathfinding |
| `player_input.py` | Mouse and keyboard handling |
| `camera.py` | World/screen coordinate conversion |
| `renderer.py` | Drawing |

## What has been done

### Basic movement
- Single, box and additive unit selection
- Group movement in formation
- Destination queue and stop command
- Collision avoidance between units
- Scrollable map with a camera
- Fixed-timestep simulation, independent of the frame rate

### Obstacles and pathfinding
- Rectangular obstacles, defined in `main.py`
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
- Two unit types, defined in `unit_types.py`: ranged and melee
  (melee units use a darker shade of the team color)
- Attack command: the group moves in blocks and attacks once in range
- Units without orders engage nearby enemies, help neighboring allies and
  return to their position afterwards
- Fighting units hold their ground when pushed by others
- Obstacles block shots

### Terrain heights
- Rectangular areas with three height levels above the ground, defined in
  `main.py`; higher areas are darker
- Units move between areas at most one level apart; other edges are cliffs,
  drawn with a dark line, and pathfinding goes around them
- Ranged attacks have a 25% chance to miss per level the target is above
- Melee attacks reach targets at most one level above or below

## Known limitations

- Terrain does not block shots or sight.
- Enemies only defend: they never start an attack on their own.
- There is no victory or defeat screen.
- Attacks cannot be queued with Shift.
- Obstacles are static: the navigation grid is built once at startup.
- A block follows one route, so large blocks may queue in narrow passages.
- Collision checks compare every pair of units, which suits up to a few
  hundred units.
