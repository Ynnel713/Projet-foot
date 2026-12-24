import { useState } from "react";
import { clubInitials } from "../../utils/clubInitials";
import { clubLogoUrl } from "../../utils/clubSlug";
import { flagUrl, parseFlaggedName } from "../../utils/flags";

// Écusson du club : vrai logo (public/logos/clubs/<slug>.png, voir clubSlug.js)
// si présent, sinon repli sur le rond d'initiales colorées existant --
// beaucoup de clubs n'ont pas encore de logo déposé, la couverture se
// complète au fil du temps (retour terrain du 28/09/2026).
// Liseré clair autour du logo (`am-logo-edge`, E08), comme à l'avant-match : un logo sombre reste lisible. Le rond est
// porté par le cadre, pour que le liseré suive la forme du logo et non celle du rond.
// Sélection (nom précédé d'un emoji drapeau) : son drapeau, qui remplit le rond (E08) ; sans liseré.
export default function ClubBadge({ clubName, color, size = 56, className = "" }) {
  const [imgFailed, setImgFailed] = useState(false);
  const style = { width: size, height: size };
  const { code, label } = parseFlaggedName(clubName);

  if (!imgFailed) {
    return (
      <span
        style={style}
        className={`inline-flex rounded-full overflow-hidden bg-white/[0.04] border border-white/10 shrink-0 ${className}`}
      >
        <img
          src={code ? flagUrl(code, 160) : clubLogoUrl(clubName)}
          alt={label}
          className={`w-full h-full rounded-full ${code ? "object-cover" : "object-contain am-logo-edge"}`}
          onError={() => setImgFailed(true)}
        />
      </span>
    );
  }

  return (
    <div
      style={{ ...style, backgroundColor: color }}
      className={`rounded-full flex items-center justify-center font-bold text-white shrink-0 ${className}`}
    >
      {clubInitials(label)}
    </div>
  );
}
