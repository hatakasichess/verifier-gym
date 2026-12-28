# The tournament table is in the wrong order

`standings(players, games)` in `standings.py` makes the final table of a chess tournament. Players with equal
points are often in the wrong order. Make it follow these rules. They are simpler than the official ones.

`players` is a list of names. A game is `{"white": "Aida", "black": "Bek", "result": "1-0"}`. The result is `"1-0"`
(White won), `"0-1"` (Black won) or `"draw"`. A bye, a free round for a player without an opponent, is
`{"white": "Aida", "black": null, "result": "bye"}`. Two players meet at most once.

1. A win gives 2 points, a draw 1, a loss 0. A bye gives 2.
2. More points come first.
3. With equal points, the higher Buchholz score comes first. It is the sum of the points that a player's opponents
   have at the end of the tournament. A bye adds nothing.
4. If that is equal too, more wins come first. A bye is not a win.
5. Players who are equal in all three share a place and are listed by name. The next place is skipped: 1, 2, 2, 4.
6. Every player is in the table, also one without games.

The answer is a list of rows `[place, name, points, buchholz]`.

`examples.json` has a few tournaments with their tables. The tests are run with
`python -m unittest discover -s tests`.
