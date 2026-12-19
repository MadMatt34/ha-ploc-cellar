# Ploc Cellar - Intégration pour Home Assistant

![Ploc Cellar for Home Assistant](docs/banner.png)

[![Home Assistant](https://img.shields.io/badge/Home%20Assistant-Custom%20Integration-blue.svg)](https://www.home-assistant.io/)
[![Marketplace](https://img.shields.io/badge/Marketplace-Default-blue)](https://github.com/hacs/default)
[![Licence : MIT](https://img.shields.io/badge/Licence-MIT-green.svg)](LICENSE)\
[![Latest Release](https://img.shields.io/github/v/release/MadMatt34/ha-ploc-cellar?color=green)](https://github.com/MadMatt34/ha-ploc-cellar/releases)
[![Validation](https://github.com/MadMatt34/ha-ploc-cellar/actions/workflows/validate.yaml/badge.svg)](https://github.com/MadMatt34/ha-ploc-cellar/actions/workflows/validate.yaml)
![Installs](https://img.shields.io/badge/dynamic/json?label=Installations&color=41BDF5&cacheSeconds=15600&url=https%3A%2F%2Fanalytics.home-assistant.io%2Fcustom_integrations.json&query=%24.ha_ploc_cellar.total)

[❗ README in ENGLISH 🇬🇧 ❗](README.md)

Intégration personnalisée pour Home Assistant permettant de consulter une cave [PLOC](https://www.ploc.co/) synchronisée avec [PLOUD](https://www.ploc.co/sauvegarder-et-synchroniser), sans possibilité de la modifier.\
L'intégration fournit également des cartes Lovelace à utiliser dans les tableaux de bord Home Assistant.\
❤️🍷

---

## ⚡ Fonctionnalités principales

- [PLOUD](https://www.ploc.co/sauvegarder-et-synchroniser) reste le référentiel ; l'**intégration fonctionne en lecture seule** et n'envoie aucune modification de cave. Toute opération de création et de gestion de cave est à réaliser depuis l'application [PLOC](https://www.ploc.co/).
- **Plusieurs comptes** [PLOC](https://www.ploc.co/)/[PLOUD](https://www.ploc.co/sauvegarder-et-synchroniser) peuvent être configurés. Chaque compte dispose de ses propres données et paramètres.
- Après la synchronisation initiale complète, seules les modifications intervenues depuis la dernière synchronisation sont récupérées.
- **Quatorze capteurs** d'inventaire, de casiers et de diagnostic.
- **Deux boutons** permettent de lancer à la demande une synchronisation différentielle ou complète.
- **Inventaire détaillé** accessible à la demande avec l'action `ploc_cellar.get_inventory`.
- Le stock effectif est reconstitué à partir des mouvements et des bouteilles physiquement placées. Les **diagnostics** distinguent stock non localisé, solde de mouvements négatif et excédent physique. Un stock non localisé ne prouve pas qu'une bouteille a été retirée sans mouvement de sortie déclaré ; à contrôler dans l'application [PLOC](https://www.ploc.co/).
- Les données sont stockées dans un **stockage local persistant**.
- Les **photos** sont téléchargées depuis les fiches [PLOUD](https://www.ploc.co/sauvegarder-et-synchroniser) référencées, mises en cache localement et servies via un accès Home Assistant authentifié. Le cache est actualisé lorsque les fiches sont modifiées. Les images des fiches supprimées ou qui ne sont plus référencées sont automatiquement supprimées.
- 📊 **Carte Vue d'ensemble** : Synthèse, analyses et statistiques de la cave.
- 🗃️ **Carte Inventaire** : Liste des vins avec recherche, tri et filtres.
- 🏷️ **Carte Casier** : Plan des emplacements dans les casiers selon les coordonnées. Sur les écrans de taille réduite, le plan passe automatiquement en grille compacte adaptée au tactile.
- 🍷 **Popup Fiche vin** : Fiche détaillée du vin sélectionné.

---

## 📋 Prérequis

- [x] Home Assistant 2026.11.0 ou version ultérieure.
- [x] Compte créé dans [PLOC](https://www.ploc.co/)
- [x] Cave créée et gérée depuis l'application [PLOC](https://www.ploc.co/)
- [x] Cave synchronisée avec [PLOUD](https://www.ploc.co/sauvegarder-et-synchroniser)

<!-- ha-marketplace:exclude-start -->
---

## 🧩 Installation

> [!NOTE]
> Le package d'installation comprend l'intégration backend et les cartes frontend du tableau de bord.

### - Option 1 : Installation via Marketplace (📌 recommandée)

1. Ouvrir l'intégration **Ploc Cellar** dans la **Marketplace** de Home Assistant\
    [![Open your Home Assistant instance and open a repository in the Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=MadMatt34&repository=ha-ploc-cellar)
2. Cliquer sur **Installer**, puis suivre les étapes de la première configuration de l'intégration.

### - Option 2 : Installation manuelle

1. Télécharger la dernière **Release** de ce dépôt.
2. Copier le dossier `custom_components/ploc_cellar` dans `/config/custom_components/`.
3. Redémarrer Home Assistant pour faire détecter la nouvelle intégration.
4. Après le redémarrage, aller dans **Paramètres** → **Appareils et services**.\
   [![Open your Home Assistant instance and show your integrations.](https://my.home-assistant.io/badges/integrations.svg)](https://my.home-assistant.io/redirect/integrations/)
5. Cliquer sur **Ajouter une intégration** (en bas à droite).
6. Rechercher **Ploc Cellar** et le sélectionner, puis suivre les étapes de la première configuration de l'intégration.

<!-- ha-marketplace:exclude-end -->
---

## 🚀 Première configuration et comptes

L'installation se fait 100 % via l'interface graphique de Home Assistant.

1. Saisir l'adresse e-mail et le mot de passe du compte [PLOC](https://www.ploc.co/).\
   [<picture>
      <img src='docs/screenshots/install.fr.png' alt='Installation' style="max-height: 250px; margin: auto;" />
   </picture>](docs/screenshots/install.fr.png) \
   L'intégration authentifie le compte [PLOC](https://www.ploc.co/), enregistre Home Assistant auprès de [PLOUD](https://www.ploc.co/sauvegarder-et-synchroniser), puis lance la synchronisation initiale sans modifier les données de la cave.

> [!NOTE]
> L'adresse e-mail, le mot de passe et le jeton de session ne sont pas conservés dans l'entrée. Le mot de passe sert uniquement à la configuration ou à la réauthentification.\
> Lors d'une réauthentification, saisir à nouveau les informations (email/mot de passe) ; l'identifiant d'appareil est conservé.

> [!NOTE]
> D'autres comptes peuvent être ajoutés comme entrées distinctes ; elles restent isolées les unes des autres.

---

## 🛡️ Stockage et confidentialité

Le jeton [PLOUD](https://www.ploc.co/sauvegarder-et-synchroniser) et l'identifiant d'appareil sont stockés pour chaque entrée ; les mots de passe et jetons de session [PLOC](https://www.ploc.co/) ne sont pas conservés.\
Les images sont conservées dans le cache privé associé à chaque entrée et ne sont accessibles qu'aux utilisateurs Home Assistant authentifiés.\
Les journaux de débogage n'affichent plus les enregistrements complets de la cave ni les détails de stock individuels par vin. Ils peuvent toutefois contenir d'autres informations opérationnelles : les vérifier et les anonymiser avant tout partage.

---

## ⚙️ Modification des paramètres

Vous pouvez modifier les paramètres à tout moment :

1. Aller dans **Paramètres** → **Appareils et services** → **Ploc Cellar**.\
   [![Open your Home Assistant instance and show an integration.](https://my.home-assistant.io/badges/integration.svg)](https://my.home-assistant.io/redirect/integration/?domain=ploc_cellar)
2. Cliquer sur le bouton **CONFIGURER** *(roue crantée)*.
3. Régler les paramètres souhaités :\
   [<picture>
      <img src='docs/screenshots/options.fr.png' alt='Options' style="max-height: 200px; margin: auto;" />
   </picture>](docs/screenshots/options.fr.png)
   - **Intervalle de synchronisation :** de 1 à 24 heures ; 6 heures par défaut.
   - **Langue des réponses PLOUD :** Automatique, Français ou English. En mode automatique, l'intégration utilise le français si Home Assistant est configuré dans un pays francophone, et l'anglais dans les autres cas. Si aucun pays n'est défini, elle se base sur la langue générale de Home Assistant. Le choix manuel reste prioritaire jusqu'au retour au mode automatique.

---

## 📦 Entités, Actions, et Événements fournis

Chaque entrée crée un appareil **Ploc Cellar** distinct contenant des boutons, capteurs et diagnostics.

### - ▶️ Boutons de synchronisation

- Le bouton de **synchronisation complète** lance une synchronisation complète et reconstruit l'inventaire local.
- Le bouton de **synchronisation différentielle** récupère les modifications intervenues depuis la dernière synchronisation réussie. 

[<picture>
   <img src='docs/screenshots/buttons.fr.png' alt='Buttons' style="max-height: 150px; margin: auto;" />
</picture>](docs/screenshots/buttons.fr.png)

> [!NOTE]
> L'inventaire reste disponible tant que la nouvelle synchronisation n'est pas validée et enregistrée.

> [!TIP]
> Les deux boutons peuvent être utilisés dans un script ou une automatisation avec l'action standard `button.press`.

### - 📊 Capteurs de statistiques et de diagnostics

Les capteurs renseignent notamment le nombre de bouteilles physiquement présentes dans la cave, le stock reconstitué, les références en stock, l'occupation et la capacité des casiers, les éventuelles anomalies de stock ainsi que la date de la dernière synchronisation réussie.

| Statistiques | Diagnostics |
| :--: | :--: |
| ![Wine details](docs/screenshots/sensors.fr.png) | ![Wine details](docs/screenshots/diagnostics.fr.png) |

> [!NOTE]
> Le capteur de dernière synchronisation conserve son horodatage après un échec et passe son attribut `stale` à `true` ; une synchronisation réussie le remet à `false`.

### - 🗃️ Action d'inventaire

L'action `ploc_cellar.get_inventory` exige `config_entry_id` et accepte les filtres facultatifs `search` et `color`.\
La recherche couvre le nom du vin, le domaine, l'appellation, la région, le pays, les cépages, la cuvée et le commentaire.

``` yaml
action: ploc_cellar.get_inventory
data:
  config_entry_id: 0123456789ABCDEFGHIJKLMNO
  search: bordeaux
  color: rouge
```

La réponse fournit les totaux et les diagnostics globaux, les casiers et emplacements, les vins correspondant à la recherche, `wine_diagnostics`, `stock_reconstruction_complete`, `stale` et `last_sync`.

> [!NOTE]
> La documentation technique [contrat backend](docs/BACKEND_CONTRACT.fr.md) décrit les champs.\
> Les filtres ne modifient pas les totaux globaux.

### - 📡 Événement de notification après la synchronisation

Après validation, enregistrement et activation du nouvel inventaire, l'intégration émet l'événement `ploc_cellar_sync_completed` pour les automatisations.\
L'événement contient l'identifiant de l'entrée, la date de dernière synchronisation, le déclencheur, le type réel de synchronisation, les identifiants des objets modifiés et les compteurs.

> [!IMPORTANT]
> Aucun événement n'est émis en cas d'échec.

---

## 📦 Cartes fournies

### - 📊 Vue d'ensemble (`custom:ploc-cellar-card`)

**Synthèse, analyses et statistiques de la cave** : stock physique et reconstitué, occupation des casiers, diagnostics du stock et graphiques de répartition par couleur, région, appellation, millésime et format de bouteille.\
Les graphiques couvrent les références de vins connues ; les emplacements occupés dont le vin n'est pas résolu restent inclus dans les totaux physiques globaux et sont signalés séparément.\
En sélectionnant une anomalie dans les diagnostics, vous accédez à la liste des vins concernés.

| Stock | Diagnostics | Statistiques |
| :--: | :--: | :--: |
| ![Main card](docs/screenshots/main-card.fr.png) | ![Main card diagnostics](docs/screenshots/main-card-diagnostics.fr.png)<br />&nbsp;<br/>↧<br/>![Main card diagnostics detail](docs/screenshots/main-card-diagnostics-detail.fr.png) | ![Main card statistics](docs/screenshots/main-card-statistics.fr.png) |

### - 🗃️ Inventaire (`custom:ploc-cellar-inventory-card`)

**Liste de vins** avec recherche, tri et pagination, filtres par couleur, région, appellation, millésime et accords mets-vins.\
Les filtres couleur, région, appellation et millésime proposent **Inconnu** pour retrouver les fiches incomplètes.\
La sélection d'un nom de vin ouvre sa fiche détaillée.

| Inventaire | Recherche, filtres et tris |
| :--: | :--: |
| ![Inventory card](docs/screenshots/inventory-card.fr.png) | ![Inventory card filters](docs/screenshots/inventory-card-filters.fr.png) |

### - 🏷️ Casier (`custom:ploc-cellar-rack-card`)

Sélection du **casier et plan des emplacements** selon les coordonnées. Chaque emplacement occupé est représenté individuellement et reprend la couleur du vin lorsqu'elle est disponible.\
Sur les écrans de taille réduite, le plan passe automatiquement en grille compacte adaptée au tactile. Sur mobile, un premier toucher affiche l'infobulle de la bouteille ; un second toucher sur le même emplacement ouvre sa fiche détaillée.

| Grand écran | Mode compact |
| :--: | :--: |
| ![Rack card](docs/screenshots/rack-card.fr.png) | ![Rack card compact](docs/screenshots/rack-card-compact.fr.png) |

### - 🍷 Fiche vin

La **fiche détaillée du vin** est ouverte depuis une sélection dans l'inventaire, dans la liste des anomalies, ou dans un emplacement de casier. Elle regroupe les caractéristiques du vin, les accords mets-vins, les commentaires, les emplacements et les informations de stock.

> [!NOTE]
> Les mouvements de stock disposent d'une sous-section dédiée permettant d'identifier les anomalies. Un indicateur visible apparaît en cas d'anomalie identifiée.\
> Les photos sont affichées lorsque l'intégration dispose d'une image mise en cache. La carte les récupère via une route Home Assistant authentifiée et ne contacte pas directement PLOUD. La fiche détaillée reste utilisable sans photo.

| Fiche | Caractéristiques | Mets-vin | Emplacements | Stock |
| :--: | :--: | :--: | :--: | :--: |
| ![Wine details](docs/screenshots/wine-details.fr.png) | ![Wine details characteristics](docs/screenshots/wine-details-characteristics.fr.png) | ![Wine details food](docs/screenshots/wine-details-food.fr.png) | ![Wine details locations](docs/screenshots/wine-details-locations.fr.png) | ![Wine details stock](docs/screenshots/wine-details-stock.fr.png) |

---

## ⚙️ Configuration des cartes

1. Ajouter une carte Ploc Cellar depuis le sélecteur de cartes du tableau de bord.
2. Choisir l'entrée d'intégration souhaitée, et éventuellement un titre de carte.

### - 📊 Édition de la carte "Vue d'ensemble" (`custom:ploc-cellar-card`)

L'éditeur Vue d'ensemble regroupe l'occupation, les diagnostics et les statistiques dans des sections dépliables. Les diagnostics et les statistiques possèdent chacun des options dépendantes, affichées uniquement lorsque la fonctionnalité correspondante est activée.

[<picture>
   <img src='docs/screenshots/main-card-edit.fr.png' alt='Main card edit' style="max-height: 400px; margin: auto;" />
</picture>](docs/screenshots/main-card-edit.fr.png)

### - 🗃️ Édition de la carte 'Inventaire' (`custom:ploc-cellar-inventory-card`)

L'éditeur Inventaire regroupe les options générales et d'affichage.

[<picture>
   <img src='docs/screenshots/inventory-card-edit.fr.png' alt='Inventory card edit' style="max-height: 400px; margin: auto;" />
</picture>](docs/screenshots/inventory-card-edit.fr.png)

### - 🏷️ Édition de la carte 'Casier' (`custom:ploc-cellar-rack-card`)

L'éditeur Casier regroupe les réglages généraux, le format de sélection du casier (liste déroulante ou boutons) et les options d'en-tête ; l'option de barre d'occupation n'apparaît que si l'en-tête est activé.

[<picture>
   <img src='docs/screenshots/rack-card-edit.fr.png' alt='Rack card edit' style="max-height: 400px; margin: auto;" />
</picture>](docs/screenshots/rack-card-edit.fr.png)

---

## 🔄 Actualisation automatique

Les cartes chargent l'inventaire à leur initialisation, puis s'actualisent après chaque synchronisation réussie. Aucun polling, rafraîchissement manuel ou identifiant d'entité n'est nécessaire. Chaque carte ne reçoit que les mises à jour de l'entrée sélectionnée. Le frontend utilise la commande WebSocket `ploc_cellar/subscribe_sync`, accessible également aux utilisateurs non administrateurs et limitée à l'entrée de configuration sélectionnée. L'événement public `ploc_cellar_sync_completed` reste disponible pour les automatisations administrateur.

> [!IMPORTANT]
> Les cartes communiquent uniquement avec Home Assistant. Elles ne se connectent pas à PLOUD et ne stockent aucun identifiant PLOC.

---

## 🏆 Qualité de l'intégration

La CI vérifie systématiquement, à chaque modification, le typage strict, la qualité du code et l'ensemble des tests techniques et fonctionnels. La version minimale déclarée de Home Assistant (2026.11.0) et la dernière version stable sont testées.\
Une CI réussie ne remplace pas un test d'installation réel et ne valide pas la disponibilité actuelle des services [PLOUD](https://www.ploc.co/sauvegarder-et-synchroniser).

---

## 🚧 Limitations et problèmes connus

- L'intégration backend repose sur des interfaces PLOUD non documentées, dont le fonctionnement a été reconstitué par un travail de recherche technique indépendant. Il ne s'agit pas d'une API publique ou officiellement prise en charge, et ces interfaces peuvent évoluer ou devenir incompatibles à tout moment, sans préavis.
- Les caves volumineuses peuvent entraîner une consommation mémoire plus importante, aussi bien pendant la synchronisation que lors de l'affichage des cartes.

---

## 🛠️ Dépannage

- **Échec de l'authentification :** vérifier les identifiants [PLOC](https://www.ploc.co/) et la connectivité Home Assistant vers [PLOC](https://www.ploc.co/)/[PLOUD](https://www.ploc.co/sauvegarder-et-synchroniser).
- **Capteurs de stock à l'état `unknown` :** les données nécessitant la reconstruction des mouvements ne sont disponibles qu'après la validation d'une synchronisation complète. Les compteurs de bouteilles physiquement présentes peuvent toutefois rester disponibles.
- **Dernière synchronisation obsolète :** une synchronisation ultérieure a échoué ; le dernier inventaire validé est conservé. Consulter les journaux Home Assistant et relancer une synchronisation depuis l'appareil Ploc Cellar.\
[![Open your Home Assistant instance and show your Home Assistant logs.](https://my.home-assistant.io/badges/logs.svg)](https://my.home-assistant.io/redirect/logs/)
- **Le type de carte est indisponible :** vérifier que Ploc Cellar est installé via Marketplace et que la ressource `ploc-cellar-card.js` est enregistrée pour les tableaux de bord.
- **L'éditeur ne trouve aucune cave :** configurer d'abord l'intégration, puis recharger l'éditeur du tableau de bord.
- **La carte affiche une erreur ou aucun inventaire :** vérifier l'entrée de configuration sélectionnée et consulter les journaux Home Assistant pour les erreurs de `ploc_cellar`.\
[![Open your Home Assistant instance and show your Home Assistant logs.](https://my.home-assistant.io/badges/logs.svg)](https://my.home-assistant.io/redirect/logs/)
- **La carte ne s'actualise pas :** confirmer que la carte et la synchronisation utilisent la même entrée d'intégration. Les cartes s'actualisent après une synchronisation réussie, sans polling.

**[Ouvrir un suivi sur GitHub](https://github.com/MadMatt34/ha-ploc-cellar/issues/new)** :\
💡 Pour proposer des fonctionnalités ou des évolutions, indiquez le maximum de précisions.\
🐛 Pour signaler un problème, indiquer la version de Home Assistant et de l'intégration, les journaux pertinents et les étapes de reproduction. Ne jamais publier de mot de passe ni de jeton d'accès. Les journaux de débogage évitent désormais d'afficher les enregistrements complets de la cave et les détails de stock individuels par vin ; ils peuvent toutefois contenir d'autres informations opérationnelles. Les vérifier et les anonymiser avant tout partage.

---

## 🗑️ Supprimer l'intégration

Pour désinstaller Ploc Cellar de Home Assistant :

1. Aller dans **Paramètres → Appareils et services** et choisir la carte de l'intégration **Ploc Cellar**.\
   [![Open your Home Assistant instance and show an integration.](https://my.home-assistant.io/badges/integration.svg)](https://my.home-assistant.io/redirect/integration/?domain=ploc_cellar)
2. Dans la liste des appareils, pointer l'instance à supprimer.
3. À côté de l'entrée concernée, ouvrir le menu ⋮ puis sélectionner **Supprimer**.

---

## 🌐 Langues prises en charge

🇬🇧 English • 🇫🇷 Français

---

## ❤️ Soutenir ce projet

Vous trouvez cette intégration utile ? Ajoutez une ⭐ au projet sur GitHub !

---

## 🧪 Évolutions et versions futures

- Prendre en compte les différents formats de casiers possibles, autre que grille.
- Établir des statistiques par casier.
- Consommation de bouteille depuis Home Assistant (sortie de stock).
- Données de diagnostics anonymisées.
- Autres ? À vous de proposer...

---

## 📚 Documentation technique complémentaire

Les documents suivants décrivent l'architecture interne, le traitement des données, l'intégration frontend et la maintenance de Ploc Cellar.

- [**Index de la documentation technique**](docs/README.fr.md) — Présentation de l'ensemble de la documentation technique.
- [**Architecture backend et cycle de vie**](docs/ARCHITECTURE.fr.md) — Responsabilités des composants, isolation des entrées, authentification, synchronisation et stockage persistant.
- [**Algorithmes d'inventaire**](docs/ALGORITHMS.fr.md) — Reconstruction du stock, diagnostics, règles de synchronisation et intégrité des données.
- [**Correspondance des champs PLOUD**](docs/PLOUD_FIELD_MAPPING.fr.md) — Correspondance entre les données PLOUD et le modèle d'inventaire local.
- [**Contrat backend**](docs/BACKEND_CONTRACT.fr.md) — Réponse de l'inventaire, événements de synchronisation et notifications WebSocket du frontend.
- [**Intégration du frontend Lovelace**](docs/FRONTEND.fr.md) — Bundle JavaScript intégré, enregistrement de la ressource et distribution du frontend.
- [**Compatibilité et politique de publication**](docs/COMPATIBILITY_AND_RELEASES.fr.md) — Compatibilité backend/frontend, versionnement et procédure de publication.
- [**Développement et validation**](docs/DEVELOPMENT.fr.md) — Processus de développement, responsabilités des CI et génération du bundle.
- [**Stratégie de tests**](docs/TESTS.fr.md) — Organisation des tests, commandes locales et couverture de validation.

---

## ⚖️ Licence

Ce projet est sous **licence MIT** ; voir le fichier [LICENSE](LICENSE) pour les détails.

---

## ⚠️ Avertissement

*Ploc Cellar est une intégration indépendante pour Home Assistant. Elle n'est ni affiliée à [PLOC](https://www.ploc.co) ou [PLOUD](https://www.ploc.co/sauvegarder-et-synchroniser), ni approuvée ou prise en charge par ces services.*

*L'intégration repose sur des interfaces PLOUD non documentées, dont le fonctionnement a été reconstitué par un travail de recherche technique indépendant. Il ne s'agit pas d'une API publique ou officiellement prise en charge, et ces interfaces peuvent évoluer ou devenir incompatibles à tout moment, sans préavis. PLOC a été contacté au sujet de ce travail et de l'existence éventuelle d'une interface officielle, mais aucune réponse n'avait été reçue au moment de la rédaction.*
