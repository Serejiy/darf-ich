"""Язык окна. Бот думает и пишет тикеты по-немецки, а человеку показывает его язык.

T("Hallo {name}", name="Ada") это немецкое предложение, которое помнит, из чего
собрано. Перевод подставляется в последний момент, при показе. Поэтому после
смены языка сразу переключается и весь прошлый разговор.
"""
import contextlib
import ctypes
import re

from tickets import ORDNER
from uebersetzungen import SPRACHEN, TEXTE

DATEI = ORDNER / "sprache.txt"
REIHE = [kuerzel for kuerzel in SPRACHEN if kuerzel != "de"]     # в этом порядке стоят переводы в TEXTE
_jetzt = None


class T(str):
    """Предложение бота. Как обычный текст оно немецкое: таким его получает IT."""

    def __new__(cls, muster, **werte):
        satz = super().__new__(cls, muster.format(**werte) if werte else muster)
        satz.muster, satz.werte = muster, werte
        return satz

    def auf(self, sprache):
        muster = self.muster
        if sprache in REIHE and muster in TEXTE:
            muster = TEXTE[muster][REIHE.index(sprache)]
        return muster.format(**{name: zeigen(wert, sprache) for name, wert in self.werte.items()}) if self.werte else muster


def zeigen(text, sprache=None):
    """Как показать это человеку. Его собственные слова остаются как есть."""
    return text.auf(sprache or jetzt()) if isinstance(text, T) else text


def jetzt():
    """Язык, который человек выбрал. Ещё не выбирал: язык самой Windows. Не знаем такого: немецкий."""
    global _jetzt
    if _jetzt is None:
        try:
            _jetzt = DATEI.read_text(encoding="ascii").strip()
        except (OSError, ValueError):
            _jetzt = ""
        if _jetzt not in SPRACHEN:
            _jetzt = _von_windows()
    return _jetzt


def merken(sprache):
    """Запомнить выбор. Кроме тикетов это единственное, что бот сохраняет."""
    global _jetzt
    if sprache not in SPRACHEN:
        raise ValueError(sprache)
    _jetzt = sprache
    with contextlib.suppress(OSError):               # не записалось: до закрытия окна выбор всё равно действует
        ORDNER.mkdir(parents=True, exist_ok=True)
        DATEI.write_text(sprache, encoding="ascii")


HAEUFIG = {
    "de": set("der die das den dem und ist nicht ich mein meine geht kein keine bitte ein eine es mir auf wie was warum kannst du "
              "hab habe nix mit seite drucker immer noch wieder".split()),
    "en": set("the is my not and it can please doesn to you what why how this won don i m t with page printer still again".split()),
}


def sprache_von(text):
    """На каком языке пишет человек? Меняем язык, только если он пишет другими буквами, чем в окне.

    Немецкий на английский сам не меняется: в немецкой жалобе часто цитируют английскую ошибку.
    """
    text, kyrillisch = text.lower(), jetzt() in ("uk", "ru")
    if re.search("[а-яёіїєґ]", text):
        if re.search("[іїєґ]", text):
            return "uk"
        return "ru" if re.search("[ыэъё]", text) or not kyrillisch else None      # неясно, какой из двух: оставить
    treffer = {sprache: len(set(re.findall(r"[a-zäöüß]+", text)) & worte) for sprache, worte in HAEUFIG.items()}
    beste = max(treffer, key=treffer.get)
    return beste if kyrillisch and treffer[beste] >= 2 else None


def _von_windows():
    try:
        nummer = ctypes.WinDLL("kernel32").GetUserDefaultUILanguage() & 0x3FF
    except (AttributeError, OSError):
        return "de"
    return {0x07: "de", 0x09: "en", 0x22: "uk", 0x19: "ru"}.get(nummer, "de")
