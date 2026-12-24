// Recherche d'équipe de l'écran avant-match (chantier ecran-avant-match, AM-03 ; recherche : E08).
// Fonctions pures : même entrée, même résultat.

// Emoji drapeau : indicateurs régionaux (🇫🇷), drapeau noir et suite d'étiquettes des subdivisions (Angleterre, Écosse,
// pays de Galles) -- même famille de points de code que `flags.js`.
const FLAG_EMOJI = /[\u{1F1E6}-\u{1F1FF}\u{1F3F4}\u{E0020}-\u{E007F}]/gu;
// Lettres qu'aucune décomposition Unicode ne ramène à l'ASCII (« Bodø », « Łódź », « Đorđe ») : sans elles, « bodo » ne
// trouverait pas « FK Bodø/Glimt ».
const PLAIN_LETTERS = { ø: "o", æ: "ae", œ: "oe", ß: "ss", đ: "d", ł: "l", ı: "i", þ: "th", ð: "d" };

// Forme de comparaison d'un texte : emoji drapeau retiré, sans diacritiques (NFD), minuscules, espaces réduits.
export function normalize(text) {
  return String(text ?? "")
    .replace(FLAG_EMOJI, " ")
    .normalize("NFD")
    .replace(/\p{M}/gu, "")
    .toLowerCase()
    .replace(/[øæœßđłıþð]/g, (c) => PLAIN_LETTERS[c])
    .replace(/\s+/g, " ")
    .trim();
}

// Mots tapés qui ne sont pas dans le nom affiché. Le propriétaire a validé le 24/12/2026 l'option « Surnoms et noms
// français » et sa liste (recopiée dans la fiche E08). Ajouts de l'E08 : le rattachement d'un nom de ville à tous ses
// clubs, et les noms français de villes absents de cette liste (« Barcelone », « Parme »...). Clé : nom affiché, normalisé.
const ALIASES = {
  "fc barcelona": "barca barcelone",
  "rcd espanyol barcelona": "barcelone",
  "manchester united": "utd",
  "tottenham hotspur": "spurs",
  "wolverhampton wanderers": "wolves",
  "borussia dortmund": "bvb",
  "borussia monchengladbach": "gladbach",
  "stade rennais fc": "rennes",
  "1.fc koln": "cologne",
  "1.fsv mainz 05": "mayence",
  "eintracht frankfurt": "francfort",
  "fc augsburg": "augsbourg",
  "sc freiburg": "fribourg",
  "hamburger sv": "hambourg",
  "sv werder bremen": "breme",
  "club brugge kv": "bruges",
  "cercle brugge": "bruges",
  "kaa gent": "gand",
  "kv mechelen": "malines",
  "kv kortrijk": "courtrai",
  "royal antwerp": "anvers",
  "oud-heverlee leuven": "louvain",
  "ado den haag": "la haye",
  "fc groningen": "groningue",
  "nec nijmegen": "nimegue",
  "sevilla fc": "seville",
  "real betis balompie": "seville",
  "valencia cf": "valence",
  "levante ud": "valence",
  "deportivo a coruna": "la corogne",
  "ssc napoli": "naples",
  "torino fc": "turin",
  "juventus fc": "turin",
  "as roma": "rome",
  "ss lazio": "rome",
  "acf fiorentina": "florence",
  "venezia fc": "venise",
  "genoa cfc": "genes",
  "bologna fc 1909": "bologne",
  "parma calcio 1913": "parme",
  "como 1907": "come",
  "sl benfica": "lisbonne",
  "sporting cp": "lisbonne",
  "casa pia ac": "lisbonne",
  "aek athens": "athenes",
  panathinaikos: "athenes",
  "olympiacos piraeus": "le piree",
  "fc copenhagen": "copenhague",
  "fc basel 1893": "bale",
  "red bull salzburg": "salzbourg",
  "zenit st. petersburg": "saint petersbourg",
  "etats-unis": "usa",
  "rd congo": "rdc",
  "republique tcheque": "tchequie",
  "pays-bas": "hollande",
};

export const ALIASED_NAMES = Object.keys(ALIASES);

const toWords = (normalized) => normalized.split(/[^a-z0-9]+/).filter(Boolean);

// Prépare le catalogue une fois pour toutes : nom normalisé, mots cherchables et initiales de chaque équipe.
export function searchIndex(teams) {
  return (teams ?? []).map((team) => {
    const text = normalize(team.display_name ?? team.name);
    const words = toWords(text);
    return { team, text, words: [...words, ...toWords(ALIASES[text] ?? "")], initials: words.map((w) => w[0]).join("") };
  });
}

// Équipes d'un type (« club » ou « nation ») qui répondent à la recherche : chaque mot tapé commence un mot du nom (ou de
// ses raccourcis), ou la recherche entière donne ses initiales (« psg »). D'abord les noms qui commencent par la
// recherche, puis les autres, dans l'ordre du catalogue. Recherche sans lettre ni chiffre : null (pas de filtre).
export function searchTeams(index, kind, query) {
  const asked = toWords(normalize(query));
  if (!asked.length) return null;
  const start = asked.join(" ");
  const found = index.filter(
    ({ team, words, initials }) =>
      team.kind === kind && (asked.every((a) => words.some((w) => w.startsWith(a))) || (start.length > 1 && initials === start)),
  );
  const first = (entry) => toWords(entry.text).join(" ").startsWith(start);
  return [...found.filter(first), ...found.filter((entry) => !first(entry))].map((entry) => entry.team);
}
