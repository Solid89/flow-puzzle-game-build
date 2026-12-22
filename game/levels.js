// Potion Works levels. Squares are numbered row by row from 0. "path" is the answer, in the direction it must be drawn.
// Checked by tools/check_levels.py - run it again after any change.
const LEVELS = [
  {"level": 1, "size": 5, "lines": [{"color": 1, "path": [24, 23, 22]}, {"color": 0, "path": [5, 0, 1, 2, 3, 4, 9, 14, 19]}, {"color": 3, "path": [10, 15, 20, 21]}, {"color": 2, "path": [7, 6, 11, 16, 17, 18]}, {"color": 4, "path": [8, 13, 12]}], "valves": []},
  {"level": 2, "size": 5, "lines": [{"color": 6, "path": [14, 9, 4, 3, 2, 1, 0, 5, 10, 15, 20]}, {"color": 3, "path": [19, 24, 23]}, {"color": 0, "path": [6, 7, 8, 13, 18, 17]}, {"color": 4, "path": [12, 11, 16, 21, 22]}], "valves": []},
  {"level": 3, "size": 5, "lines": [{"color": 0, "path": [19, 24, 23, 22, 21, 20]}, {"color": 2, "path": [3, 4, 9, 14]}, {"color": 3, "path": [15, 16, 17, 18, 13, 8, 7, 6]}, {"color": 1, "path": [2, 1, 0, 5, 10, 11, 12]}], "valves": [{"at": 7, "to": "left"}]},
  {"level": 4, "size": 5, "lines": [{"color": 3, "path": [2, 3, 4]}, {"color": 4, "path": [1, 0, 5, 10, 15, 20, 21]}, {"color": 1, "path": [12, 17, 22, 23, 24, 19, 14, 9]}, {"color": 0, "path": [16, 11, 6, 7, 8, 13, 18]}], "valves": [{"at": 17, "to": "down"}]},
  {"level": 5, "size": 5, "lines": [{"color": 5, "path": [4, 9, 14]}, {"color": 1, "path": [12, 17, 22, 21, 20, 15, 10, 5, 0, 1, 2, 3]}, {"color": 2, "path": [16, 11, 6, 7, 8, 13, 18]}, {"color": 6, "path": [19, 24, 23]}], "valves": [{"at": 1, "to": "right"}, {"at": 11, "to": "up"}]}
];
