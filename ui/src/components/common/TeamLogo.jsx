import { useState } from "react";
import { clubInitials } from "../../utils/clubInitials";
import { clubLogoUrl } from "../../utils/clubSlug";
import { flagUrl } from "../../utils/flags";

// Logo d'une équipe de l'écran avant-match (chantier ecran-avant-match, AM-03) : vrai logo d'un club
// (public/logos/clubs, voir clubSlug.js), drapeau d'une sélection (flagcdn) ; si l'image manque ou ne charge pas, écusson
// neutre dessiné (bouclier et initiales) -- jamais d'image cassée : l'image reste invisible tant qu'elle n'a pas chargé.
// Apparition : fondu et échelle de 0,92 à 1 en `--am-dialog-ms` (280 ms, coupé sous prefers-reduced-motion). Liseré clair
// autour de la forme (`am-logo-edge`) : un logo sombre reste lisible sur le fond sombre. `alt` vide :
// le nom de l'équipe est toujours écrit à côté. `team` : une équipe du catalogue `/api/v2/teams` ;
// `lazy` : image demandée seulement à l'approche de la zone visible (grille de la modale).
export default function TeamLogo({ team, size = 96, className = "", lazy = false }) {
  const isNation = team.kind === "nation";
  const src = isNation ? flagUrl(team.flag_code, size > 40 ? 160 : 40) : clubLogoUrl(team.name);
  return <LogoImage key={src ?? team.name} src={src} label={team.display_name ?? team.name} wide={isNation} size={size} className={className} lazy={lazy} />;
}

// État de chargement propre à une image : remis à zéro à chaque changement d'équipe (`key` ci-dessus).
function LogoImage({ src, label, wide, size, className, lazy }) {
  const [status, setStatus] = useState(src ? "loading" : "failed");
  const box = { width: size, height: size };

  if (status === "failed") return <Crest label={label} size={size} className={className} />;

  return (
    <span style={box} className={`relative inline-flex items-center justify-center shrink-0 ${className}`}>
      <img
        src={src}
        alt=""
        loading={lazy ? "lazy" : "eager"}
        draggable={false}
        onLoad={() => setStatus("loaded")}
        onError={() => setStatus("failed")}
        style={{ transitionDuration: "var(--am-dialog-ms)" }}
        className={`am-logo-edge max-h-full max-w-full object-contain transition-[opacity,transform] ease-out ${
          wide ? "rounded-md" : ""
        } ${status === "loaded" ? "opacity-100 scale-100" : "opacity-0 scale-[0.92]"}`}
      />
    </span>
  );
}

// Écusson neutre : bouclier sur la couleur de repli, initiales du nom (`clubInitials`, mêmes règles que ClubLogo).
function Crest({ label, size, className }) {
  const initials = clubInitials(label);
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 64 64"
      aria-hidden="true"
      className={`shrink-0 ${className}`}
    >
      <path
        d="M32 4 L56 12 V30 C56 45 46 55 32 60 C18 55 8 45 8 30 V12 Z"
        fill="var(--color-team-fallback)"
        fillOpacity="0.35"
        stroke="rgb(255 255 255 / 0.25)"
        strokeWidth="1.5"
      />
      <text
        x="32"
        y="37"
        textAnchor="middle"
        fontFamily="Barlow Condensed, sans-serif"
        fontWeight="700"
        fontSize={initials.length > 1 ? 18 : 22}
        fill="rgb(255 255 255 / 0.8)"
      >
        {initials}
      </text>
    </svg>
  );
}
