# Action de consommation d’un vin

[English version](CONSUME_WINE.md)

## État

Ce document consigne l’analyse du protocole et les contraintes d’implémentation d’une future action Home Assistant permettant de consommer une bouteille. Il **ne signifie pas qu’une opération d’écriture est déjà implémentée ou activée**.

L’intégration actuelle reste en lecture seule. Sa requête de synchronisation envoie `Objects={}`. Une action de consommation étend volontairement cette frontière ; elle ne doit pas être activée avant validation conjointe de l’écriture distante, de la validation locale et des mécanismes de reprise.

## Modèle de données PLOUD confirmé

Le code source public du serveur PLOUD définit un objet `Order` avec les champs compacts pertinents suivants :

| Champ | Signification |
|---|---|
| `id` | Identifiant de l’objet |
| `sid` | Identifiant de l’appareil |
| `nm` | Nom |
| `tc` / `tm` | Dates de création / dernière modification |
| `tp` | Horodatage de synchronisation en millisecondes |
| `wi` | Référence du vin |
| `in` | Quantité achetée |
| `ot` | Quantité consommée |
| `dt` | Date du mouvement |
| `cm` | Commentaires |

Le serveur PLOUD accepte des collections d’objets dans la requête de synchronisation `POST /sync/exec`. Sa méthode `SyncObjects.AllObjects()` affecte aux objets la référence de cave côté serveur, la date de dernière modification et l’horodatage de synchronisation avant leur sauvegarde. Elle n’affecte pas l’identifiant d’appareil dans cette méthode : le `sid` envoyé par le client reste donc important.

La requête de réponse du serveur exclut les enregistrements dont le `sid` est égal à l’identifiant `Device` de la requête. Le client ne doit donc pas s’attendre à recevoir en retour ses propres objets envoyés.

## Comportement Android confirmé

La commande du bridge Android `consumeWine` résout un RackItem puis appelle sa méthode native `consume()`. Cette méthode efface la référence du vin du RackItem et sauvegarde celui-ci. Le chemin d’appel analysé ne déclenche pas `Order.make()`, n’appelle pas `Wine.updateStock()` et ne décrémente pas directement la quantité de bouteilles du vin.

Une méthode auxiliaire distincte `Order.make(RackItem)` existe dans l’APK, mais sa présence ne prouve pas que la commande `consumeWine` l’appelle. La commande native du bridge représente donc la libération d’un emplacement physique, et non un mouvement comptable démontré.

L’action Home Assistant envisagée est volontairement une opération métier différente et explicite : enregistrer la consommation d’une bouteille sous forme d’Order et, lorsqu’un RackItem physique est sélectionné, libérer cet emplacement dans la même requête d’écriture PLOUD.

## Opération proposée

Une consommation doit être représentée par une seule requête de synchronisation PLOUD contenant :

1. Un nouvel objet `Order` lié au vin sélectionné, avec `in=0` et `ot=1`.
2. Facultativement, la mise à jour d’un `RackItem` existant dont la référence `wi` est effacée, si l’utilisateur a sélectionné un emplacement physique.

L’action ne doit jamais modifier directement `Wine.bo`. L’intégration reconstitue le stock effectif à partir des Orders et des RackItems physiques ; écrire simultanément un Order et une décrémentation brute de la quantité risquerait un double décompte.

Un RackItem ne doit pas être choisi implicitement lorsque plusieurs emplacements physiques contiennent le même vin. Le futur contrat de service devra soit exiger l’identifiant du RackItem dans ce cas, soit rejeter la demande ambiguë. Un vin disposant uniquement de stock non localisé pourra être consommé sans libérer de RackItem.

## Garanties indispensables à l’implémentation

Les points suivants bloquent la publication ; ce ne sont pas de simples améliorations facultatives :

- **Sérialisation exacte :** valider le JSON complet de l’Order, notamment `dt`, `tc`, `tm`, `tp`, `sid`, le format de l’identifiant et la distinction entre champs omis et valeurs nulles. Ne pas déduire les champs natifs manquants de la seule existence d’une méthode auxiliaire dans l’APK.
- **Version du protocole :** l’intégration envoie actuellement la version PLOUD `611` ; l’APK analysé utilisait la version `703`. La compatibilité d’une requête d’écriture avec la version actuelle de l’intégration doit être vérifiée avant toute activation.
- **Filtrage de ses propres modifications :** puisque PLOUD exclut du résultat les objets portant le `sid` appelant, l’intégration doit enregistrer localement les objets envoyés après acceptation par le serveur. Une synchronisation différentielle ou complète ultérieure depuis le même appareil ne peut pas être supposée les renvoyer.
- **Résultats réseau ambigus :** un délai d’attente peut survenir après la sauvegarde par PLOUD mais avant la réception de la réponse par Home Assistant. Réessayer aveuglément avec un nouvel identifiant Order pourrait créer une double consommation. L’implémentation nécessite un identifiant d’opération stable et une stratégie de reprise/réconciliation idempotente démontrée.
- **État local atomique :** ne jamais publier ni persister une consommation partiellement appliquée. L’Order et l’éventuelle mise à jour du RackItem doivent être validés ensemble, en maintenant la cohérence du curseur du coordinateur et des agrégats de stock.
- **Concurrence :** sérialiser une consommation par rapport aux synchronisations et aux autres consommations de la même entrée. Valider le vin et l’emplacement à partir du dernier instantané de cave validé.
- **Gestion des échecs :** une requête rejetée ne doit pas modifier l’inventaire local. Un résultat incertain doit être signalé distinctement et ne doit pas être présenté comme une consommation confirmée.
- **Isolation des entrées :** utiliser exclusivement le jeton, l’identifiant d’appareil, la session HTTP et le coordinateur de l’entrée sélectionnée.
- **Confidentialité :** ne jamais journaliser les identifiants, signatures, corps de requête, identifiants de vin ou de RackItem.

## Étapes d’implémentation

1. Compléter les tests de protocole portant sur la sérialisation des Orders et RackItems et leur acceptation par le serveur.
2. Ajouter une méthode d’écriture dédiée sans modifier le comportement de synchronisation en lecture seule existant.
3. Ajouter une opération au coordinateur qui sérialise l’action, traite l’accusé de réception du serveur, applique localement les objets exacts envoyés et persiste atomiquement la cave résultante.
4. Exposer un service Home Assistant pour consommer une bouteille, avec sélection explicite de l’entrée, du vin et un identifiant RackItem facultatif.
5. Ajouter des tests pour la réussite, les emplacements vides, les vins inconnus, les emplacements ambigus, l’historique Orders incomplet, les synchronisations concurrentes, les rejets serveur, les délais d’attente après sauvegarde et la prévention des doublons.
6. Ne pas documenter le service comme disponible tant que la matrice CI complète et les tests de protocole ne sont pas verts.

## Références sources

- [Modèle Order PLOUD](https://github.com/PLOC-app/ploc-ploud-server/blob/62fb1c7c784591434e3548f85bef470c6baccf7f/Ploc.Ploud.Library/Models/Order.cs)
- [Modèle RackItem PLOUD](https://github.com/PLOC-app/ploc-ploud-server/blob/62fb1c7c784591434e3548f85bef470c6baccf7f/Ploc.Ploud.Library/Models/RackItem.cs)
- [SyncObjects PLOUD](https://github.com/PLOC-app/ploc-ploud-server/blob/62fb1c7c784591434e3548f85bef470c6baccf7f/Ploc.Ploud.Library/Models/SyncObjects.cs)
- [Requête de synchronisation Cellar PLOUD](https://github.com/PLOC-app/ploc-ploud-server/blob/62fb1c7c784591434e3548f85bef470c6baccf7f/Ploc.Ploud.Library/Models/Cellar.cs)
- [Service de synchronisation PLOUD](https://github.com/PLOC-app/ploc-ploud-server/blob/62fb1c7c784591434e3548f85bef470c6baccf7f/Ploc.Ploud.Api/Code/Services/SyncService.cs)
- [SDK JavaScript public PLOC](https://github.com/PLOC-app/ploc-app-js-sdk)
