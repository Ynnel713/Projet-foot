"""Distance au réel avant et après une modification (ticket v2-realisme/L208, DEC-365). Écart d'un indicateur : |ln(nous / réel)|, donc 0,18 pour 20 % de trop, le
double et la moitié valent autant. Repères : `docs/DISTANCE_AU_REEL.md`. Arguments : dossier des relevés du `L205` et du `L207`."""
import json
import math
import statistics as st
import sys

S = sys.argv[1].rstrip("/") + "/"
lire = lambda *noms: [json.load(open(S + n)) for n in noms]
BANC = [lire("l206/base/L206-base-banc.json", "l206r/base-r/L206-r-base-banc.json"), lire("l207s/regle/L207-regle-banc.json", "l207s/regle-r/L207-regle-r-banc.json")]
PRESSION = [lire("l206/base/L206-base-pression.json", "l206r/base-r/L206-r-base-pression.json"), lire("l207s/regle/L207-regle-pression.json", "l207s/regle-r/L207-regle-r-pression.json")]
ORIGINE = [lire("l207/base/L207-base-origine.json", "l207/base-r/L207-base-r-origine.json"), lire("l207s/regle/L207-regle-origine.json", "l207s/regle-r/L207-regle-r-origine.json")]
ZONE = [lire("l207z/avant/L207-avant-zone.json"), lire("l207s/regle/L207-regle-zone.json", "l207s/regle-r/L207-regle-r-zone.json")]


def banc(cle):
    return [st.mean(x for d in docs for x in d["par match"][cle] if x is not None) for docs in BANC]


def pression(lecture):
    return [lecture([r for d in docs for m in d["matchs"] for r in m["réceptions"]]) for docs in PRESSION]


def origine(garder):
    return [st.mean(sum(garder(r) for r in m["episodes"]) for d in docs for m in d["matchs"]) for docs in ORIGINE]


ok = lambda v: v is not None and not math.isnan(v)
mediane = lambda k: (lambda rows: st.median(r[k] for r in rows if ok(r[k]) and 4.0 <= r[0] < 7.0))
zone = [100.0 * sum(m["zones"][k][2] for d in docs for m in d["matchs"] for k in (1, 2)) / sum(m["zones"][k][0] for d in docs for m in d["matchs"] for k in (1, 2)) for docs in ZONE]
# (nom, réel, nos deux valeurs, votant une seule fois par sujet)
TABLE = [("receveur serré à 1 s (%)", 15.6, pression(lambda R: 100.0 * st.mean(r[1] <= 2.0 for r in R if ok(r[1])))), ("espace à 1 s, défenseur parti de 4-7 m (m)", 3.33, pression(mediane(1))),
         ("espace à 2 s, défenseur parti de 4-7 m (m)", 2.60, pression(mediane(2))), ("distance du défenseur à la réception (m)", 6.41, pression(lambda R: st.median(r[0] for r in R if ok(r[0])))),
         ("durée d'une possession après une passe (s)", 1.62, pression(lambda R: st.mean(r[3] for r in R))), ("face-à-face, par match", 12.55, origine(lambda r: True)),
         ("attaquant vraiment seul, par match", 2.35, origine(lambda r: r[9] == 0)), ("personne entre le porteur et le but, 12-25 m (%)", 5.0, zone),
         ("passes par match", 950.0, banc("passes par match")), ("tirs par équipe", 12.5, banc("tirs par équipe")), ("buts par match", 2.7, banc("buts par match")),
         ("hors-jeu par match", 3.5, banc("hors-jeu par match")), ("tacles par match", 40.0, banc("tacles par match"))]
MEME_SUJET = ("espace à 1 s, défenseur parti de 4-7 m (m)", "distance du défenseur à la réception (m)")
ecart = lambda v, reel: abs(math.log(v / reel))
print("L205 -> L206 + L207, 200 matchs (zone, L205 : 100 matchs, graines 12900 à 12999) ; écart |ln(nous / réel)|")
for nom, reel, (a, b) in TABLE:
    print(f"  {nom:52s} {a:8.2f} -> {b:8.2f} | réel {reel:7.2f} | écart {ecart(a, reel):.2f} -> {ecart(b, reel):.2f} | {'plus près' if ecart(b, reel) < ecart(a, reel) - 0.02 else 'plus loin' if ecart(b, reel) > ecart(a, reel) + 0.02 else 'égal'}")
for titre, lignes in (("les 13", TABLE), ("sans les deux autres lectures de l'espace du receveur", [t for t in TABLE if t[0] not in MEME_SUJET])):
    a, b = (st.mean(ecart(t[2][k], t[1]) for t in lignes) for k in (0, 1))
    print(f"  écart moyen, {titre} : {a:.3f} -> {b:.3f} ({100 * (b / a - 1):+.0f} %)")
