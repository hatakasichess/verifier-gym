# Water use is wrong when the meter rolls over

`usage(readings, digits)` in `meter.py` says how much water was used between the first and the last reading. Make it
follow these rules.

A reading is `{"day": 12, "value": 9990, "estimated": False}`. `digits` is the number of digits on the meter.

1. The use between two readings is the difference of their values.
2. After its highest value the meter goes on from 0. A meter with 4 digits goes from 9999 to 0. If a value is lower
   than the one before, the meter rolled over exactly once in between.
3. Ignore estimated readings completely. They are guesses.
4. The readings may come in any order. Use them in the order of their days.
5. If a day has several readings that are not estimated, only the one that comes last in the list counts.
6. With fewer than two readings to use, the answer is 0.

Example: 9990 on day 1 and 15 on day 2, with 4 digits, is a use of 25.

The tests are run with `python -m unittest discover -s tests`.
