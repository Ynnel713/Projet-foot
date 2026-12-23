import { useState } from "react";
import { nextTile } from "../../../../utils/teamPicker";
import TeamTile from "./TeamTile";

// Grille d'un groupe de la modale de choix d'équipe (E07), seule zone qui défile. Une seule tuile est atteinte par Tab
// (tabindex itinérant) : l'équipe actuelle si elle est dans le groupe, sinon la première ; flèches, Origine et Fin
// passent de l'une à l'autre (`nextTile`). Sous-titres seulement si le groupe a plusieurs sections (Angleterre).
// À monter avec une `key` par groupe : la tuile active et le défilement repartent du début.
export default function TeamGrid({ group, current, opponent, onChoose }) {
  const all = group.sections.flatMap((s) => s.teams);
  const [active, setActive] = useState(() => Math.max(0, all.findIndex((t) => t.name === current.name)));

  function onKeyDown(e) {
    const grid = e.currentTarget.querySelector("[data-grid]");
    const columns = getComputedStyle(grid).gridTemplateColumns.split(" ").length;
    const next = nextTile(e.key, active, columns, group.sections.map((s) => s.teams.length));
    if (next == null) return;
    e.preventDefault();
    setActive(next);
    e.currentTarget.querySelectorAll("[data-tile]")[next].focus();
  }

  return (
    <div onKeyDown={onKeyDown} className="min-h-0 overflow-y-auto overscroll-contain px-4 pb-6 pt-1 md:py-4 sm:px-6">
      {group.sections.map((section) => (
        <section key={section.name} aria-label={section.name} className="mb-6 last:mb-0">
          {group.sections.length > 1 && (
            <h3 className="mb-3 text-caption uppercase tracking-[0.2em] text-gray-400">{section.name}</h3>
          )}
          <div data-grid className="grid grid-cols-[repeat(auto-fill,minmax(112px,1fr))] gap-3">
            {section.teams.map((team) => {
              const index = all.indexOf(team);
              return (
                <TeamTile
                  key={team.name}
                  team={team}
                  isCurrent={team.name === current.name}
                  isOpponent={team.name === opponent.name}
                  tabIndex={index === active ? 0 : -1}
                  onFocus={() => setActive(index)}
                  onChoose={onChoose}
                />
              );
            })}
          </div>
        </section>
      ))}
    </div>
  );
}
