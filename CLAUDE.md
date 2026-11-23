# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

M151 Engine is a self-study Pygame prototype game engine (top-down tank shooter, Python 3.12). There is no build system, dependency file, test framework, or linter. The only dependency is `pygame`; Tiled `.tmj` maps are parsed by the project's own `TiledMap`. Everything is run directly with `python`.

The repo is mid-migration: the structure proven in `examples/simple_engine/` is being ported into the top-level packages. Expect some half-moved files and broken imports (see "Migration state").

## Running

Run from the repo root; entry points add the project root to `sys.path` themselves, so no install step is needed.

```bash
python game/official_main.py          # current "official" entry: Game + TiledPlayScene
python games/main.py                  # older prototype (Main class, Entity + Camera)
python games/main-with_enemy.py       # older prototypes, one per feature stage
python games/01_Spawner/main-with_spawner.py
python test/enemy_spawner_test.py     # ad-hoc script, not a unit test (paths are cwd-relative)

# Reference implementation, self-contained (own assets/config); run from its folder:
cd examples/simple_engine && python main.py          # WASD move, SPACE shoot, F1 hitboxes, ESC quit
cd examples/simple_engine && python main_tiled_demo.py
```

Headless check (no window): `SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy python3 -c '...'`.

## Architecture

Layering stated in README: **core** gives building blocks, **gameplay** defines rules, **games**/**game** run it.

- `core/` — reusable engine: `game.py` (`Game` owns window/clock/loop and delegates to the active `Scene`), `scene.py` (base class with `handle_event/update/draw`), `entities/` (`Entity` base + Player/Enemy/Missile/...), `camera/camera.py`, `systems/` (`EntityManager` groups entities by name, `CollisionSystem`, `ResourceLoader`, `TiledMap`, animation).
- `gameplay/` — game-specific rules built on core: `scenes/tiled_play_scene.py` (wires systems + entities into a playable scene), `spawner/` (JSON-driven enemy spawning), `level/`, `graphics/graphic_loader.py` (sprite-sheet cutting), `actions/`.
- `config/` — constants (`config.py` screen/FPS/title, `path_config.py` asset paths anchored on `PROJECT_ROOT`, `properties.py`, `analog_control_const.py` direction constants).
- `utils/` — `keyboard_controller.py`, `math_utils.py`, `characters_utils/`.
- `map_editor/` — standalone map editor script. `assets/maps/` holds Tiled `.tmj/.tsx` maps.
- `examples/` — learning prototypes. `examples/simple_engine/` is the canonical, runnable reference: same layout as above but with the engine package named `engine/` and its own `config/`, `data/`, `assets/`, plus PDF/HTML guides in `docs/`.

Key design rules from the code's own docs:
- **`Game` must call `pygame.display.set_mode()` before any `Scene` is constructed** (image `.convert()` needs a display). Hence `game = Game(); game.run(Scene())` — never `Game(Scene())`.
- Entities own world coordinates only and know nothing about the camera; drawing receives screen coordinates (`screen = world - camera`). Update the player first, then the camera, then draw.
- Movement is delta-time based (`dt` in seconds from `clock.tick(FPS)/1000`). Diagonal input is normalized.
- Scenes are swapped by changing which `Scene` the `Game` is driving; spawn positions come from JSON or a Tiled `.tmj` object layer, and systems don't care which.

## Migration state (gotchas)

- Mapping from simple_engine to the main repo: `engine.X` → `core.systems.X` (or `core.camera.camera`, `core.entities.*`, `core.game`, `core.scene`, `core.input`). `from . import config` in old engine code must become `from config import config`.
- `core/resource_loader.py` and `core/systems/resource_loader.py` are two diverging copies; `gameplay/scenes/tiled_play_scene.py` imports the `core.systems` one. Prefer `core.systems`.
- `core/systems/__init__.py` contains a pasted chat transcript rather than code; don't treat it as documentation.
- `config/path_config.py` paths (`MAP_IMAGE`, `CHAR_SHEET`, `SPAWNER_PATH`) point at `assets/` and `examples/enemies_spawner/`; `config/config.py` is the simple_engine-style config. Check which one a module imports before editing paths.
- Committed `__pycache__/` files exist at the repo root, in `examples/`, and in `gameplay/` despite `.gitignore`.
- `pyrightconfig.json` only adds `examples/Judgement_Of_Day` to extra paths.
