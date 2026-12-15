# Documentation technique

[English version](README.md)

Ce répertoire rassemble la documentation d'implémentation et de maintenance de l'intégration Home Assistant Ploc Cellar. Les README à la racine sont consacrés à l'installation, à la configuration et à l'utilisation.

## Architecture et cycle de vie

| Document | Contenu |
|---|---|
| [Architecture et cycle de vie](ARCHITECTURE.fr.md) | Entrées de configuration, authentification, coordinateur, synchronisation, notifications et stockage |
| [Architecture and lifecycle](ARCHITECTURE.md) | English version |
| [Algorithmes d'inventaire](ALGORITHMS.fr.md) | Règles détaillées de reconstruction du stock, diagnostics, synchronisation et persistance |
| [Inventory algorithms](ALGORITHMS.md) | English version of the algorithm specification |
| [Correspondance des champs PLOUD](PLOUD_FIELD_MAPPING.fr.md) | Correspondance des collections et champs PLOUD avec le modèle local |
| [PLOUD field mapping](PLOUD_FIELD_MAPPING.md) | English version |
| [Contrat backend](BACKEND_CONTRACT.fr.md) | Contrat public de la réponse d'inventaire, événement de synchronisation et notification WebSocket du frontend |
| [Backend contract](BACKEND_CONTRACT.md) | English version |
| [Intégration du frontend Lovelace](FRONTEND.fr.md) | Bundle JavaScript intégré, enregistrement de la ressource et distribution du frontend |
| [Lovelace frontend integration](FRONTEND.md) | English version |
| [Compatibilité et politique de publication](COMPATIBILITY_AND_RELEASES.fr.md) | Versions prises en charge, coordination backend/frontend et publication de l'intégration |
| [Compatibility and release policy](COMPATIBILITY_AND_RELEASES.md) | English version |
| [Développement et validation](DEVELOPMENT.fr.md) | Processus de développement, responsabilités des CI et génération du bundle |
| [Development and validation](DEVELOPMENT.md) | English version |
| [Stratégie de tests](TESTS.fr.md) | Organisation des tests, couverture et commandes locales |
| [Test strategy](TESTS.md) | English version |

## Contrat et responsabilité des dépôts

Le dépôt backend constitue la référence pour le contrat de l'intégration distribuée et sa documentation technique :

- L'implémentation backend et le test tests/test_service_contract.py définissent et vérifient la réponse réelle du service.
- BACKEND_CONTRACT.md et BACKEND_CONTRACT.fr.md documentent le contrat public de la réponse d'inventaire, l'événement de synchronisation et la notification WebSocket du frontend.
- Le dépôt privé [ha-ploc-cellar-frontend](https://github.com/MadMatt34/ha-ploc-cellar-frontend) contient les sources Lovelace, les tests frontend et le processus de build. Ses types et tests TypeScript reflètent le contrat backend ; ils ne remplacent ni l'implémentation backend ni la documentation de référence.

Lorsqu'un champ public de réponse ou le comportement d'une notification change, mettre à jour l'implémentation backend, les tests de contrat et les deux versions linguistiques de la documentation, puis coordonner les changements frontend et reconstruire le bundle. Consulter la [politique de compatibilité et de publication](COMPATIBILITY_AND_RELEASES.fr.md).

## Règles éditoriales

- Les README racine contiennent les informations destinées aux utilisateurs.
- Les documents de ce répertoire décrivent les détails techniques et les règles de maintenance.
- Le contrat distribué est documenté dans ce dépôt ; le dépôt frontend privé en est le miroir pour le développement frontend.
- Chaque document d'information possède une version anglaise et une version française. Les deux versions doivent rester cohérentes.
