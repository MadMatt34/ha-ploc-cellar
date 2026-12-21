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

Une stratégie de relecture plus directe permet de conserver le `Device` authentifié habituel : garder la valeur `Device` courte actuelle dans la requête (et donc dans le mécanisme de signature/authentification existant), mais affecter un `sid` distinct, stable et namespacé à chaque objet écrit par Home Assistant. Le code source public montre que `SyncObjects.AllObjects()` actualise les horodatages côté serveur, mais ne remplace pas `DeviceIdentifier`/`sid`. Le filtre de réponse compare le `sid` de chaque objet au `Device` de la requête, et non au `sid` transmis dans l’objet. Un objet écrit avec un marqueur d’origine Home Assistant distinct devrait donc pouvoir être inclus dans la réponse de cette même requête d’écriture. C’est la stratégie privilégiée : elle évite d’inventer une seconde identité d’appareil authentifiée. Elle reste **à valider sur la passerelle PLOUD déployée**. Le filtre `tp >= LastSyncTime` reste également actif ; les décalages d’horloge et l’affectation de l’horodatage côté serveur doivent donc être couverts par des tests d’intégration.
### Curseur de relecture et détails transactionnels

Le serveur exécute l’écriture et la collecte de la réponse sous le même verrou de synchronisation propre à la cave. Dans le code inspecté, ApplyAndCollectAsync() appelle SyncObjects.AllObjects(), sauvegarde ensuite la collection via un unique appel cellar.SaveAsync(ploudObjectsToUpdate), puis seulement après appelle GetSyncObjectsAsync(). AllObjects() affecte à chaque objet envoyé une même date UTC de dernière modification et une même valeur tp en millisecondes, calculées côté serveur ; cette méthode ne remplace pas sid. Le code source constitue donc un indice solide que l’Order et le RackItem envoyés ensemble sont sauvegardés avant la lecture de la réponse, dans la même opération de synchronisation. Les garanties exactes de transaction de la base doivent néanmoins être vérifiées sur la passerelle déployée.

La requête de relecture applique deux filtres indépendants : tp >= LastSyncTime et sid != Device. Le marqueur d’origine distinct traite le second. Il ne résout pas le premier : l’intégration HA calcule actuellement son curseur à partir de l’horloge locale au début de la synchronisation, tandis que PLOUD horodate les objets avec l’horloge du serveur. Si l’horloge HA est en avance sur celle du serveur PLOUD, un objet qui vient d’être enregistré peut avoir un tp < LastSyncTime et être absent de la réponse.

Pour une opération d’écriture, une relecture conservatrice avec LastSyncTime=1 est la seule solution étayée par le code source pour éliminer cette course d’horodatage sans seconde identité Device. Sa réponse est en pratique un delta très large contenant tous les objets dont le sid est différent du Device de la requête ; ce n’est pas un snapshot complet faisant autorité, car les objets portant le Device habituel restent exclus. Il faut donc l’appliquer sur la cave locale déjà validée, jamais sur un nouvel objet Cellar() vide, et ne jamais la traiter comme un snapshot complet ni vider des collections locales. Le volume de réponse et le coût de traitement peuvent augmenter ; la limite de taille de réponse et les validations des deltas doivent rester actives. Une fenêtre de relecture plus courte ne pourra être qu’une optimisation après établissement d’une borne maximale de décalage d’horloge ; une durée arbitraire ne garantit pas la correction.

La fonction actuelle async_sync() calcule son prochain curseur à partir de l’horodatage local de début de requête. Une méthode dédiée à l’écriture ne doit pas réutiliser aveuglément ce comportement pour prétendre que les objets ont été relus. Avant de faire progresser le curseur persistant, elle doit vérifier que l’Order attendu et l’éventuel RackItem sont effectivement présents dans la réponse et que le modèle candidat est cohérent. Le curseur doit rester monotone et la persistance locale doit valider ensemble le snapshot candidat et le curseur.

### La mise à jour d’un RackItem n’est pas sans perte avec le modèle actuel

Le schéma public PLOUD de RackItem contient rk, wi, rw, cl, dp, ty, al, tg et qr, en plus des champs communs id, sid, nm, tc, tm et tp. La dataclass RackItem actuelle de HA ne conserve que id, rack_id, wine_id, row et column. Elle ne permet donc pas de reconstruire le payload RackItem inchangé sans perdre dp, ty, al, tg, qr (ainsi que les métadonnées communes absentes de la dataclass).

C’est important car PLOUD désérialise l’objet puis le persiste comme une mise à jour d’objet ; le protocole ne définit pas ici de patch partiel champ par champ. Effacer wi tout en reconstruisant l’objet depuis la dataclass HA réduite pourrait réinitialiser les autres propriétés PLOUD à leurs valeurs par défaut. Avant d’autoriser la libération d’un emplacement, l’intégration doit conserver les champs bruts du RackItem d’origine, y compris les champs futurs inconnus, ou introduire une représentation explicitement sans perte. L’écriture doit partir du dernier objet brut reçu du serveur, ne modifier que wi et préserver toutes les autres propriétés sérialisées. Si cela ne peut être garanti, le comportement intermédiaire sûr consiste à permettre une consommation comptable Order-only sans toucher aux RackItems physiques.

### Identifiants stables et reprises

Le chemin serveur inspecté soumet tous les objets non supprimés à cellar.SaveAsync() après filtrage des objets déjà supprimés. Ce chemin source est cohérent avec le comportement de création/mise à jour existant du dépôt, mais ne prouve pas à lui seul la sémantique exacte d’upsert de la base déployée lorsque le même identifiant est soumis plusieurs fois. La stratégie de reprise doit être vérifiée en envoyant deux fois le même identifiant d’objet et en confirmant que la seconde requête met à jour le même enregistrement sans créer de doublon.

Un identifiant Order stable ne suffit pas si une reprise reconstruit une opération métier différente. L’identifiant d’opération et son intention sérialisée (référence du vin, quantité/date du mouvement, identifiant RackItem éventuel et demande de libération) doivent être enregistrés durablement avant la première tentative réseau. Après un délai d’attente, il faut réconcilier via la réponse/relecture du serveur puis réessayer exactement les mêmes identifiants et la même intention ; ne jamais générer un nouvel identifiant Order lors d’une reprise. Il faut également vérifier le comportement du serveur si la même mise à jour RackItem est rejouée après qu’un autre client a modifié cet emplacement : le chemin source actuel ne montre pas de contrôle conditionnel de version, donc une écriture ancienne pourrait écraser une affectation concurrente.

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

- **Sérialisation exacte :** valider le JSON complet de l’Order, notamment `dt`, `tc`, `tm`, `tp`, `sid`, le format de l’identifiant et la distinction entre champs omis et valeurs nulles. Le modèle public Order confirme les noms et types des champs compacts, mais la méthode APK `Order.make()` n’est pas appelée par `consumeWine` ; son existence ne définit donc pas un payload canonique de consommation sérialisé.
- **Version client :** l’APK analysé envoie `Version=703`, tandis que l’intégration envoie actuellement `611`. Le modèle public `SyncRequest`/`RequestBase` du serveur ne déclare aucune propriété `Version`, et le contrôleur de synchronisation n’utilise pas ce champ pour négocier une version. Cette différence ne démontre donc pas, à elle seule, une évolution du protocole filaire. Il faut distinguer la version de l’application cliente du schéma réel de synchronisation et vérifier tout comportement non documenté de la passerelle avant de modifier cette valeur.
- **Types de références :** l’énumération publique du serveur associe toujours `RackItem=112` et `Order=113`. Le modèle `Order` actuel expose aussi des champs au-delà du mouvement de stock minimal (`ve`, `up`, `cy`, `oc`, `ap`, `sk`, `wn`, `pu`) ; leur comportement en cas d’omission ou de valeur par défaut doit être établi à partir de l’Order réellement sérialisé par l’APK avant toute écriture.
- **Filtrage/relecture de ses propres modifications :** conserver le `Device` authentifié et sa signature habituels. Affecter aux objets envoyés un `sid` distinct et namespacé, puis vérifier que la réponse du même `/sync/exec` inclut ces objets. Confirmer que la passerelle déployée conserve le `sid` soumis et que le filtre `tp >= LastSyncTime` ne rejette pas les objets qui viennent d’être enregistrés. Ne pas utiliser un `Device` secondaire sauf si un test serveur reproductible invalide cette stratégie privilégiée.
- **Résultats réseau ambigus :** un délai d’attente peut survenir après la sauvegarde par PLOUD mais avant la réception de la réponse par Home Assistant. Réessayer aveuglément avec un nouvel identifiant Order pourrait créer une double consommation. L’implémentation nécessite un identifiant d’opération stable et une stratégie de reprise/réconciliation idempotente démontrée.
- **État local atomique :** ne jamais publier ni persister une consommation partiellement appliquée. L’Order et l’éventuelle mise à jour du RackItem doivent être validés ensemble, en maintenant la cohérence du curseur du coordinateur et des agrégats de stock.
- **Concurrence :** sérialiser une consommation par rapport aux synchronisations et aux autres consommations de la même entrée. Valider le vin et l’emplacement à partir du dernier instantané de cave validé.
- **Gestion des échecs :** une requête rejetée ne doit pas modifier l’inventaire local. Un résultat incertain doit être signalé distinctement et ne doit pas être présenté comme une consommation confirmée.
- **Isolation des entrées :** utiliser exclusivement le jeton, l’identifiant d’appareil, la session HTTP et le coordinateur de l’entrée sélectionnée.
- **Confidentialité :** ne jamais journaliser les identifiants, signatures, corps de requête, identifiants de vin ou de RackItem.

## Étapes d’implémentation

1. Compléter les tests de protocole portant sur la sérialisation des Orders et RackItems et leur acceptation par le serveur. En particulier, préserver tous les champs nécessaires à une mise à jour sans perte d’un RackItem : le modèle HA actuel ne conserve volontairement que les champs utilisés pour l’inventaire et abandonne d’autres propriétés PLOUD du RackItem. Une écriture partielle ne doit pas effacer silencieusement des métadonnées que l’intégration ne modélise pas actuellement.
2. Valider la relecture dans la réponse de la même requête avec le `Device` authentifié habituel et un `sid` d’objet distinct, y compris le comportement de la passerelle déployée et le filtre d’horodatage.
3. Ajouter une méthode d’écriture dédiée sans modifier le comportement de synchronisation en lecture seule existant.
4. Ajouter une opération au coordinateur qui sérialise l’action, traite l’accusé de réception du serveur, valide l’Order et l’éventuel RackItem renvoyés, puis persiste atomiquement la cave résultante. Prévoir une stratégie explicite pour les résultats incertains et ne jamais annoncer une réussite sur la seule base d’un statut HTTP.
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
