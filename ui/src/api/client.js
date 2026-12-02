// URL de l'API. Ordre de résolution :
//  1. VITE_API_URL si elle est définie (voir ui/.env.example ; ui/.env.local, ignoré par git, la surcharge sur un poste) ;
//  2. sinon, en développement (`npm run dev`, port 5173 distinct du backend) : http://localhost:8000, le port de l'API lancée par
//     simulafoot.bat -- aucun fichier .env.local n'est nécessaire sur un checkout propre ;
//  3. sinon (build de production) : "" = URL relative. L'API sert alors elle-même le frontend buildé (voir api/main.py, qui sert
//     ui/dist) : un seul port/domaine à exposer, y compris via le tunnel ngrok ou l'IP locale d'un téléphone -- un défaut absolu
//     "http://localhost:8000" casserait ces accès (le navigateur appellerait SON propre localhost).
const DEFAULT_DEV_API_URL = "http://localhost:8000";
export const BASE_URL = import.meta.env.VITE_API_URL ?? (import.meta.env.DEV ? DEFAULT_DEV_API_URL : "");

async function request(path, options = {}) {
  const res = await fetch(`${BASE_URL}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) {
    const body = await res.text();
    // `status` : distingue une compétition disparue (404, API redémarrée) d'une erreur réseau.
    throw Object.assign(new Error(`API ${path} -> ${res.status} : ${body}`), { status: res.status });
  }
  return res.json();
}

export const getLeagues = () => request("/api/leagues");
export const getPersoClubs = () => request("/api/clubs");
export const getNations = () => request("/api/nations");

// V2 (docs/TRD_V2.md) : simule un match isolé de bout en bout et renvoie sa trace complète
// (positions + buts horodatés) -- rien à passer ici sauf les deux clubs, le résultat n'est
// jamais connu avant que la réponse n'arrive.
export const createV2Match = (body) => request("/api/v2/matches", { method: "POST", body: JSON.stringify(body) });
// Rejeu en direct : le calcul démarre en tâche de fond, puis on lit les images au fur et à mesure (à partir de `fromTick`),
// et la piste du ballon, un point par pas du moteur, à partir de `fromBall` (ticket v2-correctifs-ecran/04a).
export const startV2Match = (body) => request("/api/v2/matches/start", { method: "POST", body: JSON.stringify(body) });
// Curseurs distincts pour les images, la piste du ballon et le journal des événements (ticket v2-ecran-match/18).
export const getV2Match = (id, fromTick, fromBall = 0, fromEvent = 0) =>
  request(`/api/v2/matches/${id}?from_tick=${fromTick}&from_ball=${fromBall}&from_event=${fromEvent}`);
// Feuille de match V2 : titulaires et remplaçants numérotés, entraîneur.
export const getV2Lineup = (club) => request(`/api/v2/lineup?club=${encodeURIComponent(club)}`);
// Catalogue de l'écran avant-match (ticket ecran-avant-match/01) : clubs et sélections, groupe d'affichage, couleurs.
export const getV2Teams = () => request("/api/v2/teams");

export const createCompetition = (body) =>
  request("/api/competitions", { method: "POST", body: JSON.stringify(body) });

export const getCompetition = (id) => request(`/api/competitions/${id}`);
// Bouton unique qui alterne : simule la journée courante SANS avancer, puis
// avance à la suivante SANS simuler (voir Simulation.jsx) -- même logique
// que le bouton alternant de l'écran Streamlit d'origine.
export const simulateCurrent = (id) => request(`/api/competitions/${id}/simulate-current`, { method: "POST" });
export const advanceJournee = (id) => request(`/api/competitions/${id}/advance`, { method: "POST" });
export const simulateAll = (id) => request(`/api/competitions/${id}/simulate-all`, { method: "POST" });
export const getStandings = (id) => request(`/api/competitions/${id}/standings`);
export const getClubFixtures = (id, clubName) => request(`/api/competitions/${id}/clubs/${encodeURIComponent(clubName)}/fixtures`);
export const getRoster = (id, clubName) =>
  request(`/api/competitions/${id}/clubs/${encodeURIComponent(clubName)}/roster`);
export const getLeaderboards = (id) => request(`/api/competitions/${id}/leaderboards`);
export const getMatches = (id, journee) =>
  request(`/api/competitions/${id}/matches${journee ? `?journee=${journee}` : ""}`);
// `params` : { home, away, journee } (championnat), { home, away, group,
// matchday } (poules), ou { home, away, round_number, leg } (tableau,
// leg 0=aller/1=retour) -- un seul groupe pertinent à la fois, voir
// api.routers.competitions.get_pitch_view.
export const getPitchView = (id, params) => {
  const clean = Object.fromEntries(Object.entries(params).filter(([, v]) => v !== undefined && v !== null));
  return request(`/api/competitions/${id}/pitch?${new URLSearchParams(clean)}`);
};

// Payload d'animation d'un match (iframe canvas, protocole version 1 -- docs/canvas_integration_state.md §2.11).
// Mêmes `params` que getPitchView. Toujours 200 pour un match existant : { available: false, reason } si non animable.
export const getMatchAnimation = (id, params) => {
  const clean = Object.fromEntries(Object.entries(params).filter(([, v]) => v !== undefined && v !== null));
  return request(`/api/competitions/${id}/animation?${new URLSearchParams(clean)}`);
};

// Ligue des Champions / Coupe du Monde (format HYBRID : poules puis
// élimination directe -- mêmes écrans Groups.jsx/Bracket.jsx pour les deux).
export const createChampionsLeague = () => request("/api/competitions/champions-league", { method: "POST" });
export const createWorldCup = () => request("/api/competitions/world-cup", { method: "POST" });
export const getGroups = (id) => request(`/api/competitions/${id}/groups`);
export const simulateGroupsMatchday = (id) =>
  request(`/api/competitions/${id}/groups/simulate-matchday`, { method: "POST" });
export const startKnockout = (id) => request(`/api/competitions/${id}/knockout/start`, { method: "POST" });
export const getBracket = (id) => request(`/api/competitions/${id}/bracket`);
export const simulateBracketRound = (id) =>
  request(`/api/competitions/${id}/bracket/simulate-round`, { method: "POST" });
export const simulateBracketLeg = (id) =>
  request(`/api/competitions/${id}/bracket/simulate-leg`, { method: "POST" });
export const advanceBracketRound = (id) => request(`/api/competitions/${id}/bracket/advance`, { method: "POST" });
