import { useId } from "react";
import { AnimatePresence, motion, useReducedMotion } from "framer-motion";
import TeamLogo from "../../common/TeamLogo";
import { teamTheme } from "../../../utils/teamTheme";

const SIDE_LABEL = { home: "Domicile", away: "Extérieur" };
const CARD =
  "am-halo relative isolate overflow-hidden rounded-hero border border-white/10 bg-surface px-5 py-7 lg:p-8 " +
  "flex flex-col items-center gap-3 text-center min-w-0";
// Nom en 30 px jusqu'à 1024 px, 36 px au-delà, marges réduites en dessous de 1024 px : à 768 px, deux cartes côte à côte
// laissent 247 px au nom, assez pour « MÖNCHENGLADBACH » (226 px en 30 px, mesuré) sans coupure au milieu du mot.
// Logo de 112 px sur mobile, 144 px à partir de 768 px (maquette AM-00) : la taille est imposée par classe, devant le
// style en ligne de TeamLogo.
const LOGO_SIZE = "!size-28 md:!size-36";

// Carte d'une équipe de l'écran avant-match (chantier ecran-avant-match, AM-04 ; jetons AM-00, thème `teamTheme`) :
// logo, côté, nom, formation choisie par le moteur (`/api/v2/lineup`), un seul bouton pour changer d'équipe -- la carte
// elle-même n'est pas cliquable. Changement d'équipe : logo et nom glissent de 12 px en 0,2 s
// (changement immédiat, fondu compris, sous prefers-reduced-motion). `locked` : match en préparation, équipe figée.
export default function TeamCard({ side, team, lineup, onChange, locked }) {
  const labelId = useId();
  const nameId = useId();
  const name = team.display_name ?? team.name;
  const reducedMotion = useReducedMotion();
  return (
    <article aria-labelledby={`${labelId} ${nameId}`} style={teamTheme(team)} className={CARD}>
      <div aria-hidden="true" className="am-stripe absolute inset-x-0 top-0 h-1" />
      <AnimatePresence mode="wait" initial={false}>
        <motion.div
          key={team.name}
          initial={{ opacity: 0, y: 12 }}
          animate={{ opacity: 1, y: 0 }}
          exit={{ opacity: 0, y: -12 }}
          transition={{ duration: reducedMotion ? 0 : 0.2, ease: "easeOut" }}
          className="flex flex-col items-center gap-3 w-full min-w-0"
        >
          <TeamLogo team={team} size={144} className={`am-logo-glow ${LOGO_SIZE}`} />
          <span id={labelId} className="text-caption uppercase tracking-[0.2em] text-gray-400">
            {SIDE_LABEL[side]}
          </span>
          <h2
            id={nameId}
            title={name}
            className="w-full font-display text-[30px] lg:text-4xl leading-[1.1] py-0.5 font-bold uppercase tracking-wide text-white line-clamp-2 break-words"
          >
            {name}
          </h2>
        </motion.div>
      </AnimatePresence>
      <Formation lineup={lineup} />
      <button
        type="button"
        disabled={locked}
        onClick={() => onChange(side)}
        aria-label={`Changer l'équipe (${SIDE_LABEL[side].toLowerCase()})`}
        style={{ transitionDuration: "var(--am-hover-ms)" }}
        className="mt-auto min-h-11 rounded-full border border-white/15 px-4 text-data text-gray-100 transition-colors hover:bg-white/10 disabled:opacity-40 disabled:hover:bg-transparent focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-white"
      >
        Changer d'équipe
      </button>
    </article>
  );
}

// Formation du moteur, ou un squelette tant que `/api/v2/lineup` n'a pas répondu.
function Formation({ lineup }) {
  if (!lineup) {
    return <span aria-hidden="true" className="h-9 w-28 rounded-full bg-white/10 animate-pulse motion-reduce:animate-none" />;
  }
  return (
    <span className="rounded-full border border-white/10 bg-white/5 px-3 py-1 font-display text-lg font-semibold tracking-[0.15em] text-gray-100">
      {lineup.formation}
    </span>
  );
}

// Carte squelette du premier chargement (catalogue : environ 15 s au premier appel après le démarrage de l'API).
export function TeamCardSkeleton({ side }) {
  return (
    <article aria-busy="true" aria-label={`${SIDE_LABEL[side]} : chargement`} className={CARD}>
      <div aria-hidden="true" className="am-stripe absolute inset-x-0 top-0 h-1" />
      <div aria-hidden="true" className="flex flex-col items-center gap-3 w-full animate-pulse motion-reduce:animate-none">
        <span className="size-28 md:size-36 rounded-full bg-white/10" />
        <span className="text-caption uppercase tracking-[0.2em] text-gray-400">{SIDE_LABEL[side]}</span>
        <span className="h-9 w-3/4 rounded-lg bg-white/10" />
        <span className="h-9 w-28 rounded-full bg-white/10" />
        <span className="h-11 w-40 rounded-full bg-white/5" />
      </div>
    </article>
  );
}
