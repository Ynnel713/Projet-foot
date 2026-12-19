"""Ticket v2-realisme/L159 : mémoire d'un processus qui joue plusieurs matchs à la suite (mesure seule, aucun code moteur).

Après chaque match (même tirage que les sondes : `random.seed(20260923 + i)`, clubs de Ligue 1 dans l'ordre), relève :
la mémoire engagée et résidente du processus (Windows), le nombre d'objets suivis par le ramasse-miettes, la taille des
caches du moteur (fonctions `lru_cache` de `v2engine`, tables de vol `freinage._AIR_TABLES`) et, avec `--tracemalloc`,
les lignes de code dont la mémoire allouée et encore vivante grandit le plus d'un match à l'autre.

Usage (racine) : .venv\\Scripts\\python.exe .scratch\\v2-realisme\\mesures\\L159-memoire.py 3 [--tracemalloc]
"""

from __future__ import annotations

import argparse
import ctypes
import functools
import gc
import importlib
import pkgutil
import random
import sys
import time
import tracemalloc
from ctypes import wintypes
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

import scripts.processus  # noqa: E402, F401  (en premier : un seul fil de calcul numérique)
import v2engine  # noqa: E402
from v2engine import freinage, match  # noqa: E402
from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402

AUDIT_SEED = 20260923


class _Counters(ctypes.Structure):
    _fields_ = [("cb", wintypes.DWORD), ("PageFaultCount", wintypes.DWORD), ("PeakWorkingSetSize", ctypes.c_size_t),
                ("WorkingSetSize", ctypes.c_size_t), ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPagedPoolUsage", ctypes.c_size_t), ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
                ("QuotaNonPagedPoolUsage", ctypes.c_size_t), ("PagefileUsage", ctypes.c_size_t),
                ("PeakPagefileUsage", ctypes.c_size_t)]


def memory_mb() -> tuple[float, float]:
    """(engagée, résidente) du processus courant, en Mo."""
    kernel32, psapi = ctypes.windll.kernel32, ctypes.windll.psapi
    kernel32.GetCurrentProcess.restype = wintypes.HANDLE
    psapi.GetProcessMemoryInfo.argtypes = [wintypes.HANDLE, ctypes.POINTER(_Counters), wintypes.DWORD]
    c = _Counters()
    c.cb = ctypes.sizeof(c)
    psapi.GetProcessMemoryInfo(kernel32.GetCurrentProcess(), ctypes.byref(c), c.cb)
    return c.PagefileUsage / 2**20, c.WorkingSetSize / 2**20


def engine_caches() -> dict[str, int]:
    sizes = {}
    for info in pkgutil.iter_modules(v2engine.__path__):
        module = importlib.import_module(f"v2engine.{info.name}")
        for name, obj in vars(module).items():
            if isinstance(obj, functools._lru_cache_wrapper) and obj.__module__ == module.__name__:
                sizes[f"{info.name}.{name}"] = obj.cache_info().currsize
    sizes["freinage._AIR_TABLES"] = len(freinage._AIR_TABLES)
    sizes["freinage._AIR_TABLES (pas)"] = sum(len(t[0]) for t in freinage._AIR_TABLES.values())
    return sizes


def main(argv) -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("matchs", type=int, nargs="?", default=3)
    parser.add_argument("--debut", type=int, default=0)
    parser.add_argument("--tracemalloc", action="store_true")
    args = parser.parse_args(argv)
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    if args.tracemalloc:
        tracemalloc.start(1)
    gc.collect()
    print(f"départ : engagée {memory_mb()[0]:.0f} Mo, résidente {memory_mb()[1]:.0f} Mo, objets {len(gc.get_objects())}")
    previous = tracemalloc.take_snapshot() if args.tracemalloc else None
    for i in range(args.debut, args.debut + args.matchs):
        started = time.time()
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=90.0)
        during = memory_mb()
        del trace
        gc.collect()
        committed, resident = memory_mb()
        print(f"match {i} ({(time.time() - started) / 60:.1f} min) : engagée {committed:.0f} Mo après le match "
              f"(pic du match : {during[0]:.0f} Mo avec sa trace), résidente {resident:.0f} Mo, "
              f"objets {len(gc.get_objects())}")
        print("   caches : " + " ; ".join(f"{k} {v}" for k, v in sorted(engine_caches().items()) if v))
        if args.tracemalloc:
            snap = tracemalloc.take_snapshot()
            for stat in snap.compare_to(previous, "lineno")[:8]:
                print(f"   + {stat.size_diff / 2**20:7.1f} Mo  {stat.count_diff:+8d} blocs  {stat.traceback[0]}")
            previous = snap
        sys.stdout.flush()


if __name__ == "__main__":
    main(sys.argv[1:])
