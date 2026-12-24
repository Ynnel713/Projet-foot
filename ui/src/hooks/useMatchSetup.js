import { useCallback, useEffect, useState } from "react";
import { getV2Lineup, getV2Teams } from "../api/client";
import { initialTeams, readLastMatch } from "../utils/teamCatalog";
import { drawTeams } from "../utils/teamDraw";
import { teamLabel } from "../utils/flags";

// État de l'écran avant-match (chantier ecran-avant-match, AM-03) : catalogue des équipes, équipes choisies, modale de
// choix, feuilles de match. Branché sur l'écran aux tickets 04 à 07.

// Caches du module (une page = une session) : le catalogue n'est demandé qu'une fois, même si l'écran est remonté ; une
// feuille de match n'est demandée qu'une fois par équipe, et le lancement du match (`V2Match.jsx`) réutilise la même
// promesse. Un échec vide l'entrée, pour qu'un nouvel essai refasse la demande.
let catalogPromise = null;
const lineupPromises = new Map();

export function loadCatalog() {
  if (!catalogPromise) {
    catalogPromise = getV2Teams().catch((err) => {
      catalogPromise = null;
      throw err;
    });
  }
  return catalogPromise;
}

export function loadLineup(name) {
  if (!lineupPromises.has(name)) {
    lineupPromises.set(
      name,
      getV2Lineup(name).catch((err) => {
        lineupPromises.delete(name);
        throw err;
      }),
    );
  }
  return lineupPromises.get(name);
}

// `home`, `away` : équipes du catalogue (objets de `/api/v2/teams`) ou null ; à l'ouverture, le dernier match lancé,
// sinon l'affiche par défaut (`initialTeams`, AM-04) ; `picker` : modale ouverte, côté qu'elle remplit et numéro de
// l'ouverture ; `lineups` : feuilles de match déjà reçues, par nom d'équipe (formation et couleurs des cartes). Erreurs
// séparées (remarque A1 de l'expert à AM-03) : `error` pour le catalogue, `lineupError` pour une feuille de match,
// effacée au choix suivant.
export default function useMatchSetup() {
  const [teams, setTeams] = useState(null);
  const [error, setError] = useState(null);
  const [lineupError, setLineupError] = useState(null);
  const [home, setHome] = useState(null);
  const [away, setAway] = useState(null);
  const [picker, setPicker] = useState({ open: false, side: "home", opening: 0 });
  const [lineups, setLineups] = useState({});
  const [attempt, setAttempt] = useState(0); // nouvel essai de chargement du catalogue (« Réessayer », AM-05)

  // Demande (ou reprend du cache) la feuille de match d'une équipe ; les setters d'état sont stables, d'où le
  // `useCallback` sans dépendance.
  const requestLineup = useCallback((name) => {
    loadLineup(name)
      .then((lineup) => setLineups((prev) => (prev[name] ? prev : { ...prev, [name]: lineup })))
      .catch(() => setLineupError(`Impossible de charger la composition de ${teamLabel(name)}.`));
  }, []);

  useEffect(() => {
    let alive = true;
    loadCatalog()
      .then((list) => {
        if (!alive) return;
        setTeams(list);
        const start = initialTeams(list, readLastMatch(globalThis.localStorage));
        setHome((current) => current ?? start.home);
        setAway((current) => current ?? start.away);
        for (const team of [start.home, start.away]) if (team) requestLineup(team.name);
      })
      .catch(() => alive && setError("Impossible de charger les équipes."));
    return () => {
      alive = false;
    };
  }, [requestLineup, attempt]);

  // Après un échec du catalogue (remarque A1 de l'expert à AM-04) : le cache a été vidé par `loadCatalog`, un nouvel
  // essai refait la demande.
  const retry = useCallback(() => {
    setError(null);
    setAttempt((n) => n + 1);
  }, []);

  const setTeam = useCallback((side, team) => {
    (side === "home" ? setHome : setAway)(team);
    setLineupError(null);
    if (team) requestLineup(team.name);
  }, [requestLineup]);

  const openPicker = useCallback((side) => setPicker((prev) => ({ open: true, side, opening: prev.opening + 1 })), []);
  const closePicker = useCallback(() => setPicker((prev) => ({ ...prev, open: false })), []);
  const choose = useCallback(
    (team) => {
      setTeam(picker.side, team);
      closePicker();
    },
    [picker.side, setTeam, closePicker],
  );

  // « Équipes aléatoires » (AM-05) : deux équipes distinctes du même type (`drawTeams`).
  const randomize = useCallback(
    (rng) => {
      const draw = drawTeams(teams, rng);
      if (!draw) return;
      setTeam("home", draw.home);
      setTeam("away", draw.away);
    },
    [teams, setTeam],
  );

  return {
    teams, error, lineupError, home, away, picker, lineups, setTeam, openPicker, closePicker, choose, randomize, retry,
  };
}
