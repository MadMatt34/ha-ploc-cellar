# Ploc Cellar - Intégration pour Home Assistant

![HA Monitoring for Home Assistant](docs/banner.png)

[![Home Assistant](https://img.shields.io/badge/Home%20Assistant-Custom%20Integration-blue.svg)](https://www.home-assistant.io/)
[![Marketplace](https://img.shields.io/badge/Marketplace-Default-blue)](https://github.com/hacs/default)
[![Licence : MIT](https://img.shields.io/badge/Licence-MIT-green.svg)](LICENSE)\
[![Latest Release](https://img.shields.io/github/v/release/MadMatt34/ha-ploc-cellar?color=green)](https://github.com/MadMatt34/ha-ploc-cellar/releases)
[![Validation](https://github.com/MadMatt34/ha-ploc-cellar/actions/workflows/validate.yaml/badge.svg)](https://github.com/MadMatt34/ha-ploc-cellar/actions/workflows/validate.yaml)
![Installs](https://img.shields.io/badge/dynamic/json?label=Installations&color=41BDF5&cacheSeconds=15600&url=https%3A%2F%2Fanalytics.home-assistant.io%2Fcustom_integrations.json&query=%24.ha_ploc_cellar.total)

[❗ README in ENGLISH 🇬🇧 ❗](README.md)

Intégration personnalisée Home Assistant permettant de consulter une cave [PLOC](https://www.ploc.co/) en **lecture seule**, synchronisée par [PLOUD](https://www.ploc.co/sauvegarder-et-synchroniser).\
L'intégration fournit également les cartes pour affichage dans le tableau de bord Home Assistant (Frontend Lovelace).\
❤️🍷

---

## ⚡ Fonctionnalités principales

- [PLOUD](https://www.ploc.co/sauvegarder-et-synchroniser) reste le référentiel ; l'**intégration fonctionne en lecture seule** et n'envoie aucune modification de cave. Toute opération de création et de gestion de cave est à réaliser depuis l'application [PLOC](https://www.ploc.co/).
- **Plusieurs comptes** [PLOC](https://www.ploc.co/)/[PLOUD](https://www.ploc.co/sauvegarder-et-synchroniser) sont acceptés et sont indépendants les uns des autres.
- A la suite du premier import complet, les **synchronisations sont incrémentales**.
- **Quatorze capteurs** d'inventaire, de casiers et de diagnostic.
- **Deux boutons** sur l'appareil Ploc Cellar permettent la synchronisation différentielle ou complète à la demande.
- **Inventaire détaillé** accessible à la demande avec l'action `ploc_cellar.get_inventory`.
- Le stock effectif est reconstitué à partir des mouvements et des bouteilles physiquement placées. Les **diagnostics** distinguent stock non localisé, solde de mouvements négatif et excédent physique. Un stock non localisé ne prouve pas qu'une bouteille a été retirée sans mouvement de sortie déclaré ; à contrôler dans l'application [PLOC](https://www.ploc.co/).
- Les données sont stockées dans un **stockage local persistant**.
- Les **photos** sont téléchargées depuis les fiches [PLOUD](https://www.ploc.co/sauvegarder-et-synchroniser) référencées, mises en cache localement et servies via un accès Home Assistant authentifié. Les fiches modifiées invalident le cache ; les fiches supprimées ou non référencées entrainent un nettoyage des images associées.
- 📊 **Carte Vue d'ensemble** : Synthèse, analyses et statistiques de la cave.
- 🗃️ **Carte Inventaire** : Liste des vins avec recherche, tri et filtres.
- 🏷️ **Carte Casier** : Plan des emplacements dans les casiers selon les coordonnées. Sur les écrans de taille réduite, le plan passe automatiquement en grille compacte adaptée au tactile.
- 🍷 **Popup Fiche vin** : Fiche détaillée du vin sélectionné.

---

## 📋 Prérequis

- [x] Home Assistant 2026.10.4 ou version ultérieure.
- [x] Python 3.14.2 ou version ultérieure, conformément aux prérequis de Home Assistant 2026.10.4.
- [x] Compte créé dans [PLOC](https://www.ploc.co/)
- [x] Cave créée et gérée depuis l'application [PLOC](https://www.ploc.co/)
- [x] Cave synchronisée avec [PLOUD](https://www.ploc.co/sauvegarder-et-synchroniser)

<!-- ha-marketplace:exclude-start -->
---

## 🧩 Installation

### - Option 1 : Installation via Marketplace (📌 recommandée)

1. Ouvrir l'intégration **Ploc Cellar** dans la **Marketplace** de Home Assistant\
    [![Open your Home Assistant instance and open a repository in the Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=MadMatt34&repository=ha-ploc-cellar)
2. Cliquer sur **Installer**, puis suivre les étapes de la première configuration de l'intégration.

### - Option 2 : Installation manuelle

- *Installer manuellement le backend*

1. Télécharger la dernière **Release** de ce dépôt.
2. Copier le dossier `custom_components/ploc_cellar` dans `/config/custom_components/`.
3. Redémarrer Home Assistant pour faire détecter la nouvelle intégration.
4. Après le redémarrage, aller dans **Paramètres** → **Appareils et services**.\
   [![Open your Home Assistant instance and show your integrations.](https://my.home-assistant.io/badges/integrations.svg)](https://my.home-assistant.io/redirect/integrations/)
5. Cliquer sur **Ajouter une intégration** (en bas à droite).
6. Rechercher **Ploc Cellar** et le sélectionner, puis suivre les étapes de la première configuration de l'intégration.

- *Installer manuellement le frontend*

1. Télécharger `custom_components/ploc_cellar/www/ploc-cellar-card.js` de ce dépôt.
2. Copier ce fichier dans `/config/www/community/ha-ploc-cellar/`.
3. Aller dans **Paramètres** → **Tableaux de bord**.\
   Cliquer sur le menu ⋮ avec trois points (en haut à droite). Puis, choisir **Ressources**.\
   [![Open your Home Assistant instance and show your dashboard resources.](https://my.home-assistant.io/badges/lovelace_resources.svg)](https://my.home-assistant.io/redirect/lovelace_resources/)
4. Cliquer sur le bouton **Ajouter une ressource** (en bas à droite).
5. Saisir l'**URL** `/ploc_cellar/ploc-cellar-card.js`.\
   Choisir **Module JavaScript**.\
   Puis cliquer sur **Créer**.
6. Passer aux étapes de configuration.

> [!NOTE]
> Dans le cas d'une installation manuelle, lors d'une mise à jour, remplacer le fichier JavaScript et ajouter ou incrémenter la version dans l'URL de la ressource (par exemple `?v=2.0.0`) afin que le navigateur charge la nouvelle version.

<!-- ha-marketplace:exclude-end -->
---

## 🚀 Première configuration et comptes

L'installation se fait 100 % via l'interface graphique de Home Assistant.

1. Saisir l'adresse e-mail et le mot de passe du compte [PLOC](https://www.ploc.co/).\
   [<picture>
      <img src='docs/screenshots/install.fr.png' alt='Installation' style="max-height: 250px; margin: auto;" />
   </picture>](docs/screenshots/install.fr.png) \
   Le compte [PLOC](https://www.ploc.co/) est alors authentifié, Home Assistant est identifié dans [PLOUD](https://www.ploc.co/sauvegarder-et-synchroniser), puis la synchronisation initiale est lancée en lecture seule.

> [!NOTE]
> L'adresse e-mail, le mot de passe et le jeton de session ne sont pas conservés dans l'entrée. Le mot de passe sert uniquement à la configuration ou à la réauthentification.\
> Lors d'une réauthentification, saisir à nouveau les informations (email/mot de passe) ; l'identifiant d'appareil est conservé.

> [!NOTE]
> D'autres comptes peuvent être ajoutés comme entrées distinctes ; elles restent isolées les unes des autres.

---

## 🛡️ Stockage et confidentialité

Le jeton [PLOUD](https://www.ploc.co/sauvegarder-et-synchroniser) et l'identifiant d'appareil sont stockés pour chaque entrée ; les mots de passe et jetons de session [PLOC](https://www.ploc.co/) ne sont pas conservés.\
Les images restent dans le cache privé de l'entrée et ne sont accessibles qu'aux utilisateurs Home Assistant authentifiés.\
Les journaux de débogage peuvent contenir des données brutes de cave : les anonymiser avant partage.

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
   - **Langue des réponses PLOUD :** Automatique, Français ou English. Le mode automatique choisit le français dans les pays francophones et l'anglais ailleurs ; si aucun pays n'est configuré, la langue générale de Home Assistant sert de repli. Le choix manuel reste prioritaire jusqu'au retour au mode Automatique.

---

## 📦 Entités, Actions, et Événements fournis

Chaque entrée crée un appareil **Ploc Cellar** distinct contenant des boutons, capteurs et diagnostics.

### - ▶️ Boutons de synchronisation

- Le bouton de **synchronisation complète** demande une copie complète et reconstruit l'inventaire local.
- Le bouton de **synchronisation différentielle** applique les changements depuis la dernière synchronisation réussie. 

[<picture>
   <img src='docs/screenshots/buttons.fr.png' alt='Buttons' style="max-height: 150px; margin: auto;" />
</picture>](docs/screenshots/buttons.fr.png)

> [!NOTE]
> L'inventaire reste disponible tant que la nouvelle synchronisation n'est pas validée et enregistrée.

> [!TIP]
> Les deux boutons peuvent être utilisés dans un script ou une automatisation avec l'action standard `button.press`.

### - 📊 Capteurs de statistiques et de diagnostics

Les capteurs couvrent les bouteilles physiquement en cave, le stock reconstitué, les références en stock et physiquement présentes, le nombre/la capacité/la disponibilité des casiers, les diagnostics de stock et la dernière synchronisation réussie.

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

La réponse retourne les totaux et diagnostics globaux, les casiers et emplacements, les vins correspondants à la recherche, `wine_diagnostics`, `stock_reconstruction_complete`, `stale` et `last_sync`.

> [!NOTE]
> La documentation technique [contrat backend](docs/BACKEND_CONTRACT.fr.md) décrit les champs.\
> Les filtres ne modifient pas les totaux globaux.

### - 📡 Evènement de notification après la synchronisation

Après validation, enregistrement et activation du nouvel inventaire, l'intégration émet l'évènement `ploc_cellar_sync_completed` pour les automatisations.\
L'événement contient l'identifiant de l'entrée, la date de dernière synchronisation, le déclencheur, le type réel de synchronisation, les identifiants des objets modifiés et les compteurs.

> [!IMPORTANT]
> Aucun événement n'est émis en cas d'échec.

---

## 📦 Cartes fournies

### - 📊 Vue d'ensemble (`custom:ploc-cellar-card`)

**Synthèse, analyses et statistiques de la cave** : stock physique et reconstitué, occupation des casiers, diagnostics du stock et graphiques de répartition par couleur, région, appellation, millésime et format de bouteille.\
Les graphiques couvrent les références de vins connues ; les emplacements occupés dont le vin n'est pas résolu restent inclus dans les totaux physiques globaux et sont signalés séparément.\
La sélection d'un diagnostic en anomalie ouvre la liste des vins concernés.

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

La **fiche détaillée du vin** est ouverte depuis une sélection dans l'inventaire, dans la liste des anomalies, ou dans un emplacement de casier. Elle présente des sections pour les caractéristiques, les accords mets-vins, les commentaires, les emplacements, et le stock.

> [!NOTE]
> Les mouvements de stock disposent d'une sous-section dédiée permettant d'identifier les anomalies. Un indicateur visible apparait en cas d'anomalie identifiée.\
> Les photos sont affichées lorsque l'intégration dispose d'une image mise en cache. La carte les récupère via une route Home Assistant authentifiée et ne contacte pas directement PLOUD. La fiche détaillée reste utilisable sans photo.

| Fiche | Caractéristiques | Mets-vin | Emplacements | Stock |
| :--: | :--: | :--: | :--: | :--: |
| ![Wine details](docs/screenshots/wine-details.fr.png) | ![Wine details characteristics](docs/screenshots/wine-details-characteristics.fr.png) | ![Wine details food](docs/screenshots/wine-details-food.fr.png) | ![Wine details locations](docs/screenshots/wine-details-locations.fr.png) | ![Wine details stock](docs/screenshots/wine-details-stock.fr.png) |

---

## ⚙️ Configuration des cartes

1. Ajouter une carte Ploc Cellar depuis le sélecteur de cartes du tableau de bord.
2. Choisir l'entrée d'intégration souhaitée, et éventuellement un titre de carte.

### - 📊 Édition de la carte 'Vue d'ensemble' (`custom:ploc-cellar-card`)

L'éditeur Vue d'ensemble regroupe l'occupation, les diagnostics et les statistiques dans des sections dépliables. Les diagnostics et les statistiques possèdent chacun des options dépendantes, affichées uniquement lorsque la fonctionnalité correspondante est activée.

[<picture>
   <img src='docs/screenshots/main-card-edit.fr.png' alt='Main card edit' style="max-height: 400px; margin: auto;" />
</picture>](docs/screenshots/main-card-edit.fr.png)

### - 🗃️ Edition de la carte 'Inventaire' (`custom:ploc-cellar-inventory-card`)

L'éditeur Inventaire regroupe les options générales et d'affichage.

[<picture>
   <img src='docs/screenshots/inventory-card-edit.fr.png' alt='Inventory card edit' style="max-height: 400px; margin: auto;" />
</picture>](docs/screenshots/inventory-card-edit.fr.png)

### - 🏷️ Edition de la carte 'Casier' (`custom:ploc-cellar-rack-card`)

L'éditeur Casier regroupe les réglages généraux, le format de sélection du casier (liste déroulante ou boutons) et les options d'en-tête ; l'option de barre d'occupation n'apparaît que si l'en-tête est activé.

[<picture>
   <img src='docs/screenshots/rack-card-edit.fr.png' alt='Rack card edit' style="max-height: 400px; margin: auto;" />
</picture>](docs/screenshots/rack-card-edit.fr.png)

---

## 🔄 Actualisation automatique

Les cartes chargent l'inventaire à leur initialisation puis s'actualisent après une synchronisation réussie. Aucun polling, rafraîchissement manuel ou identifiant d'entité n'est nécessaire. Chaque carte ne reçoit que les mises à jour du compte sélectionné. Le frontend utilise la commande WebSocket `ploc_cellar/subscribe_sync`, accessible aux utilisateurs non administrateurs et limitée à l'entrée de configuration sélectionnée ; l'événement public `ploc_cellar_sync_completed` reste disponible pour les automatisations administrateur.

> [!IMPORTANT]
> Les cartes communiquent uniquement avec Home Assistant. Elles ne se connectent pas à PLOUD et ne stockent aucun identifiant PLOC.

---

## 🏆 Qualité de l'intégration

La CI vérifie systématiquement, à chaque modification, le typage strict, la qualité du code et l'ensemble des tests techniques et fonctionnels. La version minimale déclarée de Home Assistant (2026.10.4) et la dernière version stable sont testées.\
Une CI réussie ne remplace pas un test d'installation réel et ne valide pas la disponibilité actuelle des services [PLOUD](https://www.ploc.co/sauvegarder-et-synchroniser).

---

## 🚧 Limitations et problèmes connus

- L'intégration backend repose sur des interfaces PLOUD non documentées, dont le fonctionnement a été reconstitué par un travail de recherche technique indépendant. Il ne s'agit pas d'une API publique ou officiellement prise en charge, et ces interfaces peuvent évoluer ou devenir incompatibles à tout moment, sans préavis.
- La synchronisation des caves de taille importante peut engendrer un pic de consommation mémoire.
- L'affichage des caves de taille importante peut consommer plus de mémoire
- Pas sûr de l'utilité du paramètre permettant de définir la langue des réponses PLOUD.

---

## 🛠️ Dépannage

- **Échec de l'authentification :** vérifier les identifiants [PLOC](https://www.ploc.co/) et la connectivité Home Assistant vers [PLOC](https://www.ploc.co/)/[PLOUD](https://www.ploc.co/sauvegarder-et-synchroniser).
- **Capteurs de stock en `unknown` :** les valeurs liées aux mouvements restent indisponibles tant qu'une synchronisation complète n'a pas été validée ; les compteurs physiques peuvent rester disponibles.
- **Dernière synchronisation obsolète :** une synchronisation ultérieure a échoué ; le dernier inventaire validé est conservé. Consulter les journaux Home Assistant et relancer une synchronisation depuis l'appareil Ploc Cellar.\
[![Open your Home Assistant instance and show your Home Assistant logs.](https://my.home-assistant.io/badges/logs.svg)](https://my.home-assistant.io/redirect/logs/)
- **Le type de carte est indisponible :** vérifier que Ploc Cellar Cards est installé via Marketplace et que la ressource `ploc-cellar-card.js` est enregistrée pour les tableaux de bord.
- **L'éditeur ne trouve aucune cave :** configurer d'abord l'intégration, puis recharger l'éditeur du tableau de bord.
- **La carte affiche une erreur ou aucun inventaire :** vérifier l'entrée de configuration sélectionnée et consulter les journaux Home Assistant pour les erreurs de `ploc_cellar`.\
[![Open your Home Assistant instance and show your Home Assistant logs.](https://my.home-assistant.io/badges/logs.svg)](https://my.home-assistant.io/redirect/logs/)
- **La carte ne s'actualise pas :** confirmer que la carte et la synchronisation utilisent la même entrée d'intégration. Les cartes s'actualisent après une synchronisation réussie, sans polling.

**[Ouvrir un suivi sur GitHub](https://github.com/MadMatt34/ha-ploc-cellar/issues/new)** :\
💡 Pour proposer des fonctionnalités ou des évolutions, indiquez le maximum de précisions.\
🐛 Pour signaler un problème, indiquer la version de Home Assistant et de l'intégration, les journaux pertinents et les étapes de reproduction. Ne jamais publier de mot de passe ni de jeton d'accès. Les journaux de débogage peuvent contenir des données brutes de cave : les anonymiser avant partage.

---

## 🗑️ Supprimer l'intégration

Pour supprimer l'intégration de Home Assistant

1. Aller dans **Paramètres → Appareils et services** et choisir la carte de l'intégration **Ploc Cellar**.\
   [![Open your Home Assistant instance and show an integration.](https://my.home-assistant.io/badges/integration.svg)](https://my.home-assistant.io/redirect/integration/?domain=ploc_cellar)
2. Dans la liste des appareils, pointer l'instance à supprimer.
3. A côté de cette entrée, sélectionner le menu ⋮ avec trois points. Puis, choisir **Supprimer**.
4. Si la ressource frontend a été ajoutée manuellement, supprimer `/ha-ploc-cellar/ploc-cellar-card.js` des ressources du tableau de bord ; ainsi que le dossier et fichier correspondant sur le disque.\
[![Open your Home Assistant instance and show your dashboard resources.](https://my.home-assistant.io/badges/lovelace_resources.svg)](https://my.home-assistant.io/redirect/lovelace_resources/)

---

## 🌐 Langues prises en charge

🇬🇧 English • 🇫🇷 Français

---

## ❤️ Soutenir ce projet

Vous trouvez cette intégration utile ? Ajoutez une ⭐ au projet sur GitHub !

---

## 🧪 Evolutions et versions futures

- Prendre en compte les différents formats de casiers possibles, autre que grille.
- Etablir des statistiques par casier.
- Consommation de bouteille depuis Home Assistant (sortie de stock).
- Données de diagnostics anonymisées.
- Autres ? A vous de proposer...

---

## 📚 Documentation technique complémentaire

- [Index de la documentation technique](docs/README.fr.md)
- [Architecture backend et cycle de vie](docs/ARCHITECTURE.fr.md)
- [Algorithmes d'inventaire](docs/ALGORITHMS.fr.md)
- [Correspondance des champs PLOUD](docs/PLOUD_FIELD_MAPPING.fr.md)
- [Stratégie de tests](docs/TESTS.fr.md)
- [Compatibilité backend/frontend et politique de publication](https://github.com/MadMatt34/ha-ploc-cellar-frontend/blob/main/docs/COMPATIBILITY_AND_RELEASES.fr.md)

---

## ⚖️ Licence

Ce projet est sous **Licence MIT** ; voir le fichier [LICENSE](LICENSE) pour les details.

---

## ⚠️ Avertissement

*Ploc Cellar est une intégration indépendante pour Home Assistant. Elle n'est ni affiliée à [PLOC](https://www.ploc.co) ou [PLOUD](https://www.ploc.co/sauvegarder-et-synchroniser), ni approuvée ou prise en charge par ces services.*

*L'intégration repose sur des interfaces PLOUD non documentées, dont le fonctionnement a été reconstitué par un travail de recherche technique indépendant. Il ne s'agit pas d'une API publique ou officiellement prise en charge, et ces interfaces peuvent évoluer ou devenir incompatibles à tout moment, sans préavis. PLOC a été contacté au sujet de ce travail et de l'existence éventuelle d'une interface officielle, mais aucune réponse n'avait été reçue au moment de la rédaction.*
