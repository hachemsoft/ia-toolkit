# Spec: les agents de revue seulement au niveau full, une passe unique ailleurs (from intent.md 2026-12-17)

Status: accepted (2026-12-17)

## Objective

Hors du niveau full, un changement à risque est relu en une seule passe par l'agent principal, avec les mêmes six passes.
Au niveau full, ou quand la personne le demande, les relecteurs indépendants de l'ADR 0029 tournent comme aujourd'hui.
Un changement de configuration d'agents garde toujours contribution-auditor.

## Scope and non-goals

Dans le périmètre : la skill `code-review`, `commands/review.md`, `docs/review.md`, `docs/parallel-agents.md`, un ADR
qui amende 0029, `tests/test_security_review.py`, le cas d'éval 26.

Hors périmètre : la définition d'un changement « à risque » (inchangée) ; les six passes et l'échelle de gravité ; les
agents installés par défaut (aucun retiré) ; `/build`, qui ne lance déjà pas la revue dédiée ; silent-failure-hunter
(règle inchangée) ; le critère trop étroit de la ligne « Security review » des cas 26 et 27, traité à part.

## Requirements

**R1 — Qui relit un changement à risque.** `skills/internal/common/code-review/SKILL.md`, section 3 :

- Au niveau full (le niveau du changement, ou `/review full`), ou quand la personne demande des relecteurs indépendants :
  code-reviewer, security-reviewer et doubter, comme en 1.7.0 ; blast-radius au niveau full, comme en 1.7.0.
- Ailleurs, un changement à risque est relu par l'agent principal, en passe unique, les six passes comprises.
- Un changement qui touche la configuration d'agents, quel que soit le niveau : contribution-auditor relit cette
  configuration ; hors full, le reste reste en passe unique.

Acceptance : la skill contient ces trois cas, avec les noms des agents, et n'envoie plus aux relecteurs un changement
standard à risque.

**R2 — Ce que le rapport dit.** La ligne de limites commence par l'une de :

- `Security review: dedicated (<trigger>)` : relecteurs indépendants (full ou demandé) ; `(agent configuration)` quand
  seul contribution-auditor tourne hors full.
- `Security review: in the main pass, at risk (<trigger>)` : changement à risque hors full.
- `Security review: in the main pass (no trigger)` : inchangé.

Pour un changement à risque relu en passe unique, la fin du rapport propose en une ligne de lancer les relecteurs
indépendants. La ligne `Position:` dit alors `not assessed (doubter not run: not full)`.

Acceptance : les trois formes sont dans la skill ; l'offre en une ligne aussi.

**R3 — La commande.** `commands/review.md` ne dit plus qu'un changement à risque part toujours chez les relecteurs : il
renvoie à la skill, dans son budget actuel (moins de 4 000 caractères).

**R4 — La décision écrite.** Un ADR nouveau, `docs/adr/0036-review-agents-at-the-full-level-only.md`, accepté, avec
les chiffres d'E4 et leurs limites ; l'ADR 0029 reçoit une ligne « Amended » qui y renvoie ; l'index
`docs/adr/README.md` le liste. `docs/review.md` et `docs/parallel-agents.md` décrivent la nouvelle règle.

**R5 — Le cas d'éval 26.** Contrat changé exprès : le cas attend `Security review: in the main pass, at risk` ou
`dedicated`, et garde ses deux critères sur le défaut. Son `_doc` dit pourquoi. Le cas 32 (configuration d'agents) ne
change pas.

## Contracts

- La ligne `Security review: …` : lue par les cas d'éval 26, 27 et 32, et par la personne. Une forme ajoutée
  (`in the main pass, at risk (…)`) ; aucune retirée.
- Les agents installés : inchangés. Une installation sans relecteurs se comporte comme avant (« not installed: do its
  pass yourself »).

## Decisions

- Seuil : le niveau full. Raison : E4, mêmes défauts trouvés à −48 à −66 % de tokens ; le niveau full couvre déjà
  production, contrat partagé, modèle de données, irréversible et données personnelles traitées en masse.
- contribution-auditor gardé pour la configuration d'agents : défense contre l'injection d'instructions, non mesurée.
- L'offre d'une ligne plutôt qu'un réglage : la personne garde la main sans option nouvelle.

## Risks

- Défaut subtil manqué en passe unique, surtout sur un modèle faible : non mesuré. Se verrait par une friction ou un
  défaut trouvé plus tard. Retour arrière : version qui remet le texte 1.7.0 de la skill ; rejouer E4 sur un modèle
  faible pour décider.
- Gravité plus basse des mêmes défauts : observée ; atténuée par `at risk (<trigger>)` et l'offre d'une ligne.

## Testing

- `tests/test_security_review.py` : la liste de mots de `test_the_skill_triggers_and_runs_independent_reviewers` suit
  R1 et R2 ; un test nouveau vérifie qu'un changement standard à risque n'est plus confié aux relecteurs, que
  contribution-auditor reste pour la configuration d'agents, et l'offre d'une ligne.
- Budgets : `tests/test_commands.py` (commande), versions (`aikit-version` 1.8.0 de la skill).
- Comportement : E4 rejoué sur le cas 26 avec le texte nouveau, 3 essais, avec l'accord de la personne.

## Open questions

Aucune.
