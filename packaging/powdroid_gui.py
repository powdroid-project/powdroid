# Entry point of the PowDroid application built by PyInstaller (see powdroid.spec): starts the GUI.
import sys

from powdroid.__main__ import gui_main

if __name__ == "__main__":
    sys.exit(gui_main())
