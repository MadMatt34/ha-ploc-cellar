# Intégration du frontend Lovelace

[English version](FRONTEND.md)

Les cartes Lovelace Ploc Cellar sont incluses dans l'intégration Home Assistant. Aucun dépôt frontend séparé ni ressource JavaScript externe n'est à installer.

## Fichier distribué

- Fichier : `custom_components/ploc_cellar/www/ploc-cellar-card.js`
- URL de ressource : `/ploc_cellar/ploc-cellar-card.js`
- Type de ressource Lovelace : `module`

Au démarrage, l'intégration enregistre le chemin statique et, lorsque Lovelace utilise le mode de stockage, crée la ressource Lovelace. L'enregistrement est idempotent : une ressource existante ayant la même URL est réutilisée et son type est corrigé si nécessaire. La ressource est globale à l'installation Lovelace et n'est pas liée à une entrée de configuration particulière ; le déchargement d'une cave ne supprime donc pas une ressource utilisée par d'autres tableaux de bord.

## Mode YAML

Lorsque les ressources Lovelace sont configurées en YAML, Home Assistant expose une collection en lecture seule. L'intégration ne modifie pas l'état interne de Lovelace et journalise un avertissement. Ajouter alors cette entrée à la liste `resources:` de la configuration Lovelace :

```yaml
resources:
  - url: /ploc_cellar/ploc-cellar-card.js
    type: module
```

## Source et provenance du bundle

Les sources TypeScript, les tests et la configuration de build sont conservés dans le dépôt privé [ha-ploc-cellar-frontend](https://github.com/MadMatt34/ha-ploc-cellar-frontend). Le bundle compilé est copié dans le dépôt backend, qui est le seul dépôt distribué aux utilisateurs.

Le bundle actuellement intégré correspond à la version frontend `0.16.15`, issue du commit immuable [`557d79b15111bab9506b144b929b208effbb4a5f`](https://github.com/MadMatt34/ha-ploc-cellar-frontend/commit/557d79b15111bab9506b144b929b208effbb4a5f).

Le workflow [`.github/workflows/validate.yaml`](../.github/workflows/validate.yaml) récupère ce commit précis et compare son fichier `dist/ploc-cellar-card.js` avec le bundle du dépôt backend au moyen de `cmp`. La comparaison est octet par octet : elle garantit que l'artefact distribué provient bien du commit source déclaré.

Après chaque évolution frontend :
1. Construire le frontend depuis le dépôt privé.
2. Copier le bundle généré vers `custom_components/ploc_cellar/www/ploc-cellar-card.js`.
3. Mettre à jour le SHA complet du commit frontend épinglé dans le workflow.
4. Vérifier que la CI backend passe la comparaison de provenance.

Le checkout du dépôt privé utilise le secret GitHub Actions `FRONTEND_READ_TOKEN`, limité à la lecture du dépôt frontend. Les secrets ne sont pas disponibles aux workflows de pull requests provenant de forks.

## Publication

Le bundle frontend est publié avec le backend dans une seule release de l'intégration. Il ne faut ni publier une release frontend séparée à destination des utilisateurs, ni demander l'installation d'une ressource Lovelace depuis le dépôt frontend.

La procédure complète est décrite dans [COMPATIBILITY_AND_RELEASES.fr.md](COMPATIBILITY_AND_RELEASES.fr.md), et les commandes de développement dans [DEVELOPMENT.fr.md](DEVELOPMENT.fr.md).
