# Entry point of the downloadable program (PyInstaller): with no arguments it runs `pesserver host`.
import sys

if sys.platform == "win32" and not sys.flags.utf8_mode:
    sys.exit("This build is broken: UTF-8 mode is off (packaging/pes2021-server-windows.spec).")

from pesserver.__main__ import main

main()
