"""L54b, reperes 5, 6 et 7 corriges (24/12/2026, avis de Fred, avant tout code de sonde) : surface, axe devant la surface,
largeur, avec toutes les positions puis avec les seules images ou tous les joueurs qui comptent sont detectes (SkillCorner,
20 matchs), et controle sur Metrica (matchs 1 et 2, 22 joueurs suivis ; possession lue dans les evenements ; 5 s apres une
remise en jeu exclues). Hors-jeu a part. Usage : .venv\\Scripts\\python.exe .scratch/v2-realisme/mesures/l54b_reel_positions2.py"""
from pathlib import Path
import sys, math, csv, bisect, random, statistics as st, collections
R = Path(__file__).resolve().parents[3]; sys.path[:0] = [str(R), str(R / 'src')]; sys.stdout.reconfigure(encoding='utf-8')
import scripts.processus  # noqa
from concurrent.futures import ProcessPoolExecutor
from scripts import suivi_reel as sr
def lire(out, W, L, d, ball, D, A, tous):
    """D, A : (x, y, detecte) des joueurs de champ ; d : equipe qui defend."""
    dep = (lambda x: x) if d == 'home' else (lambda x: L - x)
    b = dep(ball[0]); wide = abs(ball[1] - W / 2) > 20.16
    if b > 70: return
    band = '25 ou moins' if b <= 25 else '25-40' if b <= 40 else '40-70'
    lus = ['toutes'] + (['detectes'] if tous else [])
    ys = [p[1] for p in D]
    for q in lus: out[f"largeur, ballon {'couloir' if wide else 'axe'}, {band}, {q}"].append(max(ys) - min(ys))
    if b > 40: return
    vide = not any(16.5 <= dep(p[0]) <= 30 and abs(p[1] - W / 2) <= 11 for p in D)
    lieu = 'ballon dans la surface' if b <= 16.5 and abs(ball[1] - W / 2) <= 20.16 else 'ballon hors surface'
    for q in lus: out[f'zone 14 vide, {band}, {lieu}, {q}'].append(vide)
    ligne = min(sorted(dep(p[0]) for p in D)[0], b)  # gardien derriere : avant-dernier = dernier joueur de champ
    for p in A:
        if dep(p[0]) > 16.5 or abs(p[1] - W / 2) > 20.16: continue
        near = min(math.dist(p[:2], e[:2]) for e in D); hj = dep(p[0]) < ligne - .3
        for q in ['toutes'] + (['detectes'] if tous or (p[2] and all(e[2] for e in D)) else []):
            for m in (3, 5):
                out[f'surface, libre a {m} m, {band}, {q}'].append(near > m)
                if not hj: out[f'surface, libre a {m} m hors hors-jeu, {band}, {q}'].append(near > m)
def sc(mid):
    m = sr.skillcorner_match(mid); out = collections.defaultdict(list)
    for i, f in enumerate(sr.read_skillcorner(mid)):
        if i % 5 or not f.ball or not f.possession or not f.holder or f.phase in (None, 'set_play'): continue
        d = 'away' if f.possession == 'home' else 'home'
        D = [(p.x, p.y, p.detected) for p in f.players if p.team == d and p.role != 'GK']
        A = [(p.x, p.y, p.detected) for p in f.players if p.team != d and p.role != 'GK' and p.id != f.holder]
        if len(D) == 10: lire(out, m.width_m, m.length_m, d, f.ball, D, A, all(p[2] for p in D))
    return dict(out)
def me(g):
    out = collections.defaultdict(list); base = R / 'data/externe/metrica' / f'Sample_Game_{g}'
    p = base / f'Sample_Game_{g}_RawEventsData.csv'
    if p.exists(): txt = p.read_text(encoding='utf-8-sig')
    else:
        import zipfile
        txt = zipfile.ZipFile(R / 'data/externe/metrica/sample-data-master.zip').read(f'sample-data-master/data/Sample_Game_{g}/Sample_Game_{g}_RawEventsData.csv').decode('utf-8-sig')
    ev = [(int(e['Start Frame']), e['Type'], e['Team'].lower(), e['From'].replace(' ', '')) for e in csv.DictReader(txt.splitlines())]
    fr = [e[0] for e in ev]; gk = None; n = 0; per = None
    for f in sr.read_metrica(g):
        n += 1
        if gk is None or f.period != per:
            per = f.period; gk = set()
            for t in ('home', 'away'):
                s = [p for p in f.players if p.team == t]
                if s: gk.add((min if t == 'home' else max)(s, key=lambda p: p.x).id)
        if n % 12 or not f.ball: continue
        k = bisect.bisect_right(fr, n) - 1
        if k < 0 or ev[k][1] not in ('PASS', 'RECOVERY', 'SHOT', 'CARRY'): continue
        if any(ev[j][1] == 'SET PIECE' and n - ev[j][0] <= 125 for j in range(max(0, k - 6), k + 1)): continue
        t = ev[k][2]; d = 'away' if t == 'home' else 'home'
        D = [(p.x, p.y, True) for p in f.players if p.team == d and p.id not in gk]
        A = [p for p in f.players if p.team == t and p.id not in gk]
        if len(D) != 10 or len(A) < 9: continue
        h = min(A, key=lambda p: math.dist((p.x, p.y), f.ball))
        lire(out, 68., 105., d, f.ball, D, [(p.x, p.y, True) for p in A if p is not h], True)
    return dict(out)
def ic(rows, k):
    rows = [r[k] for r in rows if r.get(k)]
    if len(rows) < 3: return ''
    g = random.Random(1); s = [(sum(r), len(r)) for r in rows]; o = []
    for _ in range(1000):
        x = [s[g.randrange(len(s))] for _ in s]; o.append(sum(a for a, _ in x) / sum(b for _, b in x))
    o.sort(); return f'[{o[25]:.3f} ; {o[974]:.3f}]'
if __name__ == '__main__':
    with ProcessPoolExecutor(18) as ex: a = list(ex.map(sc, sr.skillcorner_ids())); b = list(ex.map(me, (1, 2)))
    for nom, rows in (('SkillCorner', a), ('Metrica', b)):
        print('==', nom, len(rows), 'matchs')
        for k in sorted({k for r in rows for k in r}):
            v = [x for r in rows for x in r.get(k, [])]
            if nom == 'Metrica' and k.endswith('detectes'): continue
            print(f'{k:75s} n {len(v):6d}  {st.mean(v):7.3f} {ic(rows, k)}')
