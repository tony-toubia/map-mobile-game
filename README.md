# Primal Hunt

A third-person hunt for one player: four hunters against one monster that keeps evolving. Play either side; the AI plays everyone else. It runs in the browser on phones and desktops, with no build step. The hunters, monsters and wildlife are Blender models; terrain, plants, effects and sound are generated in code.

## Play

Serve the folder with any static web server and open it:

```bash
python3 -m http.server 8000
# then open http://localhost:8000
```

Opening `index.html` directly from disk also works in most browsers, but they block model files there, so the characters fall back to simpler generated versions. To play on a phone, open `http://<your computer's IP>:8000` on the same Wi-Fi. WebGL 2 is required.

## Controls

| | Keyboard and mouse | Touch | Gamepad |
|---|---|---|---|
| Move | W A S D | Left thumb | Left stick |
| Look | Mouse | Drag on the right | Right stick |
| Attack | Left click | Large button | Right trigger |
| Abilities | 1–4, right click for the first | Round buttons | Bumpers, X, Y |
| Dodge / leap | Shift | Dodge | B |
| Jump / jetpack | Space | Jet | A |
| Monster: sneak, smell, evolve | C, Q, E | Buttons | Stick click, D-pad up, D-pad down |

Hold an area ability to preview where it lands, and release to use it.

## Rules

- **Hunters win** by killing the monster.
- **The monster wins** by downing all four hunters, destroying the power relay at stage 3, or lasting ten minutes.
- Hunters only know what the squad has seen: follow footprints, or wait for the periodic orbital scan.
- Downed hunters can be revived for 22 seconds, then return with the dropship.
- The monster eats to evolve and regrow armour. Evolving takes five seconds and leaves it exposed.
- When the monster evolves, both sides pick upgrades.

## Code

| Path | What it does |
|---|---|
| `js/game.js` | Match simulation. No DOM or rendering; announces everything through events |
| `js/ai.js`, `js/map.js`, `js/abilities.js`, `js/characters.js` | AI, seeded terrain, ability and character data |
| `js/render/sculpt.js` | Blends soft shapes into skinned creature meshes |
| `js/render/models.js` | Procedural animation, and simpler generated characters used when a model file cannot load |
| `js/render/baked.js` | Loads the Blender characters from `models/*.glb` |
| `js/render/world.js` | Terrain, sky, water, forest, grass |
| `js/render/fx.js`, `js/render/post.js` | Particles and effects; bloom, light shafts, grading |
| `js/render/view.js` | Camera, quality levels, simulation-to-scene sync |
| `js/input.js`, `js/ui.js`, `js/audio.js`, `js/main.js` | Controls, HUD and menus, synthesised sound, app loop |

## Character models

`models/*.glb` are built by scripts in `tools/blender/`: each body is sculpted from muscles, hunters get armour and weapons as separate hard parts, and the detail is baked into colour, normal and surface maps. Hunters and monsters have 18,000 to 30,000 triangles, animals 3,500 to 12,300. Full builds need about 9 GB of memory, so run one at a time.

```bash
pip install bpy scipy scikit-image        # Blender 5 as a Python module
python tools/blender/build_monsters.py                     # all four, several minutes
python tools/blender/build_hunters.py                      # the four hunters
python tools/blender/build_wildlife.py                     # the six animals
DRAFT=1 python tools/blender/build_monsters.py cragback    # quick, rough version
```

To use a hand-made model instead, replace the `.glb`. It needs one skinned mesh, the bone names and rest positions listed in the matching build script, a base colour map, a normal map, and one packed map (red occlusion, green roughness, blue glow) in the roughness and metallic slots.

## Tools

```bash
node tools/simulate.js 14 normal   # AI-only matches: win rates, length, downs
node tools/check-abilities.js      # behaviour checks for the monster abilities
```

Balance lives in `js/abilities.js`, `js/characters.js` (`power` per monster) and `DAMAGE_SCALE` in `js/game.js`.
`tools/viewer.html?ids=cindermaw,assault&action=roar&t=0.5` poses any model.

Three.js r160 is bundled in `vendor/` under the MIT licence.
