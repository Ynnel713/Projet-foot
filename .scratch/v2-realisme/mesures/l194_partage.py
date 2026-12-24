"""L194 : partage exact de l'excès de passes avec un adversaire proche (contrat de la fiche, DEC-246, avant la série).

Trois facteurs : loi de D0 (réception), loi de T à D0 égal (garde), valeur de D1 à D0 et T égaux (rapprochement).
Moyenne de Shapley sur les six ordres. Case à moins de 20 passes : valeur observée au même instant dans les possessions
encore en cours du même côté ; l'écart créé est le `reste`, et R + G + A + reste = E exactement."""
from itertools import permutations

import numpy as np

D_BINS = (2.0, 3.0, 4.0, 6.0, 9.0)
T_BINS = (0.5, 1.0, 1.5, 2.5, 4.0, 6.0)
T_IDX = (2, 7, 12, 20, 32, 50, 70)  # pas de 0,1 s depuis la réception, un instant par classe de T
MIN_CELL, BOOT, NEAR_M, CAP_M = 20, 1000, 3.0, 5.0
CAUSES = ("R réception", "G garde", "A rapprochement")


def classe_d(d):
    return int(np.searchsorted(D_BINS, d, side="right"))


def classe_t(t):
    return int(np.searchsorted(T_BINS, t + 1e-9, side="right"))


def proche(d):
    return float(d <= NEAR_M)


def plafond(d):
    return min(d, CAP_M)


def tables(passes, cours, valeur=proche):
    """`passes` : par match, [(D0, T, D1)] ; `cours` : par match, [(D0, relevés depuis la réception)].
    Tableau [match, D0, T, (passes, somme, en cours, somme en cours)]."""
    out = np.zeros((len(passes), len(D_BINS) + 1, len(T_BINS) + 1, 4))
    for k, (m, c) in enumerate(zip(passes, cours)):
        for d0, t, d1 in m:
            out[k, classe_d(d0), classe_t(t), :2] += (1, valeur(d1))
        for d0, tr in c:
            i = classe_d(d0)
            for j, x in enumerate(T_IDX):
                if x < len(tr) and tr[x] is not None:
                    out[k, i, j, 2:] += (1, valeur(tr[x]))
    return out


def facteurs(s, petites, ligne_seule=False):
    """Loi de D0, loi de T à D0 égal, valeur par case (cases petites remplacées selon la règle)."""
    n, h, c, hc = (s[..., k] for k in range(4))
    ligne = n.sum(1, keepdims=True)
    v = np.divide(n, ligne, out=np.full(n.shape, np.nan), where=ligne > 0)
    r = np.divide(h, n, out=np.zeros(n.shape), where=n > 0)
    taux = np.broadcast_to(np.where(ligne > 0, h.sum(1, keepdims=True) / np.maximum(ligne, 1), h.sum() / n.sum()), n.shape)
    encours = np.divide(hc, c, out=np.zeros(n.shape), where=c > 0)
    remplace = taux if ligne_seule else np.where(c >= MIN_CELL, encours, taux)
    return ligne[:, 0] / n.sum(), v, np.where(petites, remplace, r)


def partage(e, r, pe, pr, ligne_seule=False):
    """(moteur, réel, effets R G A, reste, effets par ordre)."""
    fe, fr = facteurs(e, pe, ligne_seule), facteurs(r, pr, ligne_seule)
    ve, vr = fe[1], fr[1]  # ligne vide d'un côté : loi de T de l'autre
    fe = (fe[0], np.where(np.isnan(ve), np.nan_to_num(vr), ve), fe[2])
    fr = (fr[0], np.where(np.isnan(vr), np.nan_to_num(ve), vr), fr[2])
    val = []
    for k in range(8):
        w, v, t = ((fe if k >> c & 1 else fr)[c] for c in range(3))
        val.append(float((w[:, None] * v * t).sum()))
    eff = np.zeros((6, 3))
    for o, order in enumerate(permutations(range(3))):
        k = 0
        for c in order:
            eff[o, c] = val[k | 1 << c] - val[k]
            k |= 1 << c
    p, q = e[..., 1].sum() / e[..., 0].sum(), r[..., 1].sum() / r[..., 0].sum()
    return p, q, eff.mean(0), p - q - eff.mean(0).sum(), eff


def etude(te, tr, boot=BOOT, seed=20261223):
    """Point et intervalles (rééchantillonnage des matchs) ; les petites cases sont fixées sur l'échantillon entier."""
    se, sr = te.sum(0), tr.sum(0)
    pe, pr = se[..., 0] < MIN_CELL, sr[..., 0] < MIN_CELL
    p, q, eff, reste, ordres = partage(se, sr, pe, pr)
    rng, v = np.random.default_rng(seed), []
    for _ in range(boot):
        a, b, f, *_ = partage(te[rng.integers(0, len(te), len(te))].sum(0), tr[rng.integers(0, len(tr), len(tr))].sum(0),
                              pe, pr)
        v.append([a - b, *(f / (a - b))])
    lo, hi = np.percentile(np.array(v), (2.5, 97.5), axis=0)
    e = p - q
    return {"moteur": p, "réel": q, "écart": e, "ic": (lo[0], hi[0]), "effets": eff, "parts": eff / e, "lo": lo[1:],
            "hi": hi[1:], "reste": reste, "ordres": (ordres.min(0) / e, ordres.max(0) / e),
            "remplacées": float(sr[..., 0][pe].sum() / sr[..., 0].sum()),
            "ligne": partage(se, sr, pe, pr, True)[2] / e, "sr": sr, "se": se}


def verdict(cas):
    """Cause seule à 50 % ou plus, borne basse au-dessus de 30 %, dans tous les cas ; sinon « aucune » ou « ambigu »."""
    if any(abs(c["reste"]) > 0.01 for c in cas):
        return "aucun verdict (reste au-dessus de 1 point)"
    passe = [{k for k in range(3) if c["parts"][k] >= 0.5 and c["lo"][k] > 0.3} for c in cas]
    if len(passe[0]) == 1 and all(p == passe[0] for p in passe):
        return CAUSES[next(iter(passe[0]))]
    if all(c["parts"].max() < 0.3 for c in cas):
        return "aucune cause à 30 %"
    return "ambigu"


def deplacements(h0, o0, h1, o1):
    """Rapprochement dû au défenseur, puis au porteur (moyenne des deux ordres) ; leur somme est D(0) - D(1)."""
    d = lambda a, b: float(np.hypot(a[0] - b[0], a[1] - b[1]))  # noqa: E731
    defenseur = ((d(o0, h0) - d(o1, h0)) + (d(o0, h1) - d(o1, h1))) / 2
    return defenseur, d(o0, h0) - d(o1, h1) - defenseur
