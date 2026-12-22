# -*- coding: utf-8 -*-
"""Lancement de Labothapp Electric Scheme."""
import os
import subprocess
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QApplication, QMessageBox

import i18n
from i18n import tr

APP_NAME = "Labothapp Electric Scheme"


def excepthook(t, v, tb):
    """Une erreur inattendue s'affiche au lieu de fermer l'application."""
    msg = "".join(traceback.format_exception(t, v, tb))
    try:
        with open(os.path.join(HERE, "erreurs.log"), "a", encoding="utf-8") as f:
            f.write(msg + "\n")
    except OSError:
        pass
    QMessageBox.critical(None, tr("Erreur inattendue"), tr("{0}\n\nDétails enregistrés dans erreurs.log").format(v))


def main():
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setApplicationName(APP_NAME)
    i18n.set_language(i18n.saved_language())   # avant d'importer l'interface : ses textes sont traduits au chargement
    sys.excepthook = excepthook
    from gui import MainWindow
    w = MainWindow()
    w.show()
    if len(sys.argv) > 1 and os.path.exists(sys.argv[1]):
        w.open_project(sys.argv[1])
    code = app.exec_()
    if w.restart_args is not None:
        # changement de langue : relance, avec le projet enregistré s'il y en a un
        flags = getattr(subprocess, "DETACHED_PROCESS", 0) | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
        subprocess.Popen([sys.executable, os.path.abspath(__file__)] + w.restart_args, cwd=HERE, creationflags=flags)
    sys.exit(code)


if __name__ == "__main__":
    main()
