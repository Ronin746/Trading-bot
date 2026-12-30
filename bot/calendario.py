"""Calendario della borsa di New York, calcolato (vale per ogni anno). Le chiusure straordinarie si aggiungono in EXTRA."""
from datetime import date, datetime, time, timedelta
from functools import lru_cache
from zoneinfo import ZoneInfo
NY = ZoneInfo("America/New_York")
EXTRA = {date(2025, 1, 9)}


def _pasqua(a):
    b, c = divmod(a, 100); g = a % 19; h = (19 * g + b - b // 4 - (b - (b + 8) // 25 + 1) // 3 + 15) % 30
    l = (32 + 2 * (b % 4) + 2 * (c // 4) - h - c % 4) % 7; m = (g + 11 * h + 22 * l) // 451
    return date(a, (h + l - 7 * m + 114) // 31, (h + l - 7 * m + 114) % 31 + 1)


def _n(a, m, g, n):
    d = date(a, m, 1); d += timedelta((g - d.weekday()) % 7 + 7 * (n - 1)); return d


@lru_cache(None)
def feste(a):
    def oss(d, capodanno=False):
        if d.weekday() == 5: return None if capodanno else d - timedelta(1)
        return d + timedelta(1) if d.weekday() == 6 else d
    maggio = date(a, 5, 31); maggio -= timedelta(maggio.weekday())
    f = {oss(date(a, 1, 1), True), _n(a, 1, 0, 3), _n(a, 2, 0, 3), _pasqua(a) - timedelta(2), maggio, oss(date(a, 7, 4)), _n(a, 9, 0, 1), _n(a, 11, 3, 4), oss(date(a, 12, 25))}
    if a >= 2022: f.add(oss(date(a, 6, 19)))
    return {x for x in f if x} | {x for x in EXTRA if x.year == a}


def seduta(d): return d.weekday() < 5 and d not in feste(d.year)
def prossima_seduta(d):
    d += timedelta(1)
    while not seduta(d): d += timedelta(1)
    return d
def chiusura(d):
    """Orario di chiusura: alle 13 il giorno dopo il Ringraziamento, il 24 dicembre e il 3 luglio (se sono sedute)."""
    presto = d == _n(d.year, 11, 3, 4) + timedelta(1) or (d.month, d.day) == (12, 24) or ((d.month, d.day) == (7, 3) and seduta(d) and date(d.year, 7, 4).weekday() < 5)
    return datetime.combine(d, time(13 if presto else 16), NY)
def ultima_chiusa(ora=None, margine=20):
    ora = ora or datetime.now(NY); d = ora.astimezone(NY).date()
    if seduta(d) and ora >= chiusura(d) + timedelta(minutes=margine): return d
    d -= timedelta(1)
    while not seduta(d): d -= timedelta(1)
    return d
