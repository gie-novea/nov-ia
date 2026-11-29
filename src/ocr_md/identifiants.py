"""Contrôle des identifiants et des montants d'un texte reconnu (vérité terrain n° 2 du
28/11/2026) : SIREN (9 chiffres), SIRET (14), IBAN FR (27 caractères), numéro de TVA
intracommunautaire FR, y compris écrits avec des espaces, et montants suivis de « € », « EUR »
ou « euros ».

Un identifiant est invalide si sa clé de contrôle est fausse (formule de Luhn pour le SIREN
et le SIRET, modulo 97 pour l'IBAN, clé de TVA), si sa longueur est fausse (IBAN amputé
d'un groupe), ou si une lettre O, I ou l occupe la place d'un chiffre ; un montant l'est dans
ce dernier cas. Le texte n'est jamais corrigé et la page ne devient pas douteuse
(décision du 29/11/2026) : le Markdown reçoit un repère juste après l'identifiant, le rapport
la liste des pages concernées (colonne `identifiants_a_verifier`) et `_AVERTISSEMENTS.md` une
rubrique « Identifiants à vérifier », sans les numéros. Un identifiant valide n'est jamais
signalé.

Pour limiter les fausses alertes, un SIREN n'est contrôlé qu'après les mots « SIREN » ou
« RCS » ; un SIRET après « SIRET », ou sous sa forme groupée « 123 456 789 00012 ».
"""

import dataclasses
import re

CAUSE_CLE = "clé de contrôle"
CAUSE_LONGUEUR = "longueur"
CAUSE_LETTRE = "lettre O, I ou l au lieu d'un chiffre"
CONFUSIONS = "OoIl"
_EN_CHIFFRE = str.maketrans("OoIl", "0011")
_SIREN_LA_POSTE = "356000000"  # SIRET de La Poste : somme des chiffres multiple de 5


@dataclasses.dataclass(frozen=True)
class Anomalie:
    type: str      # SIREN, SIRET, IBAN, TVA, montant
    cause: str
    debut: int     # position dans le texte contrôlé
    fin: int

    @property
    def repere(self) -> str:
        return f"<!-- identifiant invalide ({self.type}, {self.cause}) : vérifier sur l'original -->"


# ------------------------------------------------------------------------------ clés
def luhn(chiffres: str) -> bool:
    total = 0
    for i, c in enumerate(reversed(chiffres)):
        n = int(c) * (2 if i % 2 else 1)
        total += n - 9 if n > 9 else n
    return total % 10 == 0


def siren_valide(siren: str) -> bool:
    return len(siren) == 9 and siren.isdigit() and luhn(siren)


def siret_valide(siret: str) -> bool:
    if len(siret) != 14 or not siret.isdigit():
        return False
    if siret.startswith(_SIREN_LA_POSTE):
        return luhn(siret) or sum(map(int, siret)) % 5 == 0
    return luhn(siret)


def iban_valide(iban: str) -> bool:
    iban = iban.upper()
    if len(iban) != 27 or not iban.isalnum():
        return False
    reordonne = iban[4:] + iban[:4]
    return int("".join(str(int(c, 36)) for c in reordonne)) % 97 == 1


def cle_tva(siren: str) -> int:
    return (12 + 3 * (int(siren) % 97)) % 97


# ------------------------------------------------------------------------------ repérage
# Suite de chiffres (et de lettres confondues) en groupes séparés par une espace, un point ou
# une espace insécable ; commence par un chiffre. Un groupe suivant contient un chiffre, ou
# n'est fait que de O (« 1 OOO ») : un mot qui suit le numéro (« le », « ou ») n'en est pas.
_GROUPE = r"(?:[0-9OoIl]*[0-9][0-9OoIl]*|[Oo]{2,})(?![A-Za-z])"
_SUITE = re.compile(r"[0-9][0-9OoIl]*(?![A-Za-z])(?:[ .  ]" + _GROUPE + ")*")
_MOT_CLE = re.compile(r"\b(SIRET|SIREN|R\.?\s?C\.?\s?S\.?)(?![A-Za-z])", re.IGNORECASE)
_SIRET_GROUPE = re.compile(r"(?<![0-9A-Za-z])[0-9][0-9OoIl]{2}[  ][0-9OoIl]{3}[  ][0-9OoIl]{3}"
                           r"[  ][0-9OoIl]{5}(?![0-9A-Za-z])")
_GROUPE_FR = re.compile(r"[  ]?([0-9A-Za-z]{1,27})")
_FR = re.compile(r"(?<![A-Za-z0-9])FR(?=[  ]?[0-9OoIl]{2})")
_MONTANT = re.compile(r"(?<![\w,.])([0-9OoIl][0-9OoIl .,  ]*[0-9OoIl])[   ]?"
                      r"(€|EUR\b|[Ee]uros?\b)")


def _brut(texte: str) -> str:
    return re.sub(r"[ .  ]", "", texte)


def _a_confusion(brut: str) -> bool:
    return any(c in CONFUSIONS for c in brut)


def _suite_apres(texte: str, depart: int, fenetre: int = 40):
    """Première suite de chiffres de la même ligne dans les `fenetre` caractères suivants."""
    fin_ligne = texte.find("\n", depart)
    borne = min(len(texte), depart + fenetre, fin_ligne if fin_ligne >= 0 else len(texte))
    m = _SUITE.search(texte, depart, borne)
    if m is None:
        return None
    # une suite qui déborde de la fenêtre est gardée entière
    m2 = _SUITE.match(texte, m.start())
    return m2.start(), m2.end()


def _controle_siren_siret(brut: str) -> tuple[str, str] | None:
    """(type, cause) d'une suite de chiffres annoncée par un mot clé, ou None si elle est
    valide ou d'une longueur trop éloignée de 9 et de 14 (autre numéro). Le type suit la
    longueur : un SIREN donné après le mot « SIRET » est contrôlé comme un SIREN."""
    longueur = len(brut)
    if longueur in (13, 14, 15):
        type_, attendue, valide = "SIRET", 14, siret_valide
    elif longueur in (8, 9, 10):
        type_, attendue, valide = "SIREN", 9, siren_valide
    else:
        return None
    if _a_confusion(brut):
        return type_, CAUSE_LETTRE
    if longueur != attendue:
        return type_, CAUSE_LONGUEUR
    return None if valide(brut) else (type_, CAUSE_CLE)


def _iban_ou_tva(texte: str, debut: int):
    """Identifiant commençant par « FR » en `debut` : (type, cause, fin) ou None."""
    i = debut + 2
    groupes, positions, total = [], [], 0
    while i < len(texte):
        m = _GROUPE_FR.match(texte, i)
        if m is None:
            break
        g = m.group(1)
        # groupes de 4 (IBAN) ; seule exception, TVA écrite « FR44 732829320 »
        if groupes and (total + len(g) > 25 or (len(g) > 4 and not (total == 2 and len(g) == 9))):
            break
        # lettre avant le numéro de compte (après FR, clé, banque et guichet) : un mot qui suit
        if total < 12 and any(c.isalpha() and c not in CONFUSIONS for c in g):
            break
        groupes.append(g)
        total += len(g)
        positions.append(m.end())
        i = m.end()
        if total >= 25:
            break
    brut = "FR" + "".join(groupes)
    fin = positions[-1] if positions else debut + 2
    cles = brut[2:4]
    if len(brut) == 13:  # TVA : FR + clé (2 chiffres) + SIREN
        if not all(c.isdigit() or c in CONFUSIONS for c in brut[2:]):
            return None  # clé alphabétique : non contrôlée
        if _a_confusion(brut[2:]):
            return "TVA", CAUSE_LETTRE, fin
        return None if cle_tva(brut[4:]) == int(cles) else ("TVA", CAUSE_CLE, fin)
    if len(brut) < 18 or not any(c.isdigit() for c in cles):
        return None
    if len(brut) != 27:  # groupe omis ou en trop (le mot suivant peut y avoir été rattaché)
        return "IBAN", CAUSE_LONGUEUR, fin
    if any(c in CONFUSIONS for c in cles + brut[4:14] + brut[-2:]):
        # clés, code banque et code guichet, clé RIB : chiffres seulement
        return "IBAN", CAUSE_LETTRE, fin
    return None if iban_valide(brut) else ("IBAN", CAUSE_CLE, fin)


def _montants(texte: str):
    for m in _MONTANT.finditer(texte):
        nombre = m.group(1)
        morceaux = re.split(r"[   ]", nombre)
        # morceaux de tête sans chiffre (« Il 100 € ») : un mot, pas le montant
        while morceaux and not any(c.isdigit() for c in morceaux[0]):
            morceaux.pop(0)
        if not morceaux:
            continue
        reste = " ".join(morceaux)
        if any(c.isdigit() for c in reste) and _a_confusion(reste):
            debut = m.start(1) + (len(nombre) - len(reste))
            yield Anomalie("montant", CAUSE_LETTRE, debut, m.end())


def controler(texte: str) -> list[Anomalie]:
    """Identifiants et montants invalides du texte, dans l'ordre du texte."""
    trouvees: dict[tuple[int, int], Anomalie] = {}
    couverts: list[tuple[int, int]] = []
    for m in _MOT_CLE.finditer(texte):
        suite = _suite_apres(texte, m.end())
        if suite is None:
            continue
        brut = _brut(texte[suite[0]:suite[1]])
        couverts.append(suite)
        r = _controle_siren_siret(brut)
        if r:
            trouvees[suite] = Anomalie(r[0], r[1], suite[0], suite[1])
    for m in _SIRET_GROUPE.finditer(texte):
        if any(a <= m.start() < b for a, b in couverts):
            continue
        brut = _brut(m.group(0))
        couverts.append((m.start(), m.end()))
        if _a_confusion(brut):
            trouvees[(m.start(), m.end())] = Anomalie("SIRET", CAUSE_LETTRE, m.start(), m.end())
        elif not siret_valide(brut):
            trouvees[(m.start(), m.end())] = Anomalie("SIRET", CAUSE_CLE, m.start(), m.end())
    for m in _FR.finditer(texte):
        r = _iban_ou_tva(texte, m.start())
        couverts.append((m.start(), m.start() + 2))
        if r:
            trouvees[(m.start(), r[2])] = Anomalie(r[0], r[1], m.start(), r[2])
    for a in _montants(texte):
        if not any(x <= a.debut < y for x, y in trouvees):
            trouvees[(a.debut, a.fin)] = a
    return sorted(trouvees.values(), key=lambda a: a.debut)


def annoter(texte: str) -> str:
    """Texte avec le repère de chaque anomalie inséré juste après l'identifiant ou le montant."""
    morceaux, position = [], 0
    for a in controler(texte):
        morceaux += [texte[position:a.fin], " " + a.repere]
        position = a.fin
    return "".join(morceaux) + texte[position:]


def colonne(pages: dict) -> str:
    """Colonne `identifiants_a_verifier` du rapport : « 2 (IBAN, SIRET) ; 3 (montant) »."""
    return " ; ".join(f"{n} ({', '.join(types)})" for n, types in sorted(pages.items()))


def resume(anomalies: list[Anomalie]) -> str:
    """Types et causes, sans le texte des identifiants (journal)."""
    return ", ".join(f"{a.type} ({a.cause})" for a in anomalies)
