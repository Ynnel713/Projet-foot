import { MotionConfig } from "framer-motion";
import { ArrowLeft, RotateCw } from "lucide-react";
import useMatchSetup from "../../../hooks/useMatchSetup";
import { teamTheme } from "../../../utils/teamTheme";
import SetupActions from "./SetupActions";
import TeamCard, { TeamCardSkeleton } from "./TeamCard";
import VsBadge from "./VsBadge";

// Écran avant-match « face-à-face » de la V2 (chantier ecran-avant-match ; assembleur, AM-04 et AM-05) : deux cartes
// d'équipe, le « VS », la barre d'actions. En aperçu (`/v2?apercu=1`, décision du propriétaire du 03/12/2026) tant que la
// modale de choix (AM-06, AM-07) n'existe pas : l'ancien écran reste celui par défaut. Aucun menu déroulant.
// Le lancement lui-même reste dans `V2Match.jsx` (mêmes appels que l'ancien écran) : `onLaunch(home, away)` reçoit les
// noms des équipes ; `launching`, `progress` et `launchError` en reviennent.
export default function MatchSetup({ onBack, onLaunch, launching, progress, launchError }) {
  const setup = useMatchSetup();
  const { home, away, lineups } = setup;
  const ready = Boolean(home && away);
  const homeColor = ready ? teamTheme(home)["--c1-ui"] : "var(--color-team-fallback)";
  const awayColor = ready ? teamTheme(away)["--c1-ui"] : "var(--color-team-fallback)";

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
              Aperçu : le choix d'une équipe précise arrive avec la modale, aux prochaines étapes du chantier.
            </p>
          </header>

          {setup.lineupError && <p className="text-sm text-red-400">{setup.lineupError}</p>}
          {launchError && <p className="text-sm text-red-400">{launchError}</p>}

          <section
            aria-label="Affiche du match"
            className="flex flex-col gap-4 md:grid md:grid-cols-[minmax(0,1fr)_auto_minmax(0,1fr)] md:items-stretch md:gap-6"
          >
            {setup.error ? (
              // Échec du catalogue (remarque A1 de l'expert à AM-04) : plus de squelettes sans fin, un nouvel essai.
              <div role="alert" className="md:col-span-3 flex flex-col items-center gap-3 rounded-hero border border-white/10 bg-surface p-8 text-center">
                <p className="text-sm text-red-400">{setup.error}</p>
                <button
                  type="button"
                  onClick={setup.retry}
                  className="flex items-center gap-2 min-h-11 rounded-full border border-white/15 px-4 text-data text-gray-100 hover:bg-white/10"
                >
                  <RotateCw size={14} aria-hidden="true" /> Réessayer
                </button>
              </div>
            ) : ready ? (
              <>
                <TeamCard side="home" team={home} lineup={lineups[home.name]} onChange={setup.openPicker} />
                <VsBadge homeColor={homeColor} awayColor={awayColor} />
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

          <SetupActions
            canLaunch={ready && home.name !== away.name}
            canDraw={Boolean(setup.teams?.length)}
            launching={launching}
            progress={progress}
            onLaunch={() => onLaunch(home.name, away.name)}
            onRandom={() => setup.randomize()}
            homeColor={homeColor}
            awayColor={awayColor}
          />
        </div>
      </div>
    </MotionConfig>
  );
}
