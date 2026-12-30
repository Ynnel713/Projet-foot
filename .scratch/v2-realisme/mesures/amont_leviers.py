"""Leviers de l'analyse d'amont : le moteur changé dans le seul processus de mesure, un levier (ou une combinaison « a+b ») à la fois. Essais grossiers pour
savoir ce qui entraîne quoi, jamais une règle proposée."""
from v2engine import bloc, defense, match, possession
CONTENIR_M = 5.0

def contenir(part_engage):
    """À chaque nouveau porteur, l'équipe l'attaque au contact dans `part_engage` des cas ; sinon le presseur se tient à 5 m."""
    from v2engine.flux import DEFENSE
    vrai_stop, vrai_maj, etat = defense.stop_distance_m, defense.DefensiveRoles.update, {'qui': None, 'engage': True}

    def maj(self, players, ball, *a, **k):
        qui = ball.holder or ball.receiver
        if qui is not None and qui != etat['qui']:
            etat.update(qui=qui, engage=DEFENSE.random() < part_engage)
        return vrai_maj(self, players, ball, *a, **k)
    defense.DefensiveRoles.update = maj
    defense.stop_distance_m = lambda p: vrai_stop(p) if etat['engage'] else CONTENIR_M

def controle(facteur):
    vrai = possession.reception_delay_s
    match.reception_delay_s = lambda p, *a, **k: vrai(p, *a, **k) * (1.0 if p.poste == "GK" else facteur)

def ballon(v):
    """Toute passe dosée pour arriver à 6 m/s arrive à `v` : vitesse de départ, durée de vol et chance de réussite passent par `_launch_speed`."""
    vrai = possession._launch_speed
    possession._launch_speed = lambda d, cap=possession.MAX_PASS_MPS, a=possession.IDEAL_ARRIVAL_MPS: vrai(d, cap, v if a == possession.IDEAL_ARRIVAL_MPS else a)

def largeur(l): bloc.SHAPE_WITH_BALL = (bloc.SHAPE_WITH_BALL[0], l)
def suivi(v): bloc.LINE_BALL_FOLLOW = v
def presseur_lent(f):
    vrai = defense.press_intensity
    defense.press_intensity = lambda p: vrai(p) * f
def libre(ecart, pas_s=10.0):
    """Avec ballon, la place de chaque joueur de champ dérive en largeur autour de sa place du bloc (tirage toutes les 10 s, glissé de l'un à l'autre) :
    dit seulement ce que change un joueur qui n'est plus sur un rail, pas pourquoi un vrai joueur en sort."""
    import random
    vrai, tirages, alea = bloc.Bloc.target, {}, random.Random(5)

    def place(self, player, ball, situation, now_s):
        lieu = vrai(self, player, ball, situation, now_s)
        if situation in bloc._WITHOUT_BALL or player.poste == "GK": return lieu
        k = int(now_s // pas_s); part = now_s / pas_s - k
        a, b = (tirages.setdefault((player.name, i), alea.gauss(0.0, ecart)) for i in (k, k + 1))
        return bloc.clamp_to_pitch(bloc.Vec2(lieu.x, lieu.y + a + part * (b - a)))
    bloc.Bloc.target = place

def glisse(part): bloc.BLOCK_SHIFT = (bloc.BLOCK_SHIFT[0], part)
LEVIERS = {'libre9': lambda: libre(9.0), 'glisse38': lambda: glisse(0.38), 'contenir0': lambda: contenir(0.0), 'contenir35': lambda: contenir(0.35), 'controle50': lambda: controle(0.5), 'controle75': lambda: controle(0.75), 'ballon9': lambda: ballon(9.0),
           'largeur52': lambda: largeur(52.0), 'suivi25': lambda: suivi(0.25), 'presseurlent': lambda: presseur_lent(0.6)}
_POSES = []

def poser(nom):
    if _POSES == [nom]: return
    assert not _POSES, "un seul essai par processus"
    for un in nom.split('+'): LEVIERS[un]()
    _POSES.append(nom)
