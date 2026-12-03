import { useCallback, useEffect, useState } from "react";
import { getV2Lineup, getV2Teams } from "../api/client";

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

// `home`, `away` : équipes du catalogue (objets de `/api/v2/teams`) ou null ; `picker` : modale ouverte et côté qu'elle
// remplit ; `lineups` : feuilles de match déjà reçues, par nom d'équipe (formation et couleurs des cartes).
export default function useMatchSetup() {
  const [teams, setTeams] = useState(null);
  const [error, setError] = useState(null);
  const [home, setHome] = useState(null);
  const [away, setAway] = useState(null);
  const [picker, setPicker] = useState({ open: false, side: "home" });
  const [lineups, setLineups] = useState({});

  useEffect(() => {
    let alive = true;
    loadCatalog()
      .then((list) => alive && setTeams(list))
      .catch(() => alive && setError("Impossible de charger les équipes."));
    return () => {
      alive = false;
    };
  }, []);

  const fetchLineup = useCallback((name) => {
    loadLineup(name)
      .then((lineup) => setLineups((prev) => (prev[name] ? prev : { ...prev, [name]: lineup })))
      .catch(() => setError(`Impossible de charger la composition de ${name}.`));
  }, []);

  const setTeam = useCallback(
    (side, team) => {
      (side === "home" ? setHome : setAway)(team);
      if (team) fetchLineup(team.name);
    },
    [fetchLineup],
  );

  const openPicker = useCallback((side) => setPicker({ open: true, side }), []);
  const closePicker = useCallback(() => setPicker((prev) => ({ ...prev, open: false })), []);
  const choose = useCallback(
    (team) => {
      setTeam(picker.side, team);
      closePicker();
    },
    [picker.side, setTeam, closePicker],
  );

  return { teams, error, home, away, picker, lineups, setTeam, openPicker, closePicker, choose };
}
