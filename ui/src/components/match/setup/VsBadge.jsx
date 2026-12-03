// « VS » central de l'écran avant-match (chantier ecran-avant-match, AM-04 ; jeton `am-glass` d'AM-00) : disque en verre
// dépoli de 72 px (96 px à partir de 768 px), entre deux filets dégradés de la couleur d'interface de l'équipe à
// domicile vers celle de l'équipe à l'extérieur -- verticaux entre les cartes côte à côte, horizontaux sur mobile.
// `homeColor`, `awayColor` : `--c1-ui` des deux thèmes (lisibles sur le fond).
export default function VsBadge({ homeColor, awayColor }) {
  const style = {
    "--vs-home": homeColor,
    "--vs-away": awayColor,
    "--vs-mid": `color-mix(in oklab, ${homeColor} 50%, ${awayColor})`,
  };
  const line = "shrink-0 h-px w-12 md:h-14 md:w-px";
  return (
    <div style={style} className="flex flex-row md:flex-col items-center justify-center gap-3 self-center" aria-hidden="true">
      <span className={`${line} bg-[linear-gradient(90deg,transparent,var(--vs-home),var(--vs-mid))] md:bg-[linear-gradient(180deg,transparent,var(--vs-home),var(--vs-mid))]`} />
      <span className="am-glass grid place-items-center size-[72px] md:size-24 rounded-full font-display text-[26px] md:text-[32px] font-bold italic tracking-wider text-white">
        VS
      </span>
      <span className={`${line} bg-[linear-gradient(90deg,var(--vs-mid),var(--vs-away),transparent)] md:bg-[linear-gradient(180deg,var(--vs-mid),var(--vs-away),transparent)]`} />
    </div>
  );
}
