import { useId, useLayoutEffect, useMemo, useRef, useState } from "react";
import { createPortal } from "react-dom";
import { motion, useReducedMotion } from "framer-motion";
import { X } from "lucide-react";
import { groupTeams } from "../../../../utils/teamPicker";
import GroupRail from "./GroupRail";
import PickerTabs from "./PickerTabs";
import TeamGrid from "./TeamGrid";

const TITLE = { home: "Choisir l'équipe à domicile", away: "Choisir l'équipe à l'extérieur" };

// Modale de choix d'équipe de l'écran avant-match (chantier ecran-avant-match, E07) sur l'élément natif `<dialog>` :
// Échap, page inerte derrière et retour du focus au bouton d'origine viennent du navigateur. À monter dans un
// `AnimatePresence`, avec une `key` par ouverture : l'écran la démonte pour la fermer, la sortie est jouée avant, et une
// réouverture pendant la sortie crée une modale neuve au lieu de reprendre celle qui se ferme. Rendue dans `body` : la
// zone qui défile (`main` de AppShell) n'est pas parente de la modale, faire défiler la grille ne la fait donc pas bouger.
// `current` : équipe actuelle du côté choisi ; `opponent` : l'autre, impossible à choisir. Onglet et groupe d'ouverture :
// ceux de l'équipe actuelle.
export default function TeamPickerDialog({ side, teams, current, opponent, onChoose, onClose }) {
  const titleId = useId();
  const panelId = useId();
  const dialogRef = useRef(null);
  const [kind, setKind] = useState(current.kind);
  const [groupName, setGroupName] = useState(current.group);
  const groups = useMemo(() => groupTeams(teams, kind), [teams, kind]);
  const group = groups.find((g) => g.name === groupName) ?? groups[0];
  // Durée du jeton `--am-dialog-ms` ; nulle (fondu compris) si l'utilisateur demande moins d'animations.
  const transition = { duration: useReducedMotion() ? 0 : 0.28, ease: "easeOut" };

  useLayoutEffect(() => {
    const dialog = dialogRef.current;
    dialog.showModal();
    dialog.querySelector('[role="tabpanel"] [aria-current="true"]')?.focus();
    return () => dialog.close(); // rend le focus au bouton d'origine
  }, []);

  function changeKind(next) {
    setKind(next);
    setGroupName(next === current.kind ? current.group : null); // null : premier groupe de l'onglet
  }

  return createPortal(
    <dialog
      ref={dialogRef}
      aria-labelledby={titleId}
      // Échap et geste « retour » : la fermeture passe par l'état de l'écran, pour jouer la sortie. Échap est pris au
      // clavier, car le navigateur peut rendre `cancel` non annulable (aucun clic depuis l'ouverture précédente).
      onKeyDown={(e) => {
        if (e.key !== "Escape") return;
        e.preventDefault();
        onClose();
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
        <PickerTabs kind={kind} onChange={changeKind} panelId={panelId} />
        <div
          id={panelId}
          role="tabpanel"
          aria-labelledby={`${panelId}-${kind}`}
          className="grid min-h-0 flex-1 grid-rows-[auto_minmax(0,1fr)] md:grid-cols-[200px_minmax(0,1fr)] md:grid-rows-1"
        >
          <GroupRail groups={groups} active={group?.name} onChange={setGroupName} />
          {group && (
            <TeamGrid key={`${kind}/${group.name}`} group={group} current={current} opponent={opponent} onChoose={onChoose} />
          )}
        </div>
      </motion.div>
    </dialog>,
    document.body,
  );
}
