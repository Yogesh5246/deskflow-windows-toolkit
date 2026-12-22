"""Start the DeskFlow desktop application."""

import sys

from PySide6.QtWidgets import QApplication

from deskflow.window import MainWindow


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("DeskFlow")
    app.setOrganizationName("DeskFlow")
    window = MainWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
