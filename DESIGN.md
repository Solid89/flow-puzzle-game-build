# Flow puzzle - design notes (working title, no final name yet)

## Rules (decided by me)
- Connect each pair of matching dots. No letters on dots. No colour-blind option needed.
- Every square must be filled.
- No line folds back beside itself or staircases just to fill squares.
- The challenge: colours go around each other so the answer is not obvious.
- Boards grow (5x5, 6x6, 7x7...) and difficulty grows with them.

## Worlds (mechanic / board / line look)
1 Potion Works - one-way valves - dark wood + slate - bubbling liquid tubes
2 Tiny Railway - bridges - oak + grass - painted wood
3 Prism Caves - colour mixing - rock - faceted crystal
4 Frost Lake - sliding ice - cracked ice - candy-cane frost
5 Star Portals - portals - brushed steel - neon
6 Lantern Garden - switches and gates - stone + moss - twisted rope
7 Sky Islands - star stops - felt - knitted yarn
8 Ember Forge - pushable boulders - iron + lava rock - molten metal
9 Coral Current - water currents - sand - glossy jelly
10 Gear City - rotating tiles - brass + steel - ribbed hoses

## Proposed, not yet confirmed by me
- 20 levels per world (5 teach, 10 practise, 5 mix earlier mechanics).
- Stars by moves (one move = drawing one line): 3 = one per colour, 2 = up to 3 extra, 1 = more. Timer records best time only.
- Hints reveal one colour; 3 available.
- Later screens: level-complete celebration, world map, pause menu.

## State of the work
- art/ holds still pictures only. Nothing is playable yet.
- World mechanics are not drawn on the textured boards and have no tested levels. Each needs its own solver rules.
- Only two verified puzzles exist (levels.json, 6x6 and 7x7; cells numbered row by row from 0). Potion Works 5x5 levels still need generating.
- Screen pictures show sample numbers.

## Code
- lv.py: generator + solver (unique solution, full board, no padding). make(size, colours, seconds).
- draw.py: makes puzzle/answer pictures and writes levels.json.
- tex/: Python renderer for the textures (numpy, opencv, scipy, pillow, DejaVu fonts). Run from the root: python3 tex/worlds.py, python3 tex/screens.py.
- The renderer is offline. In the game, board/tile/dot art can be pre-rendered images, but lines must be drawn live with the same look.
