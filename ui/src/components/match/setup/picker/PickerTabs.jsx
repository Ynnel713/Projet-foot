const TABS = [
  { kind: "club", label: "Clubs" },
  { kind: "nation", label: "Sélections" },
];

// Onglets de la modale de choix d'équipe (E07) : un seul atteint par Tab, flèches gauche et droite pour passer à l'autre
// (activation immédiate). `panelId` : zone commandée ; l'id de chaque onglet (`<panelId>-<type>`) la nomme.
export default function PickerTabs({ kind, onChange, panelId }) {
  function onKeyDown(e) {
    const step = { ArrowRight: 1, ArrowLeft: -1 }[e.key];
    if (!step) return;
    e.preventDefault();
    const next = (TABS.findIndex((t) => t.kind === kind) + step + TABS.length) % TABS.length;
    onChange(TABS[next].kind);
    e.currentTarget.children[next].focus();
  }

  return (
    <div role="tablist" aria-label="Type d'équipe" onKeyDown={onKeyDown} className="flex gap-6 border-b border-white/10 px-4 sm:px-6">
      {TABS.map((tab) => {
        const selected = tab.kind === kind;
        return (
          <button
            key={tab.kind}
            id={`${panelId}-${tab.kind}`}
            type="button"
            role="tab"
            aria-selected={selected}
            aria-controls={panelId}
            tabIndex={selected ? 0 : -1}
            onClick={() => onChange(tab.kind)}
            className={`-mb-px min-h-11 border-b-2 px-1 font-display text-lg font-semibold uppercase tracking-wider focus-visible:outline-2 focus-visible:-outline-offset-2 focus-visible:outline-white ${
              selected ? "border-kickoff text-white" : "border-transparent text-gray-400 hover:text-gray-100"
            }`}
          >
            {tab.label}
          </button>
        );
      })}
    </div>
  );
}
