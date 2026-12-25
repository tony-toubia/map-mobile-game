# Primal Hunt

A third-person hunt for one player: four hunters against one monster that keeps evolving. Play either side; the AI plays everyone else. It runs in the browser on phones and desktops, with no build step and no asset files: every model, texture and sound is generated in code.

## Play

Serve the folder with any static web server and open it:

```bash
python3 -m http.server 8000
# then open http://localhost:8000
```

Opening `index.html` directly from disk also works in most browsers. To play on a phone, open `http://<your computer's IP>:8000` on the same Wi-Fi. WebGL 2 is required.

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
| `js/render/models.js` | Hunters, monsters, wildlife, and their procedural animation |
| `js/render/world.js` | Terrain, sky, water, forest, grass |
| `js/render/fx.js`, `js/render/post.js` | Particles and effects; bloom, light shafts, grading |
| `js/render/view.js` | Camera, quality levels, simulation-to-scene sync |
| `js/input.js`, `js/ui.js`, `js/audio.js`, `js/main.js` | Controls, HUD and menus, synthesised sound, app loop |

## Tools

```bash
node tools/simulate.js 14 normal   # AI-only matches: win rates, length, downs
node tools/check-abilities.js      # behaviour checks for the monster abilities
```

Balance lives in `js/abilities.js`, `js/characters.js` (`power` per monster) and `DAMAGE_SCALE` in `js/game.js`.
`tools/viewer.html?ids=cindermaw,assault&action=roar&t=0.5` poses any model.

Three.js r160 is bundled in `vendor/` under the MIT licence.
