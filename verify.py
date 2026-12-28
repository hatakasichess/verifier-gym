"""Checks every verdict: python verify.py [task ...] [--seed N]"""

import sys

from verifier_gym.table import main

if __name__ == "__main__":
    sys.exit(main())
