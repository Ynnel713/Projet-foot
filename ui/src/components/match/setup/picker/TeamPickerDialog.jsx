import { useDeferredValue, useEffect, useId, useLayoutEffect, useMemo, useRef, useState } from "react";
import { createPortal } from "react-dom";
import { motion, useIsPresent, useReducedMotion } from "framer-motion";
import { Dices, X } from "lucide-react";
import { drawPool, drawRoulette } from "../../../../utils/teamDraw";
import { groupTeams } from "../../../../utils/teamPicker";
import { searchIndex, searchTeams } from "../../../../utils/teamSearch";
import GroupRail from "./GroupRail";
import PickerTabs from "./PickerTabs";
import SearchField from "./SearchField";
import TeamGrid from "./TeamGrid";

const TITLE = { home: "Choisir l'équipe à domicile", away: "Choisir l'équipe à l'extérieur" };
// Tirage au hasard : 8 tuiles éclairées l'une après l'autre en 500 ms (jeton `--am-roll-ms`, AM-09).
const ROLL_STEPS = 8;
const ROLL_MS = 500;

// Modale de choix d'équipe de l'écran avant-match (chantier ecran-avant-match, E07) sur l'élément natif `<dialog>` :
// Échap, page inerte derrière et retour du focus au bouton d'origine viennent du navigateur. À monter dans un
// `AnimatePresence`, avec une `key` par ouverture : l'écran la démonte pour la fermer, la sortie est jouée avant, et une
// réouverture pendant la sortie crée une modale neuve au lieu de reprendre celle qui se ferme. Rendue dans `body` : la
// zone qui défile (`main` de AppShell) n'est pas parente de la modale, faire défiler la grille ne la fait donc pas bouger.
// `current` : équipe actuelle du côté choisi ; `opponent` : l'autre, impossible à choisir. Onglet et groupe d'ouverture :
// ceux de l'équipe actuelle. Recherche et tirage au hasard (E08) : la recherche porte sur tout l'onglet, groupes ignorés ;
// le tirage pioche dans les équipes affichées. Pendant la sortie, plus aucun choix n'est pris en compte.
export default function TeamPickerDialog({ side, teams, current, opponent, onChoose, onClose }) {
  const titleId = useId();
  const panelId = useId();
  const dialogRef = useRef(null);
  const [kind, setKind] = useState(current.kind);
  const [groupName, setGroupName] = useState(current.group);
  const groups = useMemo(() => groupTeams(teams, kind), [teams, kind]);
  const group = groups.find((g) => g.name === groupName) ?? groups[0];
  const isPresent = useIsPresent(); // faux dès que la modale se ferme, pendant l'animation de sortie
  const reducedMotion = useReducedMotion();

  const searchRef = useRef(null);
  const [query, setQuery] = useState("");
  const deferredQuery = useDeferredValue(query);
  const index = useMemo(() => searchIndex(teams), [teams]);
  const results = useMemo(() => {
    const found = searchTeams(index, kind, deferredQuery);
    return found && { name: "Résultats", sections: [{ name: "Résultats", teams: found }] };
  }, [index, kind, deferredQuery]);
  const shown = results ?? group;
  const count = results ? results.sections[0].teams.length : null;

  const [roll, setRoll] = useState(null); // tirage en cours : { steps, at }
  const pool = useMemo(
    () => drawPool(shown?.sections.flatMap((s) => s.teams) ?? [], current, opponent),
    [shown, current, opponent],
  );
  // Durée du jeton `--am-dialog-ms` ; nulle (fondu compris) si l'utilisateur demande moins d'animations.
  const transition = { duration: reducedMotion ? 0 : 0.28, ease: "easeOut" };

  useLayoutEffect(() => {
    const dialog = dialogRef.current;
    dialog.showModal();
    // Au doigt, le champ ouvrirait le clavier de l'écran par-dessus la grille : la tuile de l'équipe actuelle à la place.
    const tile = dialog.querySelector('[role="tabpanel"] [aria-current="true"]');
    if (window.matchMedia("(pointer: coarse)").matches) tile?.focus();
    else {
      tile?.scrollIntoView({ block: "nearest" });
      searchRef.current.focus();
    }
    return () => dialog.close(); // rend le focus au bouton d'origine
  }, []);

  function choose(team) {
    if (!isPresent) return;
    setRoll(null);
    onChoose(team);
  }

  function drawOne() {
    const steps = isPresent && !roll && drawRoulette(pool, ROLL_STEPS);
    if (!steps) return;
    if (reducedMotion) choose(steps.at(-1));
    else setRoll({ steps, at: 0 });
  }

  // Une tuile à la fois ; la dernière est choisie. Fermer, chercher ou changer d'onglet arrête le tirage.
  useEffect(() => {
    if (!roll || !isPresent) return undefined;
    const timer = setTimeout(() => {
      if (roll.at < roll.steps.length - 1) setRoll({ ...roll, at: roll.at + 1 });
      else onChoose(roll.steps[roll.at]);
    }, ROLL_MS / ROLL_STEPS);
    return () => clearTimeout(timer);
  }, [roll, isPresent, onChoose]);

  function changeQuery(next) {
    setRoll(null);
    setQuery(next);
  }

  function clearQuery() {
    changeQuery("");
    searchRef.current.focus();
  }

  function changeGroup(next) {
    changeQuery("");
    setGroupName(next);
  }

  function changeKind(next) {
    setRoll(null);
    setKind(next);
    setGroupName(next === current.kind ? current.group : null); // null : premier groupe de l'onglet
  }

  return createPortal(
    <dialog
      ref={dialogRef}
      aria-labelledby={titleId}
      // Échap et geste « retour » : la fermeture passe par l'état de l'écran, pour jouer la sortie. Échap est pris au
      // clavier, car le navigateur peut rendre `cancel` non annulable (aucun clic depuis l'ouverture précédente) ; il vide
      // d'abord la recherche.
      onKeyDown={(e) => {
        if (e.key !== "Escape") return;
        e.preventDefault();
        if (query) clearQuery();
        else onClose();
      }}
      onCancel={(e) => {
        e.preventDefault();
        onClose();
      }}
      // Fermeture imposée malgré tout par le navigateur : l'état de l'écran suit.
      onClose={() => {
        if (!dialogRef.current?.open) onClose();
      }}
      className="fixed inset-0 m-0 size-full scheme-dark max-h-none max-w-none overflow-hidden bg-transparent p-0 text-gray-100 sm:p-6 open:grid place-items-center backdrop:bg-transparent"
    >
      <motion.div
        aria-hidden="true"
        onClick={onClose}
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        exit={{ opacity: 0 }}
        transition={transition}
        className="absolute inset-0 bg-black/60 backdrop-blur-sm"
      />
      <motion.div
        initial={{ opacity: 0, y: 16 }}
        animate={{ opacity: 1, y: 0 }}
        exit={{ opacity: 0, y: 16 }}
        transition={transition}
        className="relative flex size-full min-h-0 flex-col overflow-hidden bg-bg/95 sm:h-[85vh] sm:max-w-5xl sm:rounded-hero sm:border sm:border-white/10"
      >
        <header className="flex items-center justify-between gap-3 px-4 pt-3 sm:px-6 sm:pt-5">
          <h2 id={titleId} className="font-display text-xl sm:text-2xl font-bold uppercase tracking-wide text-white">
            {TITLE[side]}
          </h2>
          <button
            type="button"
            onClick={onClose}
            aria-label="Fermer"
            className="grid size-11 shrink-0 place-items-center rounded-full text-gray-300 hover:bg-white/10 hover:text-white focus-visible:outline-2 focus-visible:outline-white"
          >
            <X size={20} aria-hidden="true" />
          </button>
        </header>
        <div className="flex items-center gap-2 px-4 pb-1 pt-3 sm:gap-3 sm:px-6">
          <SearchField
            inputRef={searchRef}
            value={query}
            onChange={changeQuery}
            onClear={clearQuery}
            onDown={() => dialogRef.current.querySelector('[data-tile][tabindex="0"]')?.focus()}
            count={count}
          />
          <button
            type="button"
            onClick={drawOne}
            disabled={!pool.length}
            aria-label={results ? "Équipe aléatoire parmi les résultats" : `Équipe aléatoire : ${group?.name}`}
            className="flex h-11 shrink-0 items-center gap-2 rounded-full border border-white/15 px-4 text-data text-gray-100 hover:bg-white/10 disabled:opacity-40 disabled:hover:bg-transparent focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-white"
          >
            <Dices size={18} aria-hidden="true" />
            Aléatoire{!results && group && <span className="hidden sm:inline">· {group.name}</span>}
          </button>
        </div>
        <PickerTabs kind={kind} onChange={changeKind} panelId={panelId} />
        <div
          id={panelId}
          role="tabpanel"
          aria-labelledby={`${panelId}-${kind}`}
          className="grid min-h-0 flex-1 grid-rows-[auto_minmax(0,1fr)] md:grid-cols-[200px_minmax(0,1fr)] md:grid-rows-1"
        >
          <GroupRail groups={groups} active={group?.name} onChange={changeGroup} dimmed={Boolean(results)} />
          {count === 0 ? (
            <div className="flex min-h-0 flex-col items-center justify-center gap-4 p-6 text-center">
              <p className="max-w-full break-words text-sm text-gray-300">
                {kind === "club" ? "Aucun club" : "Aucune sélection"} pour « {deferredQuery.trim()} ».
              </p>
              <button
                type="button"
                onClick={clearQuery}
                className="min-h-11 rounded-full border border-white/15 px-4 text-data text-gray-100 hover:bg-white/10 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-white"
              >
                Effacer la recherche
              </button>
            </div>
          ) : (
            shown && (
              <TeamGrid
                key={results ? `${kind}/recherche` : `${kind}/${group.name}`}
                group={shown}
                current={current}
                opponent={opponent}
                onChoose={choose}
                showGroup={Boolean(results)}
                spotlight={isPresent ? roll?.steps[roll.at].name : undefined}
              />
            )
          )}
        </div>
      </motion.div>
    </dialog>,
    document.body,
  );
}
