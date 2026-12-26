# rts-project
Real time strategy live coding with Claude

A 2D real-time strategy game base written in Python with pygame-ce.
It currently covers unit selection, movement commands, obstacles and
pathfinding.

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
| `commands.py` | Group orders (move, stop) |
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

## Known limitations

- Obstacles are static: the navigation grid is built once at startup.
- A block follows one route, so large blocks may queue in narrow passages.
- Collision checks compare every pair of units, which suits up to a few
  hundred units.
