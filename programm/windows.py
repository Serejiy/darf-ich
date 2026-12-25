"""Всё, что бот узнаёт у Windows и меняет в ней, проходит только через этот файл.

Здесь нет ни одной команды для командной строки. Бот вызывает только эти
функции, и каждая делает ровно одно дело. Прав администратора им не нужно.
"""
import ctypes
import fnmatch
import os
import re
import time
import winreg
from ctypes import wintypes as w
from typing import NamedTuple, Optional

import psutil


def _bibliothek(name):
    """Взять библиотеку только из системной папки: подложенный рядом файл не подойдёт."""
    return ctypes.WinDLL(name, use_last_error=True, winmode=0x800)


wininet, winhttp = _bibliothek("wininet.dll"), _bibliothek("winhttp.dll")
user32, kernel32 = _bibliothek("user32.dll"), _bibliothek("kernel32.dll")


# ---------------------------------------------------------------- Umweg (Proxy)

class Umweg(NamedTuple):
    """Настройка Windows «через кого ходить в интернет»."""
    skript: Optional[str]     # адрес файла с правилами (PAC)
    server: Optional[str]     # или один сервер для всего
    ausnahmen: Optional[str]  # что открывать напрямую
    automatisch: bool         # искать настройки в сети самому


class _Wert(ctypes.Union):
    _fields_ = [("zahl", w.DWORD), ("text", w.LPWSTR), ("zeiger", ctypes.c_void_p), ("zeit", w.FILETIME)]


class _Option(ctypes.Structure):
    _fields_ = [("art", w.DWORD), ("wert", _Wert)]


class _Optionen(ctypes.Structure):
    _fields_ = [("groesse", w.DWORD), ("verbindung", w.LPWSTR), ("anzahl", w.DWORD),
                ("fehler", w.DWORD), ("liste", ctypes.POINTER(_Option))]


class _Gelesen(ctypes.Structure):
    _fields_ = [("automatisch", w.BOOL), ("skript", ctypes.c_void_p),
                ("server", ctypes.c_void_p), ("ausnahmen", ctypes.c_void_p)]


class _Suche(ctypes.Structure):
    _fields_ = [("schalter", w.DWORD), ("erkennung", w.DWORD), ("skript", w.LPCWSTR),
                ("reserve1", ctypes.c_void_p), ("reserve2", w.DWORD), ("anmelden", w.BOOL)]


class _Ergebnis(ctypes.Structure):
    _fields_ = [("zugang", w.DWORD), ("server", ctypes.c_void_p), ("ausnahmen", ctypes.c_void_p)]


wininet.InternetSetOptionW.argtypes = [ctypes.c_void_p, w.DWORD, ctypes.c_void_p, w.DWORD]
wininet.InternetQueryOptionW.argtypes = [ctypes.c_void_p, w.DWORD, ctypes.c_void_p, ctypes.POINTER(w.DWORD)]
winhttp.WinHttpGetIEProxyConfigForCurrentUser.argtypes = [ctypes.POINTER(_Gelesen)]
winhttp.WinHttpOpen.argtypes = [w.LPCWSTR, w.DWORD, w.LPCWSTR, w.LPCWSTR, w.DWORD]
winhttp.WinHttpOpen.restype = ctypes.c_void_p
winhttp.WinHttpSetTimeouts.argtypes = [ctypes.c_void_p] + [ctypes.c_int] * 4
winhttp.WinHttpCloseHandle.argtypes = [ctypes.c_void_p]
winhttp.WinHttpGetProxyForUrl.argtypes = [ctypes.c_void_p, w.LPCWSTR,
                                          ctypes.POINTER(_Suche), ctypes.POINTER(_Ergebnis)]
kernel32.GlobalFree.argtypes = [ctypes.c_void_p]
kernel32.GlobalFree.restype = ctypes.c_void_p


def _text(zeiger):
    """Забрать строку, которую выделила Windows, и освободить её память."""
    if not zeiger:
        return None
    text = ctypes.wstring_at(zeiger)
    kernel32.GlobalFree(zeiger)
    return text or None


def umweg_lesen():
    """Прочитать настройку той же функцией, какой её читают Chrome и Edge."""
    g = _Gelesen()
    if not winhttp.WinHttpGetIEProxyConfigForCurrentUser(ctypes.byref(g)):
        raise ctypes.WinError(ctypes.get_last_error())
    skript, server, ausnahmen = _text(g.skript), _text(g.server), _text(g.ausnahmen)
    return Umweg(skript, server, ausnahmen if server else None, bool(g.automatisch))


def umweg_schreiben(umweg):
    """Записать настройку официальной функцией Windows.

    Просто поправить реестр нельзя: Windows хранит настройку ещё и в другом
    месте и при обновлении вернёт старое.
    """
    schalter = 1                                     # можно напрямую
    schalter |= 2 if umweg.server else 0             # через сервер
    schalter |= 4 if umweg.skript else 0             # по файлу с правилами
    schalter |= 8 if umweg.automatisch else 0        # искать самому
    texte = [(4, umweg.skript or "")]
    if umweg.server:                                 # выключенный сервер остаётся записанным, как в «Параметрах»
        texte += [(2, umweg.server), (3, umweg.ausnahmen or "")]
    liste = (_Option * (1 + len(texte)))()
    liste[0].art, liste[0].wert.zahl = 1, schalter
    for eintrag, (art, text) in zip(liste[1:], texte):
        eintrag.art, eintrag.wert.text = art, text
    optionen = _Optionen(ctypes.sizeof(_Optionen), None, len(liste), 0, liste)
    if not wininet.InternetSetOptionW(None, 75, ctypes.byref(optionen), ctypes.sizeof(optionen)):
        raise ctypes.WinError(ctypes.get_last_error())
    wininet.InternetSetOptionW(None, 39, None, 0)    # сообщить программам: настройка изменилась
    wininet.InternetSetOptionW(None, 37, None, 0)    # и попросить перечитать её


def umweg_aenderbar():
    """Мы меняем настройку обычной сети. Если сейчас действует другая, например от VPN, трогать нечего."""
    liste = (_Option * 4)()
    for eintrag, art in zip(liste, (1, 2, 3, 4)):
        eintrag.art = art
    optionen = _Optionen(ctypes.sizeof(_Optionen), None, 4, 0, liste)
    groesse = w.DWORD(ctypes.sizeof(optionen))
    if not wininet.InternetQueryOptionW(None, 75, ctypes.byref(optionen), ctypes.byref(groesse)):
        return True                                  # спросить не вышло: после записи всё равно сверяем
    schalter = liste[0].wert.zahl
    server, _, skript = [_text(eintrag.wert.zeiger) for eintrag in liste[1:]]
    jetzt = umweg_lesen()
    return (jetzt.skript, jetzt.server) == (skript if schalter & 4 else None, server if schalter & 2 else None)


def umweg_fuer(adresse, umweg):
    """Через какой Proxy Windows отправит эту страницу? None значит напрямую."""
    if umweg.skript:
        gefunden, server = _skript_fragen(adresse, umweg.skript)
        if gefunden:
            return server
    if umweg.server and not _ist_ausnahme(adresse, umweg.ausnahmen):
        for teil in re.split(r"[;\s]+", umweg.server.strip()):    # "http=a:80;https=b:81" или просто "a:80"
            name, _, wert = teil.rpartition("=")
            if name.lower() in ("", "https"):
                return wert
    return None


def _skript_fragen(adresse, skript):
    """Файл с правилами читает и выполняет сама Windows, не мы."""
    sitzung = winhttp.WinHttpOpen("Darf ich", 1, None, None, 0)
    if not sitzung:
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        winhttp.WinHttpSetTimeouts(sitzung, 4000, 4000, 4000, 4000)
        suche = _Suche(2, 0, skript, None, 0, False)
        ergebnis = _Ergebnis()
        if not winhttp.WinHttpGetProxyForUrl(sitzung, f"https://{adresse}/",
                                             ctypes.byref(suche), ctypes.byref(ergebnis)):
            return False, None                       # файл не загрузился: браузер пойдёт дальше без него
        _text(ergebnis.ausnahmen)
        return True, _text(ergebnis.server)
    finally:
        winhttp.WinHttpCloseHandle(sitzung)


def _ist_ausnahme(adresse, ausnahmen):
    for muster in (ausnahmen or "").replace(";", " ").split():
        if muster == "<local>" and "." not in adresse:
            return True
        if fnmatch.fnmatch(adresse.lower(), muster.lower()):
            return True
    return False


def umweg_vorgegeben():
    """Закрепил ли работодатель эту настройку? Тогда бот её не меняет."""
    regeln = r"Software\Policies"
    for wurzel in (winreg.HKEY_LOCAL_MACHINE, winreg.HKEY_CURRENT_USER):
        netz = rf"{regeln}\Microsoft\Windows\CurrentVersion\Internet Settings"
        if _wert(wurzel, netz, "ProxySettingsPerUser") == 0:
            return True
        if any(_wert(wurzel, netz, n) for n in ("AutoConfigURL", "ProxyServer", "ProxyEnable")):
            return True
        # «Человеку нельзя менять Proxy». Что нельзя человеку, нельзя и боту.
        sperre = rf"{regeln}\Microsoft\Internet Explorer\Control Panel"
        if any(_wert(wurzel, sperre, n) for n in ("Proxy", "Autoconfig")):
            return True
        for browser in (r"Microsoft\Edge", r"Google\Chrome"):
            if any(_wert(wurzel, rf"{regeln}\{browser}", n) is not None
                   for n in ("ProxySettings", "ProxyMode", "ProxyServer", "ProxyPacUrl")):
                return True
    return False


def _wert(wurzel, pfad, name):
    try:
        with winreg.OpenKey(wurzel, pfad) as schluessel:
            return winreg.QueryValueEx(schluessel, name)[0]
    except OSError:
        return None


# ------------------------------------------------------------------ Druckdienst

def druckdienst_laeuft():
    """True, False или None, если такой службы на компьютере нет."""
    try:
        return psutil.win_service_get("Spooler").status() == "running"
    except (psutil.Error, OSError):
        return None


# ------------------------------------------------------------------- Programme

class Programm(NamedTuple):
    name: str         # имя без .exe
    prozent: int      # сколько процессора берёт
    prozesse: tuple   # его процессы
    meins: bool       # запущено этим человеком, а не системой


# Наши собственные программы: их нагрузку не считаем, это работает сам бот.
EIGENE = {"ollama", "ollama app", "llama-server"}

# Эти программы бот не предлагает закрыть никогда.
NIE_SCHLIESSEN = {
    # сама Windows и защита
    "system", "registry", "explorer", "dwm", "csrss", "smss", "wininit", "winlogon", "services",
    "lsass", "svchost", "sihost", "ctfmon", "taskhostw", "taskmgr", "runtimebroker", "shellhost",
    "shellexperiencehost", "startmenuexperiencehost", "searchhost", "textinputhost", "conhost",
    "windowsterminal", "openconsole", "applicationframehost", "msmpeng", "nissrv", "securityhealthsystray",
    # в браузере или в звонке человек, возможно, прямо сейчас разговаривает
    "msedge", "msedgewebview2", "chrome", "firefox", "brave", "opera", "vivaldi",
    "ms-teams", "teams", "zoom", "cpthost", "webex", "ciscocollabhost", "webexhost", "skype", "lync",
    "discord", "slack", "signal", "whatsapp", "telegram", "obs64",
    # удалённая помощь и удалённая работа
    "teamviewer", "anydesk", "quickassist", "mstsc", "msrdc", "vmware-view", "wfica32",
    # программы, без которых незрячий или слабовидящий человек останется без компьютера
    "narrator", "magnify", "osk", "nvda", "jfw", "zoomtext",
    # за этими именами прячутся совсем другие программы, человек не поймёт, что закрывает
    "python", "pythonw", "java", "javaw", "node", "cmd", "powershell", "pwsh", "wscript", "cscript",
}


def programme_messen(sekunden=2.5):
    """Самые прожорливые программы сверху и общая нагрузка, всё в процентах."""
    eigene = _eigene_prozesse()
    vorher = {}
    psutil.process_iter.cache_clear()                # иначе новый процесс может получить имя старого
    for prozess in psutil.process_iter():
        try:
            if prozess.pid != 0:                     # номер 0 в Windows означает «процессор свободен»
                vorher[prozess] = sum(prozess.cpu_times()[:2])
        except psutil.Error:
            pass
    time.sleep(sekunden)

    voll = sekunden * (psutil.cpu_count() or 1)      # столько времени есть у всех ядер вместе
    gesamt = 0.0
    gruppen = {}
    for prozess, alt in vorher.items():
        try:
            name = os.path.splitext(prozess.name())[0] or f"Prozess {prozess.pid}"     # у «Secure System» имени нет
            zeit = sum(prozess.cpu_times()[:2]) - alt
        except psutil.Error:
            continue
        gesamt += zeit
        if prozess.pid not in eigene and name.lower() not in EIGENE:
            gruppen.setdefault(name.lower(), []).append((name, prozess, zeit))

    liste = []
    for gruppe in sorted(gruppen.values(), key=lambda g: -sum(zeit for *_, zeit in g))[:5]:
        for familie in _familien(gruppe):
            prozesse = tuple(prozess for _, prozess, _ in familie)
            anteil = round(100 * sum(zeit for *_, zeit in familie) / voll)
            liste.append(Programm(familie[0][0], anteil, prozesse, _alle_meine(prozesse)))
    return sorted(liste, key=lambda p: -p.prozent)[:5], min(100, round(100 * gesamt / voll))


def _familien(gruppe):
    """Одно имя могут носить несколько независимых программ. Вместе остаются только родственники.

    Без этого, закрывая одну зависшую программу, бот закрыл бы и чужие окна с тем же именем.
    """
    familien = {}
    for name, prozess, zeit in gruppe:
        wurzel = prozess
        try:
            while (eltern := wurzel.parent()) and os.path.splitext(eltern.name())[0].lower() == name.lower():
                wurzel = eltern
        except psutil.Error:
            pass
        familien.setdefault(wurzel.pid, []).append((name, prozess, zeit))
    return familien.values()


def _eigene_prozesse():
    """Мы сами и наше окно браузера. Пульт для показа сюда не входит, иначе бот не заметил бы его поломку."""
    ich = psutil.Process()
    familie = {ich.pid}
    try:
        familie |= {p.pid for p in ich.children(recursive=True) if p.name().lower() in ("msedge.exe", "chrome.exe")}
    except psutil.Error:
        pass
    return familie


def _alle_meine(prozesse):
    try:
        ich = psutil.Process().username()
        return all(p.username() == ich for p in prozesse)
    except psutil.Error:
        return False


def darf_zu(programm):
    """Можно ли вообще предложить закрыть эту программу?"""
    return programm.meins and programm.name.lower() not in NIE_SCHLIESSEN


def _lebende(programm):
    # is_running() проверяет и время запуска: чужая программа с тем же номером не пострадает
    return [p for p in programm.prozesse if p.is_running()]


def _fenster(nummern):
    """Видимые окна этих процессов. Заголовки не читаем: в них бывают имена людей и документов."""
    fenster = []

    @ctypes.WINFUNCTYPE(w.BOOL, w.HWND, w.LPARAM)
    def sammeln(hwnd, _):
        pid = w.DWORD()
        user32.GetWindowThreadProcessId(w.HWND(hwnd), ctypes.byref(pid))
        if pid.value in nummern and user32.IsWindowVisible(w.HWND(hwnd)):
            fenster.append(hwnd)
        return True

    user32.EnumWindows(sammeln, 0)
    return fenster


def fenster_zahl(programm):
    """Сколько окон закроется вместе с программой."""
    return len(_mit_titel(_fenster({p.pid for p in _lebende(programm)})))


def _mit_titel(fenster):
    """Окна без заголовка человек не видит, их не считаем."""
    return [hwnd for hwnd in fenster if user32.GetWindowTextLengthW(w.HWND(hwnd)) > 0]


def bitte_schliessen(programm, warten=8):
    """Как щелчок по крестику: программа сама спросит, сохранить ли работу."""
    fenster = _fenster({p.pid for p in _lebende(programm)})
    for hwnd in fenster:
        user32.PostMessageW(w.HWND(hwnd), 0x0010, 0, 0)     # WM_CLOSE
    return _ist_zu(programm, warten if fenster else 0)


def zwingend_schliessen(programm, warten=5):
    """Завершить сразу. Несохранённое пропадёт, поэтому на это отдельный вопрос."""
    for prozess in _lebende(programm):
        try:
            prozess.terminate()
        except psutil.Error:
            pass
    return _ist_zu(programm, warten)


def _ist_zu(programm, sekunden):
    ende = time.monotonic() + sekunden
    while _lebende(programm):
        if time.monotonic() > ende:
            return False
        time.sleep(0.2)
    return True


# ---------------------------------------------------------- Ticket abschicken

winhttp.WinHttpConnect.argtypes = [ctypes.c_void_p, w.LPCWSTR, w.WORD, w.DWORD]
winhttp.WinHttpOpenRequest.argtypes = [ctypes.c_void_p, w.LPCWSTR, w.LPCWSTR, w.LPCWSTR, w.LPCWSTR, ctypes.c_void_p, w.DWORD]
winhttp.WinHttpConnect.restype = winhttp.WinHttpOpenRequest.restype = ctypes.c_void_p
winhttp.WinHttpSetOption.argtypes = [ctypes.c_void_p, w.DWORD, ctypes.c_void_p, w.DWORD]
winhttp.WinHttpSendRequest.argtypes = [ctypes.c_void_p, w.LPCWSTR, w.DWORD, ctypes.c_char_p, w.DWORD, w.DWORD, ctypes.c_void_p]
winhttp.WinHttpReceiveResponse.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
winhttp.WinHttpQueryHeaders.argtypes = [ctypes.c_void_p, w.DWORD, w.LPCWSTR, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p]


def https_schicken(server, pfad, kopf, inhalt):
    """Отправить данные по HTTPS и вернуть код ответа. Сертификат сервера проверяет сама Windows.

    Сначала напрямую: сломанный Umweg (Proxy) тикету не помеха. Не вышло: так, как настроено в Windows.
    """
    zeilen = "".join(f"{name}: {wert}\r\n" for name, wert in kopf.items())
    for zugang in (1, 4):                                                # напрямую, затем по настройкам Windows
        griffe = []

        def schritt(ergebnis):
            if not ergebnis:
                raise ctypes.WinError(ctypes.get_last_error())
            return ergebnis

        def griff(neu):
            griffe.append(schritt(neu))
            return neu
        try:
            sitzung = griff(winhttp.WinHttpOpen("Darf ich", zugang, None, None, 0))
            winhttp.WinHttpSetTimeouts(sitzung, 5000, 5000, 5000, 10000)
            verbindung = griff(winhttp.WinHttpConnect(sitzung, server, 443, 0))
            anfrage = griff(winhttp.WinHttpOpenRequest(verbindung, "POST", pfad, None, None, None, 0x00800000))   # только HTTPS
            ohne = w.DWORD(1 | 2 | 4)                                    # без cookie, без пересылки на другой адрес, без паролей
            schritt(winhttp.WinHttpSetOption(anfrage, 63, ctypes.byref(ohne), 4))
            schritt(winhttp.WinHttpSendRequest(anfrage, zeilen, 0xFFFFFFFF, inhalt, len(inhalt), len(inhalt), None))
            schritt(winhttp.WinHttpReceiveResponse(anfrage, None))
            code, groesse = w.DWORD(), w.DWORD(4)
            schritt(winhttp.WinHttpQueryHeaders(anfrage, 19 | 0x20000000, None, ctypes.byref(code), ctypes.byref(groesse), None))
            return code.value
        except OSError as fehler:
            grund = fehler
        finally:
            for offen in reversed(griffe):
                winhttp.WinHttpCloseHandle(offen)
    raise grund


# ------------------------------------------------------------- Unser Fenster

def fenster_heben(nummer, profil):
    """Вынести вперёд окно бота, который уже открыт. nummer: его процесс, profil: папка его окна."""
    try:
        browser = {k.pid for k in psutil.Process(nummer).children() if any(profil in teil for teil in k.cmdline())}
    except psutil.Error:
        return False
    fenster = _mit_titel(_fenster(browser))
    for hwnd in fenster:
        nach_vorn(hwnd)
    return bool(fenster)


def nach_vorn(hwnd):
    """Windows не всегда пускает вперёд по одной просьбе, поэтому окно на миг встаёт поверх всех."""
    if user32.IsIconic(w.HWND(hwnd)):
        user32.ShowWindow(w.HWND(hwnd), 9)                                      # развернуть свёрнутое
    for stelle in (-1, -2):                                                     # поверх всех, затем как обычно
        user32.SetWindowPos(w.HWND(hwnd), w.HWND(stelle), 0, 0, 0, 0, 0x0003)   # размер и место не менять
    user32.SetForegroundWindow(w.HWND(hwnd))


def arbeitsflaeche():
    """Экран без панели задач: слева, сверху, ширина, высота. Увеличение экрана уже учтено."""
    r = w.RECT()
    user32.SystemParametersInfoW(0x30, 0, ctypes.byref(r), 0)
    gross = user32.GetDpiForSystem() / 96
    return tuple(round(zahl / gross) for zahl in (r.left, r.top, r.right - r.left, r.bottom - r.top))


def app_browser():
    """Где стоит Edge или Chrome. Путь берём оттуда, куда пишет только администратор."""
    for name in ("msedge.exe", "chrome.exe"):
        pfad = _wert(winreg.HKEY_LOCAL_MACHINE,
                     rf"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\{name}", "")
        if pfad and os.path.isfile(pfad.strip('"')):
            return pfad.strip('"')
    return None

