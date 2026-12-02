# Copy everything in this file into PythonAnywhere's WSGI configuration file
# (Web tab -> "WSGI configuration file" link), replacing what's there.
# Change YOURNAME to the username of the PythonAnywhere account this runs on.

import sys

path = '/home/YOURNAME/DiceWebWorkaround'
if path not in sys.path:
    sys.path.insert(0, path)

from workaround import application  # noqa: E402,F401
