# rts-project
Real time strategy live coding with Claude

A 2D real-time strategy game base written in Python with pygame-ce.
It currently covers unit selection and basic movement commands.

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
| `player_input.py` | Mouse and keyboard handling |
| `camera.py` | World/screen coordinate conversion |
| `renderer.py` | Drawing |

## What has been done

### Basic movement
- Single, box and additive unit selection
- Group movement in formation, facing the destination
- Destination queue and stop command
- Collision avoidance between units
- Scrollable map with a camera
- Fixed-timestep simulation, independent of the frame rate

## Known limitations

- There are no obstacles or pathfinding: units move in straight lines.
- Collision checks compare every pair of units, which suits up to a few
  hundred units.
