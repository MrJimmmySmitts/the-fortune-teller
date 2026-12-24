r"""Names vulture thinks unused, each checked by hand: what calls them, it can't see.

arcadekit calls a game's hooks (``update``, ``pressed``, ``grabbed``); arcadeshell's screens call the keeper's host methods.
"""

_.player  # unused method (src\fortuneteller\keeper.py): arcadeshell's screens call it
_.remember_variant  # unused method (src\fortuneteller\keeper.py): arcadeshell's screens call it
_.finished  # unused method (src\fortuneteller\keeper.py): arcadeshell's screens call it
_.prize_earned  # unused method (src\fortuneteller\keeper.py): arcadeshell's screens call it
_.say  # unused method (src\fortuneteller\keeper.py): arcadeshell's screens call it
_.aimed  # unused method (src\fortuneteller\reading.py): arcadekit calls it
_.update  # unused method (src\fortuneteller\reading.py): arcadekit calls it each step
_.pressed  # unused method (src\fortuneteller\reading.py): arcadekit calls it
_.pointed  # unused method (src\fortuneteller\reading.py): arcadekit calls it
_.grabbed  # unused method (src\fortuneteller\reading.py): arcadekit calls it
_.dropped  # unused method (src\fortuneteller\reading.py): arcadekit calls it
