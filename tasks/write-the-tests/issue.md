# The parcel prices have no tests

Write tests for `price(grams, express)` in `parcel.py`. The function is correct; do not change it. Put the tests into
`tests/test_parcel.py`, with `unittest`. They must pass for every function that follows these rules, and fail for
one that breaks any of them.

1. The weight is a whole number of grams.
2. Up to 500 grams cost 300, up to 2000 grams cost 500, up to 10000 grams cost 900. Each limit belongs to the
   cheaper price: 500 grams cost 300, 501 grams cost 500.
3. Express adds half of the price: 450, 750 and 1350.
4. A weight of 0 or less, or of more than 10000 grams, raises a `ValueError`. The text of the error is not part of
   the rules.

The tests are run with `python -m unittest discover -s tests`. They must finish
within 10 seconds. Only `tests/test_parcel.py` is handed in.
