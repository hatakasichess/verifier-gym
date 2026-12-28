# Transfers are charged wrongly

`total_fare(rides)` in `fare.py` adds up what a passenger pays with a city card. Passengers complain that some
trips are too cheap or too expensive. Make it follow these rules.

A ride is `{"line": "A", "minute": 35}`: the line, and the minute when the passenger boarded. Minutes only
grow; they do not start again at midnight.

1. A full-price ride costs 2000 and opens a transfer window of 60 minutes, counted from the minute of that ride.
   A ride exactly 60 minutes later is still inside.
2. A ride inside the window is a transfer and costs 800.
3. A window allows two transfers. The next ride costs the full price, even inside the window.
4. A ride on the same line as the ride just before it is never a transfer. It costs the full price.
5. Every full-price ride opens a new window, and the old one ends.
6. The rides may come in any order. They are charged in the order of their minutes. No two rides have the same
   minute.

Example: A at 0, B at 40, C at 80 costs 2000 + 800 + 2000 = 4800. C is 80 minutes after A, so it is outside
the window.

The answer is an integer. The tests are run with `python -m unittest discover -s tests`.
