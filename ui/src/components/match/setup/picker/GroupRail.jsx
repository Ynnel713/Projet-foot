import { useEffect, useRef } from "react";

// Groupes de la modale de choix d'équipe (E07 ; championnats par pays ou continents, ordre du catalogue) : rail vertical
// à partir de 768 px, pastilles qui défilent horizontalement en dessous. Le groupe actif est amené dans la
// partie visible. `dimmed` : une recherche est en cours, elle ignore les groupes ; en choisir un l'efface (modale).
export default function GroupRail({ groups, active, onChange, dimmed }) {
  const activeRef = useRef(null);
  useEffect(() => {
    activeRef.current?.scrollIntoView({ block: "nearest", inline: "center" });
  }, [active]);

  return (
    <nav
      aria-label="Groupes"
      style={{ transitionDuration: "var(--am-hover-ms)" }}
      className={`flex min-w-0 gap-2 overflow-x-auto overscroll-contain px-4 py-3 md:flex-col md:gap-1 md:overflow-x-hidden md:overflow-y-auto md:border-r md:border-white/10 md:px-3 md:py-4 transition-opacity ${dimmed ? "opacity-50" : ""}`}
    >
      {groups.map(({ name }) => {
        const selected = name === active;
        return (
          <button
            key={name}
            ref={selected ? activeRef : null}
            type="button"
            aria-pressed={selected}
            onClick={() => onChange(name)}
            className={`min-h-11 shrink-0 whitespace-nowrap rounded-full border px-4 text-left text-data md:whitespace-normal md:rounded-xl focus-visible:outline-2 focus-visible:-outline-offset-2 focus-visible:outline-white ${
              selected
                ? "border-white/25 bg-white/10 text-white"
                : "border-white/10 text-gray-300 hover:bg-white/5 hover:text-white md:border-transparent"
            }`}
          >
            {name}
          </button>
        );
      })}
    </nav>
  );
}
