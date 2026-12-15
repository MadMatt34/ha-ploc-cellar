# Compatibilité et politique de publication

[English version](COMPATIBILITY_AND_RELEASES.md)

Ce document définit la politique de compatibilité et de publication de Ploc Cellar. Depuis l'intégration des cartes Lovelace dans le dépôt backend, **l'intégration Home Assistant est l'unique composant distribué**. Le dépôt frontend privé ne sert qu'au développement des sources et à la production du bundle JavaScript.

## Architecture de distribution

| Élément | Dépôt | Rôle |
|---|---|---|
| Intégration Home Assistant et documentation de référence | [ha-ploc-cellar](https://github.com/MadMatt34/ha-ploc-cellar) | Paquet installé et publié via `HACS` |
| Sources des cartes Lovelace | [ha-ploc-cellar-frontend](https://github.com/MadMatt34/ha-ploc-cellar-frontend) (privé) | Développement, tests et génération du bundle |
| Bundle distribué | `custom_components/ploc_cellar/www/ploc-cellar-card.js` | Artefact frontend inclus dans chaque installation de l'intégration |

Le frontend n'a plus de cycle de publication ou d'installation indépendant. Sa version npm est une métadonnée de développement ; elle ne constitue pas une version installable ni une dépendance runtime séparée.

## État de référence actuellement intégré

| Élément | Version / référence | Source |
|---|---|---|
| Intégration Home Assistant | 0.17.26 | `custom_components/ploc_cellar/manifest.json` |
| Sources frontend | 0.16.15 | Commit `557d79b15111bab9506b144b929b208effbb4a5f` |
| Bundle distribué | Build du commit frontend ci-dessus | `custom_components/ploc_cellar/www/ploc-cellar-card.js` |

La version frontend est conservée à titre de traçabilité du code source. Elle n'est pas une version indépendante à installer. La référence du commit dans le workflow de validation est la preuve automatisée de provenance ; mettre à jour ce tableau et [FRONTEND.fr.md](FRONTEND.fr.md) à chaque remplacement du bundle.

## Versionnement

- La version de l'intégration est définie par `custom_components/ploc_cellar/manifest.json`.
- La version du package frontend dans `package.json` identifie l'état des sources frontend, mais n'est pas la version distribuée aux utilisateurs.
- Une release de l'intégration contient à la fois le backend Python et le bundle frontend présent dans `custom_components/ploc_cellar/www/`.
- La version du bundle et le commit source correspondant doivent être traçables dans [FRONTEND.fr.md](FRONTEND.fr.md) et dans le workflow de validation.

Ne pas présenter les versions npm et intégration comme une paire de versions à installer. La compatibilité utilisateur est celle de la release unique de l'intégration.

## Contrat backend/frontend

Le dépôt backend constitue la référence du contrat public de l'inventaire, décrit dans [BACKEND_CONTRACT.fr.md](BACKEND_CONTRACT.fr.md) et [BACKEND_CONTRACT.md](BACKEND_CONTRACT.md). Le test backend `tests/test_service_contract.py` est la référence exécutable pour la structure de réponse. Les types et assertions TypeScript du dépôt frontend privé reflètent ce contrat consommé par les cartes.

Tout changement de champ, de nullabilité, de sémantique ou de notification doit être coordonné :
1. Modifier l'implémentation backend et le test exact du contrat.
2. Mettre à jour les deux documents linguistiques du contrat dans le dépôt backend.
3. Mettre à jour les types, assertions, consommateurs et tests dans le dépôt frontend privé.
4. Générer le bundle frontend et le reporter dans le dépôt backend.
5. Mettre à jour le commit frontend épinglé dans `.github/workflows/validate.yaml`.
6. Vérifier la CI backend, notamment la comparaison binaire du bundle, ainsi que les validations frontend.
7. Publier une seule release de l'intégration contenant les deux côtés compatibles.

Ne jamais publier un bundle qui consomme une capacité backend absente du code Python livré avec cette même release.

## Procédure de publication

1. Finaliser et valider les changements backend.
2. Dans le dépôt frontend privé, exécuter `npm ci`, `npm run check`, `npm test`, les tests navigateur (`npm run test:e2e`), `npm run build` et `npm run check`:bundle-size. La CI frontend exécute également `npm audit --omit=dev --audit-level=high` et vérifie les artefacts générés.
3. Copier `dist/ploc-cellar-card.js` vers `custom_components/ploc_cellar/www/ploc-cellar-card.js` dans le dépôt backend.
4. Mettre à jour la référence de commit frontend immuable dans `.github/workflows/validate.yaml`. Le secret backend `FRONTEND_READ_TOKEN` permet au workflow de lire le dépôt frontend privé ; il doit rester limité à l'accès en lecture du dépôt source.
5. Vérifier que la comparaison `cmp` de la CI réussit. Elle garantit que le bundle distribué est strictement identique au résultat du build du commit source épinglé.
6. Exécuter toutes les validations backend (`Ruff`, `Pyright`, tests, `Hassfest` et `HACS` lorsque applicable).
7. Créer la release GitHub du dépôt backend. C'est cette release qui contient et distribue le frontend.

Les détails opérationnels du bundle et de l'enregistrement Lovelace sont décrits dans [FRONTEND.fr.md](FRONTEND.fr.md). Les commandes et responsabilités de développement sont dans [DEVELOPMENT.fr.md](DEVELOPMENT.fr.md).

## Portée et limites des contrôles

La comparaison binaire prouve la provenance du bundle par rapport au commit frontend épinglé ; elle ne prouve pas à elle seule que le comportement du frontend est correct. Les tests frontend et backend restent nécessaires. La CI backend ne lance pas un navigateur Home Assistant complet avec le backend et les cartes en fonctionnement : une validation manuelle sur une instance Home Assistant reste recommandée pour les changements d'interface ou de protocole.
