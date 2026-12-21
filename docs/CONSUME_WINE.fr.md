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
| `ve` | Référence fournisseur |
| `up` | Prix unitaire |
| `cy` | Devise |
| `oc` | Occasion |
| `ap` | Référence application/choppe |
| `sk` | SKU application |
| `wn` | Numéro de vin application |
| `pu` | URL du produit |

Le serveur PLOUD accepte des collections d’objets dans la requête de synchronisation `POST /sync/exec`. Sa méthode `SyncObjects.AllObjects()` affecte aux objets la référence de cave côté serveur, la date de dernière modification et l’horodatage de synchronisation avant leur sauvegarde. Elle n’affecte pas l’identifiant d’appareil dans cette méthode : le `sid` envoyé par le client reste donc important.

La requête de réponse du serveur exclut les enregistrements dont le `sid` est égal à l’identifiant `Device` de la requête. Une synchronisation suivante avec le même `Device` ne peut donc pas renvoyer les objets envoyés par le client, même avec un snapshot complet (`LastSyncTime=1`).

Une alternative prometteuse à l’application locale manuelle des objets envoyés consiste à effectuer une seconde synchronisation en lecture seule avec un identifiant `Device` de lecture différent et stable. Le serveur utilise le `Device` de la requête comme `CallerId` pour ce filtre ; les objets écrits avec le `sid` habituel de l’intégration ne seraient donc plus exclus. Cette stratégie n’est **pas encore validée** : `Device` est également transmis aux services externes d’authentification et de signature, et leur acceptation d’un identifiant secondaire doit être testée avant de s’appuyer sur cette relecture.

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
- **Version client :** l’APK analysé envoie `Version=703`, tandis que l’intégration envoie actuellement `611`. Le modèle public `SyncRequest`/`RequestBase` du serveur ne déclare aucune propriété `Version`, et le contrôleur de synchronisation n’utilise pas ce champ pour négocier une version. Cette différence ne démontre donc pas, à elle seule, une évolution du protocole filaire. Il faut distinguer la version de l’application cliente du schéma réel de synchronisation et vérifier tout comportement non documenté de la passerelle avant de modifier cette valeur.
- **Types de références :** l’énumération publique du serveur associe toujours `RackItem=112` et `Order=113`. Le modèle `Order` actuel expose aussi des champs au-delà du mouvement de stock minimal (`ve`, `up`, `cy`, `oc`, `ap`, `sk`, `wn`, `pu`) ; leur comportement en cas d’omission ou de valeur par défaut doit être établi à partir de l’Order réellement sérialisé par l’APK avant toute écriture.
- **Filtrage/relecture de ses propres modifications :** ne pas supposer qu'une synchronisation avec le même `Device` renverra les objets envoyés. Tester d'abord si une synchronisation de lecture suivante avec un `Device` différent permet de les récupérer ; si le service d'authentification/de signature rejette cet identifiant, utiliser une stratégie locale de validation/réconciliation rigoureusement testée.
- **Résultats réseau ambigus :** un délai d’attente peut survenir après la sauvegarde par PLOUD mais avant la réception de la réponse par Home Assistant. Réessayer aveuglément avec un nouvel identifiant Order pourrait créer une double consommation. L’implémentation nécessite un identifiant d’opération stable et une stratégie de reprise/réconciliation idempotente démontrée.
- **État local atomique :** ne jamais publier ni persister une consommation partiellement appliquée. L’Order et l’éventuelle mise à jour du RackItem doivent être validés ensemble, en maintenant la cohérence du curseur du coordinateur et des agrégats de stock.
- **Concurrence :** sérialiser une consommation par rapport aux synchronisations et aux autres consommations de la même entrée. Valider le vin et l’emplacement à partir du dernier instantané de cave validé.
- **Gestion des échecs :** une requête rejetée ne doit pas modifier l’inventaire local. Un résultat incertain doit être signalé distinctement et ne doit pas être présenté comme une consommation confirmée.
- **Isolation des entrées :** utiliser exclusivement le jeton, l’identifiant d’appareil, la session HTTP et le coordinateur de l’entrée sélectionnée.
- **Confidentialité :** ne jamais journaliser les identifiants, signatures, corps de requête, identifiants de vin ou de RackItem.

## Étapes d’implémentation

1. Compléter les tests de protocole portant sur la sérialisation des Orders et RackItems et leur acceptation par le serveur.
2. Valider la stratégie de relecture avec un `Device` secondaire, y compris l'authentification externe et la vérification de signature.
3. Ajouter une méthode d’écriture dédiée sans modifier le comportement de synchronisation en lecture seule existant.
4. Ajouter une opération au coordinateur qui sérialise l’action, traite l’accusé de réception du serveur, effectue la relecture validée et persiste atomiquement la cave résultante. N'utiliser une validation/réconciliation locale de secours que si la stratégie de relecture s'avère impossible.
5. Exposer un service Home Assistant pour consommer une bouteille, avec sélection explicite de l’entrée, du vin et un identifiant RackItem facultatif. Si plusieurs RackItems physiques contiennent ce vin et qu'aucun n'est indiqué, rejeter la demande en présentant les emplacements correspondants afin que l'appelant choisisse ; ne jamais en sélectionner un automatiquement. Si le stock n'est associé à aucun RackItem physique, autoriser une consommation avec Order uniquement.
6. Ajouter des tests pour la réussite, les emplacements vides, les vins inconnus, les emplacements ambigus, le stock non localisé, l’historique Orders incomplet, les synchronisations concurrentes, les rejets serveur, les délais d’attente après sauvegarde et la prévention des doublons.
7. Ne pas documenter le service comme disponible tant que la matrice CI complète et les tests de protocole ne sont pas verts.

## Références sources

- [Modèle Order PLOUD](https://github.com/PLOC-app/ploc-ploud-server/blob/62fb1c7c784591434e3548f85bef470c6baccf7f/Ploc.Ploud.Library/Models/Order.cs)
- [Modèle RackItem PLOUD](https://github.com/PLOC-app/ploc-ploud-server/blob/62fb1c7c784591434e3548f85bef470c6baccf7f/Ploc.Ploud.Library/Models/RackItem.cs)
- [SyncObjects PLOUD](https://github.com/PLOC-app/ploc-ploud-server/blob/62fb1c7c784591434e3548f85bef470c6baccf7f/Ploc.Ploud.Library/Models/SyncObjects.cs)
- [Requête de synchronisation Cellar PLOUD](https://github.com/PLOC-app/ploc-ploud-server/blob/62fb1c7c784591434e3548f85bef470c6baccf7f/Ploc.Ploud.Library/Models/Cellar.cs)
- [Service de synchronisation PLOUD](https://github.com/PLOC-app/ploc-ploud-server/blob/62fb1c7c784591434e3548f85bef470c6baccf7f/Ploc.Ploud.Api/Code/Services/SyncService.cs)
- [SDK JavaScript public PLOC](https://github.com/PLOC-app/ploc-app-js-sdk)
