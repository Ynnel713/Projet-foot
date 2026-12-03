// Catalogue des équipes de l'écran avant-match (chantier ecran-avant-match, AM-04) : affiche d'ouverture et mémoire du
// dernier match lancé. Fonctions pures, sauf la lecture et l'écriture du stockage, injecté (localStorage en vrai).

// Affiche d'ouverture la toute première fois (décision du propriétaire du 03/12/2026 : « Dernier match, sinon PSG–OM »).
export const DEFAULT_HOME = "Paris Saint-Germain";
export const DEFAULT_AWAY = "Olympique Marseille";
export const LAST_MATCH_KEY = "simulafoot.v2.dernierMatch";

export function findTeam(teams, name) {
  return teams?.find((t) => t.name === name) ?? null;
}

// Deux équipes distinctes du catalogue : le dernier match s'il existe encore, sinon l'affiche par défaut, sinon les
// deux premières équipes du catalogue. `last` : { home, away } (noms) ou null.
export function initialTeams(teams, last) {
  if (!teams?.length) return { home: null, away: null };
  for (const [h, a] of [[last?.home, last?.away], [DEFAULT_HOME, DEFAULT_AWAY]]) {
    const home = findTeam(teams, h);
    const away = findTeam(teams, a);
    if (home && away && home.name !== away.name) return { home, away };
  }
  return { home: teams[0], away: teams[1] ?? null };
}

// Lecture tolérante : un stockage absent, plein, interdit ou corrompu ne bloque jamais l'écran.
export function readLastMatch(storage) {
  try {
    const value = JSON.parse(storage?.getItem(LAST_MATCH_KEY) ?? "null");
    return typeof value?.home === "string" && typeof value?.away === "string" ? value : null;
  } catch {
    return null;
  }
}

export function saveLastMatch(storage, home, away) {
  try {
    storage?.setItem(LAST_MATCH_KEY, JSON.stringify({ home, away }));
  } catch {
    // stockage indisponible (navigation privée, quota) : on oublie simplement le dernier match
  }
}
