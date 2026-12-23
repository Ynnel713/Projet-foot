// Modale de choix d'équipe de l'écran avant-match (chantier ecran-avant-match, E07) : rangement du catalogue et
// déplacement au clavier dans la grille. Fonctions pures : même entrée, même résultat.

// Groupes d'un type d'équipe (« club » ou « nation »), dans l'ordre du catalogue (`/api/v2/teams` est déjà trié selon la
// spec) : [{ name, sections: [{ name, teams }] }], une section par championnat ou confédération.
export function groupTeams(teams, kind) {
  const groups = new Map();
  for (const team of teams ?? []) {
    if (team.kind !== kind) continue;
    if (!groups.has(team.group)) groups.set(team.group, new Map());
    const sections = groups.get(team.group);
    if (!sections.has(team.subgroup)) sections.set(team.subgroup, []);
    sections.get(team.subgroup).push(team);
  }
  return [...groups].map(([name, sections]) => ({
    name,
    sections: [...sections].map(([section, list]) => ({ name: section, teams: list })),
  }));
}

// Tuile suivante dans une grille de `columns` colonnes dont les sections (de tailles `sizes`) commencent chacune une
// nouvelle ligne ; `index` compte les tuiles de toutes les sections à la suite. Haut et bas gardent la colonne, ou
// prennent la dernière tuile d'une ligne plus courte. Au bord, l'index ne change pas ; touche sans effet : null.
export function nextTile(key, index, columns, sizes) {
  const total = sizes.reduce((sum, n) => sum + n, 0);
  if (key === "Home") return 0;
  if (key === "End") return Math.max(0, total - 1);
  if (key === "ArrowLeft") return Math.max(0, index - 1);
  if (key === "ArrowRight") return Math.min(total - 1, index + 1);
  if (key !== "ArrowUp" && key !== "ArrowDown") return null;

  const rows = []; // [première tuile, nombre de tuiles] de chaque ligne
  let start = 0;
  for (const size of sizes) {
    for (let i = 0; i < size; i += columns) rows.push([start + i, Math.min(columns, size - i)]);
    start += size;
  }
  const row = rows.findIndex(([first, count]) => index >= first && index < first + count);
  const target = rows[row + (key === "ArrowDown" ? 1 : -1)];
  if (row < 0 || !target) return index;
  return target[0] + Math.min(index - rows[row][0], target[1] - 1);
}
