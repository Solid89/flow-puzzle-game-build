# Plan and decisions so far

Adds to DESIGN.md; where the two differ, this file is newer.

## Decided by the owner
- 100 levels per world (replaces the 20 suggested in DESIGN.md), hard enough that hints are worth using.
- Only Potion Works is open at first. Finishing every level of a world opens the next one, which sits to its right.
  Levels climb upwards in every world, as they do in Potion Works.
- Losing a star is animated when it happens, and again on the win page, where lost stars fall off.
- After a win the map shows the potion flowing to the next level and then waits: the player taps the number to go in.
- Entering a level always starts it clean, with no lines drawn; half-played boards are not kept. Hints already spent on it stay spent until it is won.
- A hint shows one colour's way faintly for about 2.5 seconds; it never draws for the player. It costs a star.
- Every world has its own frame, sign, buttons, lock and sky, made of the materials in DESIGN.md (`THEME` and `dress` in tools/render_game_art.py). Wood belongs to Potion Works only.
- Every stroke counts as a move.
- Taking too long costs one star: 1 minute on 5x5, 2 on 6x6, 3 on 7x7, 5 on 8x8, 7 on 9x9, 10 on 10x10 (`LIMIT`). Undo does not give it back, restarting does.
- The green button on the map is a play symbol, without words.
- A daily gift: a card of seven days (`DAILY`); missing a day starts the card again. New players get the first one on day two.
- Plants wilt after 4 days without water; one drop revives them. They never die.
- Ten worms, each different, pop up in the garden; tap to meet them. At most one new worm a day.
- The shop sells hints, water, ornaments and borders. One prize a week (`WEEKLY`) can only be won, with 12 new stars, and comes round again after five weeks.
- A collectible every 5 levels: the potion shelf, 20 bottles in Potion Works, with a gold star for all 15 stars.
  Each world is to have its own set.
- The main page gets a garden to collect and grow: seeds to plant, water to grow them, and later the power to change
  the season and day/night.
- Arrows (one-way valves) made boards easier: a line may start from either dot, so an arrow only gives a straight stretch away.
  Levels 1-20 have none; from 21 to 90 every third level has a single one, and difficulty is measured with the arrow's help counted.
- Levels earn money, spent on items to use in the game.

## Built
- Potion Works, all 100 levels: 1 on 5x5 (a lesson), 2-4 on 6x6, 5-14 on 7x7, 15-35 on 8x8, 36-90 on 9x9, 91-100 on 10x10.
- The Potion Garden, left of the map: 12 beds, 11 seeds plus a rare one at level 100. Rewards are kept scarce: about one level
  in three (levels ending 3 water, 7 a seed, 0 coins or a chest). What was won is worked out from the finished levels, not stored.
- Music and sound effects (game/sound.js), made in code and composed as it plays, each with its own switch: calm and natural,
  never grating or childish. All in D major pentatonic, so effects fit the music.
- Star animations, the level map, and a locked page for every world not yet open.
- Seasons and night for the garden (`SKIES`), opened by the stars of all worlds together: night and real time 15, autumn 40,
  winter 80, spring 130. Summer daytime is the start.
- Tiny Railway, all 100 levels, laid out by size like Potion Works. Its rule is the bridge: one line goes straight over it left-right,
  another straight under it up-down, both must be used, and lines cannot turn on it. 1 to 4 bridges a level (tools/gen_bridges.cpp).
  Painted wooden lines, oak and grass, 20 train cars to collect, and its own garden with 12 new plants. Water and coins are shared.
- Prism Caves, all 100 levels, laid out by size like the others. Its rule is color mixing: three lines end at a crystal, two colors
  and the color they make. The mixed dot wears a ring in its two colors (red+yellow orange, red+blue purple, yellow+blue green,
  blue+green teal, red+purple pink). 30 levels have two crystals, and which is which is for the player to find out; none of the
  10x10 boards do. Made with tools/gen_prisms.cpp. Cut-crystal lines that glow, purple rock, 20 gems, a garden with 12 plants.
- Worlds 4 to 10, 100 levels each, laid out by size like the others, each with its own line, frame, collection of 20, garden with
  12 plants and its own ground (autumn, winter and spring look the same everywhere):
  - Frost Lake: ice. A line goes straight across it. Left on ice, it slides on to the next free square.
  - Star Portals: a line that enters a portal comes out of its twin. Carrying on from there is still the same move.
  - Lantern Garden: a gate opens only for the line that has passed its lantern.
  - Sky Islands: every line picks up exactly one star.
  - Ember Forge: a boulder is pushed from behind into the pit in front of it; only then can the pit be crossed.
    When the line leaves the boulder it rolls back, and a line over the pit is cut there.
  - Coral Current: two squares of running water carry a line along, never against the flow.
  - Gear City: tap a gear to turn it (free, not a move); a line follows its track. Gears start turned the wrong way.
  Their text and names are in game/worlds.js, levels in game/levels4.js to levels10.js. Made with tools/gen_worlds.cpp, checked by
  tools/check_worlds.py, pictures from tools/render_worlds.py, played by tools/play_worlds.js. Every board needs its special squares:
  without them it would have more than one answer (portals, which cannot be left out, excepted).
- The pictures of worlds 4 to 10 are drawn into pieces/ and bundled into game/packs/ (tools/pack_art.py), one file a world, fetched when
  the world comes near: the page that shows the game may hold 512 files at most, and the game starts faster.
- Only the map on screen and its neighbours are kept in memory, and worlds 2 to 10 share three drawing surfaces, for the sake of phones.
- `SETS` in game/game.js lists the playable worlds. Pictures of world N are named name-N (render with W=N).
- iPhones paint a layer with mix-blend-mode as a solid sheet over the garden: use plain see-through layers.

## The new look
- Approved from the trial in trial/: pictures rendered in 3D with Blender (glass tubes, walnut, brass, ivory letters in Paytone One), on a
  dark table. No words under the buttons, no running count under the board (short messages show over the progress tube only when
  something happens), large time and moves, stars well inside their plaque.
- Done: Potion Works' board, buttons, panels, map, garden, plants, bottles and gifts (tools/look/nature.py), ornaments, bed borders and worms
  (tools/look/figures.py). Tiny Railway likewise: a model railway in red enamel, brass, turf and gravel, with painted track,
  signal lamps, plank bridges and an engine at the head of each line (tools/look/rail.py board and map, yard.py garden and train cars).
  Prism Caves: hewn violet rock and silver, veins of cut crystal, faceted dots, and prisms that take on the mixed colour (tools/look/caves.py
  board and map, grotto.py garden and gems; kit.py holds the pictures every world needs, for the next ones to reuse).
  Next: the other worlds one at a time, each in its own materials, starting with world 4.
- Pieces: tools/look/render.py JOB SAMPLES (needs `pip install bpy pillow numpy`, about 25 minutes for all), then tools/look/build.py.
  Tiny Railway: `rail.py JOB SAMPLES`, then build_rail.py; Prism Caves: caves.py, then build_caves.py. Run them from tools/look.
  The boards are drawn by game/glass.js, square by square. The rules for this look are the `.made` lines in game/index.html; `solid(w)` in
  game/game.js says which worlds have it. Colours come out of Blender lighter than given, so choose them darker.

## Before release
- Remove the "Try it early (for testing)" button (`.peek`, `save.peek`): it opens every built world at once.

## Next
- Play-test the difficulty of worlds 2 to 10 on a real phone.
- The game's own name.
