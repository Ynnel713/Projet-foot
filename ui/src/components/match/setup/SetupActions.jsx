import { useState } from "react";
import { motion } from "framer-motion";
import { Dices } from "lucide-react";

// Barre d'actions de l'écran avant-match (chantier ecran-avant-match, AM-05 ; jetons AM-00, `docs/DESIGN.md`) :
// « LANCER LE MATCH » (ivoire, 56 px, jamais sur deux lignes ; au survol, liseré aux couleurs des deux équipes et
// élévation de 2 px ; pendant la préparation, la progression remplit le bouton) et « Équipes aléatoires » (contour, dé
// qui tourne d'un tour en `--am-roll-ms`). Sur mobile, le bouton principal passe en pleine largeur au-dessus du tirage.
// `progress` : part du tampon de démarrage déjà calculée (%), ou null ; `homeColor`, `awayColor` : `--c1-ui` des équipes.
export default function SetupActions({ canLaunch, canDraw, launching, progress, onLaunch, onRandom, homeColor, awayColor }) {
  const [turns, setTurns] = useState(0);
  const percent = launching && progress != null ? Math.min(100, Math.max(0, progress)) : 0;
  // Annonce aux lecteurs d'écran par paliers de 25 % (pas à chaque image calculée).
  const announced = launching ? `Préparation du match : ${Math.floor(percent / 25) * 25} %` : "";

  return (
    <div className="flex flex-col-reverse md:flex-row items-stretch md:items-center justify-center gap-4">
      <button
        type="button"
        disabled={!canDraw || launching}
        onClick={() => {
          setTurns((n) => n + 1);
          onRandom();
        }}
        style={{ transitionDuration: "var(--am-hover-ms)" }}
        className="flex items-center justify-center gap-2 h-12 px-5 rounded-cta border border-white/20 text-sm text-gray-100 whitespace-nowrap transition-colors hover:bg-white/10 disabled:opacity-40 disabled:hover:bg-transparent focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-white"
      >
        <motion.span
          aria-hidden="true"
          className="inline-flex"
          animate={{ rotate: turns * 360 }}
          transition={{ duration: 0.5, ease: "easeInOut" }}
        >
          <Dices size={18} />
        </motion.span>
        Équipes aléatoires
      </button>

      <button
        type="button"
        disabled={!canLaunch || launching}
        aria-busy={launching}
        onClick={onLaunch}
        style={{ "--home-ui": homeColor, "--away-ui": awayColor, transitionDuration: "var(--am-hover-ms)" }}
        className={`group relative overflow-hidden h-14 w-full md:w-auto px-4 md:px-10 rounded-cta font-display text-xl font-bold uppercase tracking-[0.12em] md:tracking-[0.18em] whitespace-nowrap text-kickoff-ink transition-[transform,box-shadow] focus-visible:outline-2 focus-visible:outline-offset-4 focus-visible:outline-white ${
          launching ? "bg-kickoff/60" : "bg-kickoff"
        } ${
          launching || !canLaunch
            ? "disabled:opacity-40 aria-busy:opacity-100"
            : "hover:-translate-y-0.5 hover:[box-shadow:0_0_0_2px_var(--color-bg),-3px_0_0_4px_var(--home-ui),3px_0_0_4px_var(--away-ui)]"
        }`}
      >
        {launching && (
          <span
            aria-hidden="true"
            className="absolute inset-y-0 left-0 bg-kickoff transition-[width] duration-500 ease-out"
            style={{ width: `${percent}%` }}
          />
        )}
        <span className="relative">{launching ? `Préparation… ${percent} %` : "Lancer le match"}</span>
      </button>
      <span aria-live="polite" className="sr-only">
        {announced}
      </span>
    </div>
  );
}
