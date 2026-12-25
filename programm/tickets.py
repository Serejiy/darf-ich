"""Тикеты для IT. Это единственное, что программа вообще сохраняет."""
import json
import secrets
import sqlite3
from contextlib import closing
from datetime import datetime, timedelta
from pathlib import Path

from einstellungen import ORDNERNAME, TAGE

# Одна папка на всё: и программа, и тикеты. Её легко найти и удалить, и она не уходит в облако,
# как это бывает с «Документами» и рабочим столом.
ORDNER = Path.home() / ORDNERNAME
DATEI = ORDNER / "tickets.db"

# Без 0 и O, без 1 и I: такой номер легко продиктовать по телефону.
ZEICHEN = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"


def _oeffnen():
    ORDNER.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(DATEI, timeout=10)
    db.row_factory = sqlite3.Row
    try:
        db.execute("PRAGMA secure_delete = ON")       # удалённое затирается нулями, а не просто прячется
        db.execute("PRAGMA journal_mode = MEMORY")    # черновик удаления держать в памяти, не в файле рядом
        db.execute("""CREATE TABLE IF NOT EXISTS tickets (
            nummer TEXT PRIMARY KEY, erstellt TEXT NOT NULL, bereich TEXT NOT NULL, meldung TEXT NOT NULL,
            geprueft TEXT NOT NULL, grund TEXT NOT NULL, vorschlag TEXT NOT NULL, kontakt TEXT NOT NULL,
            erledigt INTEGER NOT NULL DEFAULT 0, kurz TEXT NOT NULL DEFAULT '', versand TEXT NOT NULL DEFAULT '')""")
        for spalte in {"kurz", "versand"} - {spalte["name"] for spalte in db.execute("PRAGMA table_info(tickets)")}:
            db.execute(f"ALTER TABLE tickets ADD COLUMN {spalte} TEXT NOT NULL DEFAULT ''")    # файл от прошлой версии
    except sqlite3.Error:
        db.close()                                    # иначе Windows не даст заменить испорченный файл
        raise
    return db


def aufraeumen():
    """Удалить всё, что старше срока. Вызывается при запуске и перед каждым показом."""
    grenze = (datetime.now() - timedelta(days=TAGE)).isoformat(timespec="seconds")
    with closing(_oeffnen()) as db, db:
        db.execute("DELETE FROM tickets WHERE erstellt < ?", (grenze,))


def vorbereiten():
    """При запуске: убрать просроченное. Если файл испорчен, начать с чистого."""
    try:
        aufraeumen()
    except sqlite3.OperationalError:            # занят или нет места: это не порча, ничего не удалять
        raise
    except sqlite3.DatabaseError:
        DATEI.unlink()
        aufraeumen()


def anlegen(bereich, meldung, geprueft, grund, vorschlag, kontakt, kurz="", versand=""):
    """Сохранить тикет и вернуть его номер.

    Номер случайный: по номерам подряд было бы видно, сколько раз просили о помощи.
    versand, дорога к телефону IT: neu (ещё не пробовали), wartet (нет сети), ja (отправлен) или пусто (не нужен).
    """
    jetzt = datetime.now().isoformat(timespec="seconds")
    with closing(_oeffnen()) as db, db:
        while True:
            nummer = "".join(secrets.choice(ZEICHEN) for _ in range(4))
            if not db.execute("SELECT 1 FROM tickets WHERE nummer = ?", (nummer,)).fetchone():
                break
        db.execute("INSERT INTO tickets (nummer, erstellt, bereich, meldung, geprueft, grund, vorschlag, kontakt, kurz, versand) "
                   "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                   (nummer, jetzt, bereich, meldung[:1000], json.dumps(list(geprueft), ensure_ascii=False),
                    grund, vorschlag, kontakt[:100], kurz[:200], versand))
    return nummer


def alle():
    """Все тикеты, новые сверху."""
    aufraeumen()
    with closing(_oeffnen()) as db:
        zeilen = db.execute("SELECT * FROM tickets ORDER BY erstellt DESC").fetchall()
    return [{**dict(z), "geprueft": json.loads(z["geprueft"]), "erledigt": bool(z["erledigt"])} for z in zeilen]


def wartende():
    """Что ещё должно попасть на телефон IT, старые сначала."""
    return [t for t in reversed(alle()) if t["versand"] in ("neu", "wartet") and not t["erledigt"]]


def versand_merken(nummer, wie):
    with closing(_oeffnen()) as db, db:
        db.execute("UPDATE tickets SET versand = ? WHERE nummer = ?", (wie, nummer))


def erledigen(nummer):
    with closing(_oeffnen()) as db, db:
        return db.execute("UPDATE tickets SET erledigt = 1 WHERE nummer = ?", (nummer,)).rowcount == 1


def loeschen(nummer):
    with closing(_oeffnen()) as db, db:
        return db.execute("DELETE FROM tickets WHERE nummer = ?", (nummer,)).rowcount == 1
