# Développement frontend et validation

[English version](DEVELOPMENT.md)

Ce document décrit le développement du frontend Lovelace, conservé dans le dépôt privé [ha-ploc-cellar-frontend](https://github.com/MadMatt34/ha-ploc-cellar-frontend), et son intégration dans le dépôt public backend. Le dépôt backend reste la référence pour la documentation distribuée et les artefacts livrés aux utilisateurs.

## Environnement

Le projet frontend utilise Node.js, npm, TypeScript, Vite et Playwright. Les versions exactes des dépendances sont définies dans `package.json` et `package-lock.json` du dépôt frontend ; ne pas recopier des numéros de version ici, car le lockfile fait foi.

Cloner le dépôt frontend privé puis installer les dépendances :

```sh
npm ci
```

## Validation locale du frontend

Exécuter les contrôles suivants depuis la racine du dépôt frontend :

```sh
npm run check
npm test
npx playwright install chromium
npm run test:e2e
npm run build
npm run check:bundle-size
```

- `npm run check` : vérification TypeScript stricte.
- `npm test` : compilation TypeScript des tests et tests unitaires Node.js.
- `npm run test:e2e` : tests d'interaction navigateur avec Chromium.
- `npm run build` : génération du bundle de production dans `dist/ploc-cellar-card.js`.
- `npm run check:bundle-size` : vérification du budget de taille du bundle de production.

L'installation de Chromium Playwright est nécessaire une fois par environnement local. Ne jamais modifier manuellement le bundle généré : modifier les sources, reconstruire et examiner le résultat.

## Report du bundle dans le dépôt backend

Après validation du frontend :

1. Copier `dist/ploc-cellar-card.js` depuis le dépôt frontend vers `custom_components/ploc_cellar/www/ploc-cellar-card.js` dans le dépôt backend.
2. Épingler le commit source exact (SHA complet, jamais une branche mobile) dans le checkout frontend de `.github/workflows/validate.yaml`.
3. Vérifier que la CI backend peut accéder au dépôt frontend privé au moyen du secret `FRONTEND_READ_TOKEN`.
4. Lancer la CI backend. Le contrôle de provenance compare les deux fichiers octet par octet ; toute différence doit être expliquée et corrigée avant publication.

Le bundle du dépôt backend est le seul artefact frontend distribué. Ne pas publier ni demander aux utilisateurs d'installer le dépôt frontend séparément.

## Responsabilités des CI

La CI du dépôt frontend vérifie les dépendances de production avec `npm audit`, les sources TypeScript, les tests unitaires, les tests navigateur Chromium, la génération des bundles et leur budget de taille. Elle utilise Node.js 22 et 24 pour les contrôles de build, et Node.js 24 pour les tests navigateur. Les workflows du dépôt frontend définissent les détails d'exécution de cette CI.

La CI du dépôt backend valide le code Python avec Ruff et Pyright, exécute les tests avec couverture, exécute Hassfest et HACS lorsque applicable, puis vérifie que le bundle commité correspond au build du commit frontend épinglé.

Les secrets GitHub ne sont pas transmis aux workflows de pull requests provenant de forks. Dans ce cas, l'étape qui récupère le dépôt frontend privé peut être indisponible ; cela relève des restrictions de sécurité GitHub et ne doit pas être contourné en exposant un jeton.

## Organisation et règles de contribution

- Les sources, tests frontend et ressources de développement restent dans le dépôt frontend privé.
- Les tests backend et le test exécutable du contrat public restent dans le dépôt backend.
- Toute modification du service d'inventaire ou du protocole de synchronisation doit suivre [BACKEND_CONTRACT.fr.md](BACKEND_CONTRACT.fr.md).
- Toute évolution du bundle doit mettre à jour [FRONTEND.fr.md](FRONTEND.fr.md) si sa provenance, son mode d'enregistrement ou son emplacement change.
- Toute modification du processus de publication doit être répercutée dans [COMPATIBILITY_AND_RELEASES.fr.md](COMPATIBILITY_AND_RELEASES.fr.md).
- Les documentations de référence destinées aux utilisateurs sont maintenues dans le dépôt backend, en français et en anglais. Le dépôt frontend ne doit pas devenir une seconde source documentaire concurrente.

## Limites de validation

Les CI séparées valident les contrôles déclarés dans chaque dépôt. La comparaison binaire confirme la provenance du bundle, mais ne remplace pas un test manuel sur une instance Home Assistant réelle, notamment après un changement d'interface, d'enregistrement Lovelace ou de protocole WebSocket.
