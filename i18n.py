# -*- coding: utf-8 -*-
"""Langue de l'interface : français (texte d'origine), anglais, espagnol.

Les textes du programme sont écrits en français et passent par tr() ; les traductions sont dans
translations.py, indexées par le texte français. Un texte sans traduction s'affiche tel quel.
La langue est choisie au démarrage (QSettings) ; en changer redémarre l'application.
"""
from PyQt5.QtCore import QSettings

LANGUAGES = [("fr", "Français"), ("en", "English"), ("es", "Español")]

_lang = "fr"
_table = {}


def settings():
    return QSettings("Labothapp", "Electric Scheme")


def saved_language():
    v = settings().value("language", "fr")
    return v if v in dict(LANGUAGES) else "fr"


def save_language(code):
    settings().setValue("language", code)


def set_language(code):
    global _lang, _table
    import translations
    _lang = code if code in dict(LANGUAGES) else "fr"
    _table = {"en": translations.EN, "es": translations.ES}.get(_lang, {})


def language():
    return _lang


def tr(text):
    """Texte traduit dans la langue choisie (le texte français s'il n'a pas de traduction)."""
    if not _table or not isinstance(text, str):
        return text
    return _table.get(text, text)
