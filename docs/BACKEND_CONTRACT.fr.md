# Contrat backend

[Version anglaise](BACKEND_CONTRACT.md)

Les cartes Lovelace Ploc Cellar sont distribuées avec l'intégration Home Assistant. Elles n'appellent ni PLOUD ni les API PLOC : toutes les données de la cave proviennent de l'intégration via le service de réponse `ploc_cellar.get_inventory`. Le dépôt backend public est la référence de ce contrat et de sa documentation.

L'implémentation du service, son test de contrat et la présente documentation sont maintenus dans ce dépôt. Les interfaces TypeScript consommées par les cartes restent dans le dépôt source frontend privé : [src/types.ts](https://github.com/MadMatt34/ha-ploc-cellar-frontend/blob/main/src/types.ts).

## Requête WebSocket

Les cartes utilisent la commande WebSocket Home Assistant `call_service` en demandant une réponse :

```ts
{
  type: "call_service",
  domain: "ploc_cellar",
  service: "get_inventory",
  service_data: {
    config_entry_id: config.config_entry_id,
  },
  return_response: true,
}
```

`config_entry_id` identifie l'entrée de configuration Ploc Cellar. L'éditeur de carte utilise le sélecteur natif Home Assistant des entrées de configuration. Le frontend ne stocke aucun identifiant de connexion, jeton d'accès, identifiant d'appareil ou URL PLOUD.

Le service backend accepte également les filtres facultatifs `search` et `color`. Les cartes demandent actuellement l'inventaire de l'entrée sélectionnée et appliquent leur présentation et leurs filtres dans le frontend.

L’intégration expose actuellement uniquement la consultation de l’inventaire ; elle n’écrit pas encore d’objets dans PLOUD. L’analyse du protocole et les garanties nécessaires à une future action de consommation sont documentées dans [CONSUME_WINE.fr.md](CONSUME_WINE.fr.md).

## Événement public de synchronisation réussie

Après validation complète, persistance et publication du nouvel inventaire, le backend continue d'émettre l'événement Home Assistant `ploc_cellar_sync_completed`. Cet événement est conservé pour compatibilité avec les automatisations existantes. Il n'est pas émis en cas d'échec.

```ts
{
  config_entry_id: string;
  last_sync: string;
  trigger: "recurring" | "forced_incremental" | "forced_full";
  sync_type: "full" | "incremental";
  changes: {
    wines: { added: string[]; updated: string[]; deleted: string[] };
    racks: { added: string[]; updated: string[]; deleted: string[] };
    rack_items: { added: string[]; updated: string[]; deleted: string[] };
    orders: { added: string[]; updated: string[]; deleted: string[] };
  };
  change_counts: {
    [collection: string]: { added: number; updated: number; deleted: number };
  };
}
```

Les champs `trigger` et `sync_type` distinguent l'origine et le type réel de synchronisation. `changes` liste les identifiants effectivement ajoutés, modifiés ou supprimés ; `change_counts` fournit les totaux. Les identifiants sont calculés en comparant les modèles validés avant et après synchronisation. Home Assistant réserve l'abonnement aux événements personnalisés aux administrateurs ; cet événement reste donc destiné aux automatisations administrateur.

## Abonnement WebSocket des cartes

Les cartes frontend n'utilisent pas l'événement public pour se rafraîchir. Elles s'abonnent à la commande WebSocket `ploc_cellar/subscribe_sync` avec le `config_entry_id` sélectionné :

```ts
connection.subscribeMessage(
  onSync,
  {
    type: "ploc_cellar/subscribe_sync",
    config_entry_id: configEntryId,
  },
);
```

Le backend vérifie que l'entrée existe, appartient à Ploc Cellar et est chargée. L'abonnement utilise un signal interne distinct par entrée, ce qui isole les caves. La commande ne requiert pas le rôle administrateur et est accessible aux utilisateurs Home Assistant authentifiés.

La notification a toujours un contenu vide (`{}`). Elle sert uniquement à invalider l'affichage : elle ne contient ni `config_entry_id`, ni date, ni données ou identifiants de cave. Le frontend recharge ensuite l'inventaire via `ploc_cellar.get_inventory`. Aucun message n'est envoyé si la synchronisation échoue ou n'est pas validée et persistée.

`subscribeMessage()` fournit une fonction de désabonnement. Home Assistant l'exécute lors du désabonnement explicite ou de la fermeture de la connexion WebSocket. Le frontend protège aussi les abonnements asynchrones tardifs lors du changement de cave ou de la déconnexion. Aucun polling ni identifiant d'entité généré n'est nécessaire.

## Réponse

La structure de la réponse est décrite par `InventoryResponse`, `Rack`, `RackItem`, `Wine` et `WineDiagnostic` dans `src/types.ts`.

Le dépôt backend contient le test structurel de référence dans [`tests/test_service_contract.py`](../tests/test_service_contract.py). Le frontend privé en reprend les ensembles exacts de clés publiques et les principales garanties de nullabilité dans [`src/backend-inventory-contract.ts`](https://github.com/MadMatt34/ha-ploc-cellar-frontend/blob/main/src/backend-inventory-contract.ts). Ce fichier ne contient que des assertions vérifiées à la compilation ; il est automatiquement inclus dans la vérification TypeScript stricte et n'ajoute aucun code à l'exécution du dashboard.

Principaux champs de la réponse :

| Champ | Signification |
|---|---|
| `stale` | Indique qu'une synchronisation ultérieure a échoué après la dernière synchronisation réussie. |
| `last_sync` | Date et heure de la dernière synchronisation réussie, ou `null`. |
| `stock_reconstruction_complete` | Indique si un instantané complet des mouvements Orders est disponible. |
| `total_bottles` | Nombre d'emplacements physiquement occupés. |
| `total_stock_bottles` | Stock total reconstitué ; `null` tant que la reconstitution n'est pas complète. |
| `stocked_wines` | Nombre de références de vins ayant au moins une bouteille physiquement affectée à un emplacement de casier. Ce compteur reste disponible avant la fin de la reconstitution du stock. |
| `wine_references` | Nombre de références de vins dont le stock reconstitué est positif ; `null` tant que la reconstitution du stock n'est pas terminée. |
| `total_positions`, `empty_positions`, `occupied_positions` | Totaux des emplacements des casiers. |
| `unlocated_wines`, `unlocated_bottles` | Stock reconstitué non affecté à un emplacement ; `null` tant que la reconstitution n'est pas complète. |
| `negative_movement_wines`, `negative_movement_bottles` | Diagnostics de soldes de mouvements négatifs ; `null` tant que la reconstitution n'est pas complète. |
| `physical_surplus_wines`, `physical_surplus_bottles` | Stock physique supérieur au stock issu des mouvements non négatif ; `null` tant que la reconstitution n'est pas complète. |
| `wine_diagnostics` | Liste non filtrée des diagnostics, ou `null` tant que la reconstitution n'est pas complète. |
| `matching_wines` | Nombre de fiches vin correspondant aux filtres backend. |
| `rack_count` | Nombre de casiers. |
| `positions_without_rack`, `positions_with_unknown_wine` | Nombre de références de casier/vin non résolues. |
| `orders_without_wine` | Mouvements conservés dont la référence vin est inconnue ou supprimée ; `null` tant que la reconstitution n'est pas complète. |
| `racks`, `rack_items`, `wines` | Définitions des casiers, emplacements physiques et fiches vin. |

## Sémantique importante de l'inventaire

- Un `RackItem` représente un emplacement physique. Il est occupé si `wine_id` n'est pas `null`, sinon il est vide.
- Un `RackItem` occupé représente une bouteille physique. Ne pas déduire le nombre de bouteilles physiques à partir de `Wine.bottles`.
- `Wine.bottles` et `Wine.effective_stock` représentent le stock reconstitué et peuvent être à `null` tant que l'instantané Orders n'est pas complet.
- `Wine.ploud_bottles` est la valeur brute du stock PLOUD et n'est fournie qu'à titre informatif.
- Les coordonnées d'un emplacement (`row`, `column`) peuvent être à `null` ; l'interface doit gérer leur absence.
- Les caractéristiques d'un vin peuvent être à `null` ; l'interface ne doit pas supposer que l'appellation, la couleur, la région, le millésime ou le format est toujours renseigné.
- `Wine.meals` est le masque de bits entier brut nullable du champ PLOUD `ml`, qui représente les accords mets-vins. Le backend fournit toujours ce champ ; sa valeur peut être `null`. Le frontend décode les indicateurs connus, conserve la valeur brute et ignore les bits inconnus à l'affichage.
- Les emplacements occupés dont la référence vin n'est pas résolue restent inclus dans les totaux physiques, même si la fiche vin correspondante est indisponible.
- Les filtres backend ne doivent pas modifier les totaux globaux.

## Procédure de modification d'un champ de réponse

Toute évolution de la réponse du service doit être traitée comme une modification coordonnée du contrat backend/frontend, même lorsqu'elle est additive. Le backend et le présent dépôt documentaire restent la référence ; le dépôt frontend privé doit s'y conformer.

1. **Backend en premier :** modifier l'implémentation de la réponse et mettre à jour dans la même PR backend les ensembles exacts de clés, les valeurs représentatives et les règles de nullabilité dans `tests/test_service_contract.py`. Exécuter les tests backend et la CI. Ne pas affaiblir le test de contrat pour faire passer une modification incompatible.
2. **Types frontend :** mettre à jour l'interface correspondante dans `src/types.ts` ainsi que les assertions miroir dans `src/backend-inventory-contract.ts`. Conserver les ensembles exacts de clés ; adapter les assertions de nullabilité et de types primitifs si ces propriétés changent.
3. **Vérifier les consommateurs :** rechercher le champ concerné dans les trois cartes et leurs éditeurs. Gérer explicitement les valeurs `null` lorsque nécessaire et préserver la distinction entre emplacements physiques et stock reconstitué.
4. **Documentation :** mettre à jour les deux versions linguistiques de ce document dans le dépôt backend, avec la signification du champ et toute évolution de sémantique.
5. **Validation et publication :** exécuter les contrôles frontend (`npm ci`, `npm run check`, `npm test`, `npm run test:e2e`, `npm run build` et `npm run check:bundle-size`), puis les contrôles backend et la comparaison de provenance du bundle. Le dépôt frontend privé n'est pas publié séparément : publier une seule release du dépôt backend contenant le code Python et le bundle frontend compatibles.

Même un nouveau champ additif doit être ajouté au test de contrat exact du backend et à l'assertion exacte des clés côté frontend. Cette stricte synchronisation est volontaire : elle force les deux dépôts à faire évoluer ensemble leurs structures déclarées.

## Contrat strict

Préserver la distinction entre emplacements physiques et stock reconstitué. Les nouveaux champs nullable doivent être traités comme tels dans l'interface. Ne pas modifier le domaine du service, son nom, son mode de réponse ou la forme de la requête sans coordonner une version du frontend.

Le test backend vérifie la structure réelle de la réponse produite. Les assertions TypeScript miroir et la vérification TypeScript de la CI frontend contrôlent la cohérence des types déclarés ; elles n'exécutent pas un test navigateur connecté à un backend réel et ne remplacent pas une validation sur une instance Home Assistant en fonctionnement.

### Accords mets et vins

Le champ PLOUD `ml` est exposé sous la forme de l'entier brut facultatif `Wine.meals`. Il s'agit d'un masque de bits : chaque catégorie possède un indicateur correspondant à une puissance de deux, et plusieurs catégories sont combinées par OU binaire. Les indicateurs connus de l'énumération publique `Meals` sont :

| Valeur du bit | Catégorie de mets |
|---:|---|
| `1` | Apéritif |
| `2` | Soupe |
| `4` | Entrée |
| `8` | Porc et charcuterie |
| `16` | Fruits de mer |
| `32` | Poisson |
| `64` | Viande blanche |
| `128` | Gibier |
| `256` | Volaille |
| `512` | Viande rouge |
| `1024` | Plats et légumes |
| `2048` | Fromage |
| `4096` | Dessert |
| `8192` | Épicés |

Le frontend décode et affiche les catégories connues dans la fenêtre de détail du vin, dans la langue de Home Assistant (français ou anglais). Le backend fournit toujours `meals`, qui peut être `null`, et conserve les bits inconnus ; le frontend les ignore à l'affichage.

L'indicateur `8192` est confirmé par l'application PLOUD comme la catégorie des plats épicés. Par exemple, la valeur `10341` combine `1 + 4 + 32 + 64 + 2048 + 8192`, soit apéritif, entrée, poissons, viandes blanches, fromages et plats épicés.
### Image du vin

La réponse `Wine` contient toujours le champ `image_url: string | null`.

- Une valeur non nulle désigne une route locale Home Assistant vers l'image principale mise en cache, ou vers l'image de couverture si l'image principale n'est pas disponible. Le téléchargement du cache d'images est facultatif et dispose d'un budget total de 10 secondes par synchronisation : un lot lent ne retarde pas la publication de l'inventaire déjà enregistré. Les images non téléchargées dans ce délai seront réessayées lors d'une synchronisation ultérieure.
- La route exige une authentification Home Assistant. Le consommateur doit récupérer l'image avec `hass.fetchWithAuth(image_url)` ; une requête d'image distante non authentifiée n'est pas prise en charge.
- L'URL peut contenir un paramètre de version. Une URL modifiée indique que la version du document mis en cache a changé : l'image doit être téléchargée à nouveau, même si l'identifiant du document PLOUD est identique.
- Le champ vaut `null` lorsqu'aucune image n'est disponible pour un vin, lorsque le document n'a pas encore été téléchargé ou lorsque le vin ne possède pas de référence d'image. La fiche vin reste utilisable sans image.

La carte affiche le blob reçu au moyen d'une URL d'objet. Elle révoque l'ancienne URL lorsqu'une image est remplacée et libère l'URL active lorsque le composant est déconnecté. L'échec d'une requête d'image ne doit pas empêcher l'affichage de l'inventaire ou des détails du vin.
