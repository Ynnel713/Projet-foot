import { MotionConfig } from "framer-motion";
import { ArrowLeft } from "lucide-react";
import useMatchSetup from "../../../hooks/useMatchSetup";
import { teamTheme } from "../../../utils/teamTheme";
import TeamCard, { TeamCardSkeleton } from "./TeamCard";
import VsBadge from "./VsBadge";

// Écran avant-match « face-à-face » de la V2 (chantier ecran-avant-match ; assembleur, AM-04) : deux cartes d'équipe et
// le « VS ». En aperçu (`/v2?apercu=1`, décision du propriétaire du 03/12/2026) tant que la modale de choix (AM-06,
// AM-07) et le lancement (AM-05) n'existent pas : l'ancien écran reste celui par défaut. Aucun menu déroulant.
export default function MatchSetup({ onBack }) {
  const setup = useMatchSetup();
  const { home, away, lineups } = setup;
  const ready = Boolean(home && away);

  return (
    <MotionConfig reducedMotion="user">
      <div className="min-h-full px-4 py-4 sm:px-6 sm:py-6">
        <div className="max-w-6xl mx-auto flex flex-col gap-6">
          <button type="button" onClick={onBack} className="flex items-center gap-1 min-h-11 text-data text-gray-400 self-start">
            <ArrowLeft size={14} /> Retour
          </button>
          <header className="flex flex-col gap-1">
            <h1 className="font-display text-3xl md:text-4xl font-bold uppercase tracking-wide text-white">Match amical</h1>
            <p className="text-sm text-gray-400">
              Version 2 (bêta) : moteur physique piloté par les attributs réels des joueurs, l'issue émerge de la simulation.
            </p>
            <p className="text-caption text-gray-500">
              Aperçu : le choix d'équipe et le lancement arrivent aux prochaines étapes du chantier.
            </p>
          </header>

          {setup.error && <p className="text-sm text-red-400">{setup.error}</p>}
          {setup.lineupError && <p className="text-sm text-red-400">{setup.lineupError}</p>}

          <section
            aria-label="Affiche du match"
            className="flex flex-col gap-4 md:grid md:grid-cols-[minmax(0,1fr)_auto_minmax(0,1fr)] md:items-stretch md:gap-6"
          >
            {ready ? (
              <>
                <TeamCard side="home" team={home} lineup={lineups[home.name]} onChange={setup.openPicker} />
                <VsBadge homeColor={teamTheme(home)["--c1-ui"]} awayColor={teamTheme(away)["--c1-ui"]} />
                <TeamCard side="away" team={away} lineup={lineups[away.name]} onChange={setup.openPicker} />
              </>
            ) : (
              <>
                <TeamCardSkeleton side="home" />
                <VsBadge homeColor="var(--color-team-fallback)" awayColor="var(--color-team-fallback)" />
                <TeamCardSkeleton side="away" />
              </>
            )}
          </section>
        </div>
      </div>
    </MotionConfig>
  );
}
