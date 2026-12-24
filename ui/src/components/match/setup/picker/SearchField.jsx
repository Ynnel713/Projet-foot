import { Search, X } from "lucide-react";

// Champ de recherche de la modale de choix d'équipe (E08) : loupe, saisie, bouton effacer (44 px). `count` : nombre
// d'équipes trouvées, ou null sans recherche ; il est annoncé aux lecteurs d'écran. Échap est géré par la modale ;
// flèche bas : `onDown`, passer aux résultats sans traverser les onglets et les groupes.
export default function SearchField({ inputRef, value, onChange, onClear, onDown, count }) {
  return (
    <div className="relative min-w-0 flex-1">
      <Search size={18} aria-hidden="true" className="pointer-events-none absolute left-4 top-1/2 -translate-y-1/2 text-gray-400" />
      <input
        ref={inputRef}
        type="search"
        value={value}
        onChange={(e) => onChange(e.target.value)}
        onKeyDown={(e) => {
          if (e.key !== "ArrowDown") return;
          e.preventDefault();
          onDown();
        }}
        aria-label="Rechercher une équipe"
        placeholder="Rechercher…"
        autoComplete="off"
        autoCorrect="off"
        spellCheck={false}
        enterKeyHint="search"
        className="h-11 w-full rounded-full border border-white/15 bg-surface-2 pl-11 pr-12 text-base text-white placeholder:text-gray-400 focus-visible:outline-2 focus-visible:outline-white [&::-webkit-search-cancel-button]:appearance-none"
      />
      {value && (
        <button
          type="button"
          onClick={onClear}
          aria-label="Effacer la recherche"
          className="absolute right-0 top-0 grid size-11 place-items-center rounded-full text-gray-300 hover:text-white focus-visible:outline-2 focus-visible:-outline-offset-2 focus-visible:outline-white"
        >
          <X size={16} aria-hidden="true" />
        </button>
      )}
      <span aria-live="polite" className="sr-only">
        {count == null ? "" : count === 0 ? "Aucune équipe trouvée" : `${count} équipe${count > 1 ? "s" : ""} trouvée${count > 1 ? "s" : ""}`}
      </span>
    </div>
  );
}
