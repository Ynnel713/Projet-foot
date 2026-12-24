import { useEffect, useRef } from "react";
import TeamLogo from "../../../common/TeamLogo";
import { teamTheme } from "../../../../utils/teamTheme";

// Mini-carte d'une équipe dans la modale de choix (E07) : logo, nom sur deux lignes au plus, bordure à la couleur du
// club au survol et sur l'équipe actuelle. Adversaire : grisé, `aria-disabled` plutôt que `disabled`, pour que les
// flèches puissent le traverser et qu'un lecteur d'écran dise pourquoi il n'est pas proposé.
// `groupLabel` : groupe de l'équipe, pendant une recherche ; `highlighted` : tuile éclairée par le tirage au hasard (E08).
export default function TeamTile({ team, isCurrent, isOpponent, tabIndex, onFocus, onChoose, groupLabel, highlighted }) {
  const ref = useRef(null);
  useEffect(() => {
    if (highlighted) ref.current.scrollIntoView({ block: "nearest" });
  }, [highlighted]);
  return (
    <button
      ref={ref}
      type="button"
      data-tile
      aria-current={isCurrent ? "true" : undefined}
      aria-disabled={isOpponent || undefined}
      tabIndex={tabIndex}
      onFocus={onFocus}
      onClick={() => {
        if (!isOpponent) onChoose(team);
      }}
      title={team.display_name}
      style={{ ...teamTheme(team), transitionDuration: highlighted ? "0ms" : "var(--am-hover-ms)" }}
      className={`flex min-w-0 flex-col items-center gap-2 rounded-2xl border p-3 text-center transition-[transform,background-color,border-color] focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-white ${
        highlighted
          ? "border-kickoff bg-surface-3 ring-2 ring-kickoff"
          : `bg-surface-2 ${isCurrent ? "border-(--c1-ui) ring-1 ring-(--c1-ui)" : "border-white/5"}`
      } ${isOpponent ? "cursor-not-allowed opacity-45" : "hover:-translate-y-0.5 hover:border-(--c1-ui) hover:bg-surface-3"}`}
    >
      <TeamLogo team={team} size={56} lazy />
      <span className="line-clamp-2 w-full break-words text-data leading-tight text-gray-100">{team.display_name}</span>
      {groupLabel && <span className="text-caption text-gray-400">{groupLabel}</span>}
      {isOpponent && <span className="text-caption text-gray-300">Adversaire</span>}
    </button>
  );
}
