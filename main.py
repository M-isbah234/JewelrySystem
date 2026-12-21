"""
main.py
-------
Application entry point. Run this file to start the app.

Usage:
    python main.py

On Windows, create a shortcut to this file for easy launching.
For distribution, use PyInstaller:
    pyinstaller --onefile main.py

This will create a single .exe that can be given to your client.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PyQt6.QtWidgets import QApplication
from database.db_manager import init_database
from ui.main_window import MainWindow
from utils.theme import STYLESHEET


def main():
    # Initialize database (creates tables if they don't exist)
    init_database()

    # Create the PyQt app
    app = QApplication(sys.argv)

    # Apply the stylesheet (our professional theme)
    app.setStyleSheet(STYLESHEET)

    # Create and show the main window
    window = MainWindow()
    window.show()

    # Run the event loop
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
