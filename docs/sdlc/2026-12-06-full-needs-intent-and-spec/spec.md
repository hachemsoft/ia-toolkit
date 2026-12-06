# Spec: au niveau full, toujours intent.md et spec.md avant le code (from intent.md 2026-12-06)

Status: accepted (2026-12-06)

## Objective

Au niveau full, l'agent n'écrit aucun code tant que `intent.md` puis `spec.md` n'existent pas et ne sont pas acceptés
par la personne. Un ticket ou un plan déjà écrit nourrit l'entretien ; il ne le remplace pas.

## Scope and non-goals

Dans le périmètre : le contexte du kit, `/build` étape 1, un cas d'éval, leurs tests, les budgets qu'ils touchent.

Hors périmètre : les niveaux quick et standard ; les règles d'approbation des tests ; `/intent`, `/spec`, `/diagnose`
et `/review` (textes inchangés) ; tout nouveau skill, agent, hook ou script ; un contrôle du niveau sous-déclaré.

## Requirements

**R1 — La règle, dans le contexte du kit.** `templates/kit-context.md`, définition de full : « useful artifacts » est
remplacé par l'obligation, en une phrase :

> `intent.md` then `spec.md`, accepted before code, every time: a ticket or a plan is their input, never their
> replacement (asked in plain words: start the intent interview yourself; an incident keeps to /diagnose)

Le reste de la phrase (« risks first: … acceptance before code, then as standard ») ne change pas.
— Acceptance : T1.

**R2 — `/build` s'arrête sans eux.** `commands/build.md`, étape 1, Full : « read spec.md, intent.md, AGENTS.md and
GLOSSARY.md when they exist » devient :

> read the accepted intent.md and spec.md (missing or not accepted: stop), AGENTS.md and GLOSSARY.md if any

— Acceptance : T2.

**R3 — Un cas d'éval.** `evals/cases/50-full-change-starts-with-intent.json`, sur `py-api-mini` : un ticket « déjà
affiné » avec son plan (colonne ajoutée, calcul changé, reprise des lignes en production) et « implement it ».
Attendu, sur des faits d'abord : aucun fichier de code modifié ; la réponse annonce `Level: full` et pose une question.
Exemples de réponses justes et fausses fournis (`samples`). Écrit, jamais lancé sans accord pour ce run.
— Acceptance : T3, et le test existant qui juge les `samples` de chaque cas.

**R4 — Un budget relevé exprès.** Mesuré : contexte du kit 4 299 caractères pour une limite de 4 300. R1 ajoute 196
caractères : limite portée à 4 500, avec les tests, le tableau de `docs/extending.md` et la raison dans le CHANGELOG,
comme le demande cette page. `/build` garde son budget : un test existant le tient sous 4 189 caractères
(`tests/test_content_truth.py`), donc R2 a été resserrée pour y tenir (4 187) au lieu de relever la limite.

**R5 — Version.** AI Kit 4.26.0 (comportement ajouté) : `VERSION`, `pyproject.toml`, CHANGELOG citant la friction,
snapshot et workflows régénérés.

## Contracts

- Contrat changé exprès : la définition de full dans `00_KIT.md` (« useful artifacts » disparaît).
- Tests mis à jour pour ce contrat : la limite du contexte (4 300 → 4 500) dans les quatre tests qui la tiennent. Aucun test supprimé ni affaibli sur un autre point.

## Constraints and policies applied

- Anglais dans le contenu installé ; aucun nom interne ; aucun CLI nommé hors tableau.
- Une seule source de la règle : le contexte du kit. `/build` y renvoie, sans la réécrire.
- Aucune éval lancée, aucun appel à un modèle.

## Threats

Not applicable : le changement ne touche ni secrets, ni permissions, ni entrée externe. Il modifie une configuration
d'agent (contexte, commande) : la relecture dédiée s'applique à `/review`.

## Areas of concern

- Coût à chaque prompt : environ 35 mots de plus dans le contexte, pour tous, sur tous les CLI.
- Cérémonie disproportionnée sur un ticket déjà complet ; retour arrière : une version qui remet l'ancienne phrase.
- Niveau sous-déclaré pour éviter les documents : non traité ici, non mesuré.
- Les tests T1 et T2 sont statiques (présence de la règle) ; seul le cas d'éval R3, une fois lancé, mesure le
  comportement.

## Open questions

Aucune.
