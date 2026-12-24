r"""Dix cas relus à la main pour la sonde du L196 : positions brutes, puis hauteur et pression recalculées sans la sonde.
Usage : .venv\Scripts\python.exe .scratch/v2-realisme/mesures/l196_validation_cas.py"""
import math
import sys
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, ".")
import scripts.processus  # noqa: E402,F401
from scripts import rapport_defensif as rd, sonde_ligne_reelle as s, suivi_reel as sr  # noqa: E402

CASES = []


def spy(real):
    def add(self, name, band, b, y, x, terms):
        if name == s.CRAFT and band in s.NEAR:
            CASES.append((round(self.now, 1), b, y, x, terms, self.raw))
        return real(self, name, band, b, y, x, terms)
    return add


def instant(real):
    def read(self, ball, defenders, others):
        self.raw = (ball, defenders, self.carrier)
        return real(self, ball, defenders, others)
    return read


def run(kind):
    s.LineReader._add, s.LineReader._instant = spy(s.LineReader._add), instant(s.LineReader._instant)
    if kind == "moteur":
        s.play(3, 20.0)
    else:
        s.skillcorner(sr.skillcorner_ids()[3])
    step = max(len(CASES) // 5, 1)
    out, wrong = [], 0
    for k, (t, b, y, x, terms, (ball, defenders, carrier)) in enumerate(CASES):
        d = sorted(m.depth for m in defenders if m.back)
        n = len(d)
        y2 = d[n // 2] if n % 2 else (d[n // 2 - 1] + d[n // 2]) / 2
        gap = min(math.dist((m.depth, m.side), (carrier.depth, carrier.side)) for m in defenders)
        x2 = 1 if gap <= 3 else -1 if gap >= 9 else 1 - (gap - 3) / 3
        wrong += abs(y - y2) > 1e-9 or abs(x - x2) > 1e-9 or b != ball[0]
        if k % step == step // 2 and len(out) < 5:
            line = f"  t {t} s : ballon {ball[0]:.1f} m, défenseurs {[round(v, 1) for v in d]}, ligne {y:.1f} ; adversaire du porteur à {gap:.1f} m, pression {x:+.2f}"
            out.append(line + ("" if not terms else f" ; ballon {terms[0]:.1f} (35 + 0,5 x ({ball[0]:.1f} - 52,5) = {35 + 0.5 * (ball[0] - 52.5):.1f}), pression {terms[1]:+.1f}, ligne {terms[2]:.1f}, places {terms[3]:.1f}"))
    return f"{kind} : {len(CASES)} instants recalculés, {wrong} en désaccord\n" + "\n".join(out)


if __name__ == "__main__":
    with ProcessPoolExecutor(2) as pool:
        print("\n".join(pool.map(run, ("moteur", "réel"))))
