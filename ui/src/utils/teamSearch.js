// Recherche d'équipe de l'écran avant-match (chantier ecran-avant-match, AM-03 ; la recherche elle-même au ticket 08).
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
