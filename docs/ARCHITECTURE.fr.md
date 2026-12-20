# Architecture backend et cycle de vie

Ce document décrit les frontières internes et le cycle de vie de l'intégration. Les instructions destinées aux utilisateurs figurent dans le [README](../README.md) et le [README français](../README.fr.md).

## Responsabilités des composants

L'intégration est un client Home Assistant en lecture seule de PLOC/PLOUD. PLOUD reste la source de vérité.

- `auth.py` gère la connexion PLOC et l'activation PLOUD.
- `ploud.py` implémente le transport PLOUD, la signature des requêtes, la validation des réponses et la conversion des enregistrements sources.
- `models.py` définit le modèle d'inventaire local ainsi que ses règles de sérialisation et d'intégrité.
- `coordinator.py` gère la synchronisation, la construction d'un état candidat, la persistance et la publication des mises à jour réussies.
- `sensor.py` et `button.py` exposent les capteurs de synthèse et les commandes de synchronisation manuelle.
- `views.py` sert les images de vins mises en cache par un endpoint Home Assistant authentifié.
- `services.yaml` et l'enregistrement du service exposent l'action de réponse `ploc_cellar.get_inventory`.
- `types.py` centralise les structures typées partagées ; `const.py` contient les constantes de l'intégration.

Les sources du frontend sont maintenues dans un dépôt public distinct, tandis que les cartes compilées sont distribuées avec cette intégration. Elles communiquent avec le backend par l'intermédiaire de Home Assistant et n'appellent pas directement PLOC ou PLOUD. Le contrat public du service et des notifications est décrit dans [BACKEND_CONTRACT.fr.md](BACKEND_CONTRACT.fr.md), qui fait référence dans ce dépôt.

## Isolation des entrées de configuration

Chaque entrée possède ses données d'activation, son coordinateur, son inventaire persistant, son curseur de synchronisation et son cache privé d'images. Plusieurs entrées sont prises en charge ; aucun état ne doit fuiter d'un compte à l'autre.

Le jeton d'accès PLOUD et l'UUID d'appareil généré sont conservés dans l'entrée de configuration Home Assistant. Le mot de passe PLOC et le jeton de session PLOC de courte durée ne sont pas persistés. Une réauthentification renouvelle le jeton d'activation PLOUD tout en conservant l'UUID d'appareil PLOUD enregistré dans l'entrée de configuration. Le rejet du jeton PLOUD est reconnu pour les réponses HTTP 401 ainsi que pour les réponses HTTP 403 accompagnées du code d'erreur `10` ou `20`, afin que le mécanisme de réauthentification de l'entrée puisse traiter les réponses actuelles comme historiques.

Chaque entrée chargée crée et possède une session HTTP Home Assistant distincte, dotée d'un `DummyCookieJar` : les sessions ne partagent donc aucun cookie, et le protocole PLOUD continue d'authentifier explicitement chaque requête. Home Assistant détache automatiquement les sessions gérées à l'arrêt et au déchargement d'une entrée ; l'intégration détache également explicitement sa session persistante après le déchargement réussi des plateformes ou en cas d'échec de l'initialisation. La connexion initiale et la réauthentification utilisent chacune une session temporaire sans cookie, détachée dès la fin de l'opération. Le connecteur Home Assistant reste partagé pour conserver la gestion standard du TLS et des connexions ; seules la session et les données de cookies sont isolées.

## Frontière d'authentification

Lors de l'initialisation, l'intégration effectue les opérations suivantes :

1. Se connecter au compte PLOC par le endpoint d'authentification PLOC.
2. Utiliser le jeton de session obtenu pour activer PLOUD pour l'application Home Assistant.
3. Valider la réponse d'activation et extraire le jeton d'accès PLOUD.
4. Générer un UUID d'appareil pour cette entrée et persister les données d'activation.
5. Démarrer la première synchronisation en lecture seule.

Les endpoints concrets ainsi que les détails privés de requête et de signature restent des détails d'implémentation : les interfaces amont ne sont pas documentées et peuvent évoluer. Ne pas les présenter comme une API publique prise en charge. Les sources de référence sont `auth.py`, `ploud.py` et `const.py`.

## Traitement des réponses HTTP et diagnostics

Les réponses JSON externes sont lues progressivement au moyen du lecteur à taille bornée défini dans `http.py`. Les réponses de connexion PLOC et d'activation PLOUD sont limitées à 1 Mio ; les réponses de synchronisation PLOUD à 32 Mio ; les corps d'erreur d'authentification des documents PLOUD à 1 Mio. Le lecteur vérifie le `Content-Length` lorsqu'il est valide et applique également la limite pendant la lecture du flux : un en-tête absent ou inexact ne permet donc pas de contourner cette protection. Les réponses trop volumineuses ou mal formées suivent les chemins d'erreur d'authentification ou de transport prévus, sans être acceptées comme données partielles.

Les journaux de diagnostic évitent de déverser les enregistrements PLOUD complets ou les valeurs individuelles de la cave. Les diagnostics de synchronisation et de stock conservent des compteurs agrégés et des informations d'état plutôt que les noms de vins, les identifiants d'enregistrements ou les calculs de stock par vin. Cela réduit l'exposition des données dans les journaux, sans garantir que chaque entrée de journal opérationnelle soit dépourvue de contexte sensible ; vérifier et anonymiser les journaux avant tout partage.

Les diagnostics d'authentification ne contiennent que l'opération et le statut HTTP ; les URL de requête, corps de réponse, messages fournis par le serveur, identifiants, en-têtes et textes bruts des exceptions de transport sont exclus. Les échecs du coordinateur ne conservent qu'une catégorie contrôlée et le type d'exception, sans message ni trace de pile susceptible de contenir des identifiants d'enregistrements fournis par le serveur. Cette politique concerne les journaux de l'intégration ; Home Assistant, aiohttp ou d'autres composants de la plateforme peuvent toujours émettre leurs propres diagnostics de transport selon leur niveau de journalisation.

## Cycle de synchronisation

Une actualisation du coordinateur peut être déclenchée par l'intervalle configuré, le bouton de synchronisation différentielle ou le bouton de synchronisation complète.

L’intervalle périodique est configuré en heures entières, de 1 à 24 heures (6 heures par défaut). Seule l’option `scan_interval_hours` est lue. Les anciennes valeurs `scan_interval` exprimées en minutes sont ignorées et ne sont pas converties ; si l’option en heures est absente ou invalide, la valeur par défaut de six heures est utilisée.

- La synchronisation différentielle demande les changements depuis le curseur PLOUD persisté.
- La synchronisation complète demande un instantané intégral et reconstruit l'inventaire candidat.
- Un instantané complet de récupération peut être demandé lorsqu'un delta ne peut pas être résolu de manière sûre avec les références locales.
- Les changements sont appliqués à un modèle candidat. Sa validation et sa persistance doivent réussir avant le remplacement de l'inventaire actif en mémoire et de son curseur.
- Une requête échouée, une charge utile invalide ou un échec de persistance ne doit ni publier un inventaire partiel ni avancer le curseur actif.
- Après un échec de synchronisation ultérieur, le dernier inventaire validé reste disponible et est signalé comme obsolète.

Les règles détaillées de fusion, de suppression, de curseur, de reconstruction du stock et de cycle de vie du cache figurent dans [ALGORITHMS.fr.md](ALGORITHMS.fr.md).

## Notifications après mise à jour réussie

Après validation, persistance et activation du modèle candidat, l'intégration :

- met à jour les données actives du coordinateur ;
- émet l'événement public `ploc_cellar_sync_completed` pour les automatisations administrateur ;
- notifie les abonnés frontend de l'entrée concernée via la commande WebSocket `ploc_cellar/subscribe_sync`.

L'événement public contient les métadonnées de synchronisation et les changements effectifs d'identifiants d'objets. La notification d'abonnement frontend est volontairement vide : elle sert uniquement de signal d'invalidation, après lequel la carte appelle `ploc_cellar.get_inventory`.

Home Assistant réserve les abonnements aux événements personnalisés aux administrateurs. Le frontend utilise donc la commande WebSocket authentifiée dédiée plutôt que l'événement public. La charge utile, les champs et les garanties de cycle de vie sont définis dans [BACKEND_CONTRACT.fr.md](BACKEND_CONTRACT.fr.md).

## Stockage de l'inventaire et des images

L'instantané d'inventaire et le curseur de synchronisation correspondant sont stockés avec le Store persistant de Home Assistant. Le cache d'images est séparé, privé à l'entrée de configuration et servi uniquement par un endpoint authentifié. La synchronisation le réconcilie avec les références `im`/`ci` des vins ; les fichiers sont contrôlés (fichier ordinaire, signature du format et limite de 3 Mio) avant réutilisation comme avant leur exposition.

Les téléchargements d'images sont facultatifs et ne doivent pas faire échouer une synchronisation d'inventaire valide. Une mise à jour de document modifie l'URL locale de l'image afin que les clients puissent invalider une URL objet déjà mise en cache. La suppression d'une entrée supprime son inventaire et son cache d'images.

La recherche d'une image en cache effectue des vérifications synchrones du système de fichiers et parcourt les répertoires. Les appelants asynchrones doivent déporter ces opérations vers l'exécuteur Home Assistant. La synchronisation des images y déporte chaque recherche en cache, la vue d'image authentifiée y déporte la résolution du chemin sécurisé et le service `ploc_cellar.get_inventory` y exécute en une seule fois la construction complète de la réponse. Les accès au système de fichiers et la construction de la réponse restent ainsi hors de la boucle d'événements, tout en conservant les helpers synchrones et sans déclencher un appel à l'exécuteur pour chaque image de vin.

Voir [PLOUD_FIELD_MAPPING.fr.md](PLOUD_FIELD_MAPPING.fr.md) pour la correspondance des champs sources et [ALGORITHMS.fr.md](ALGORITHMS.fr.md) pour les règles de persistance et de cache.

## Invariants de maintenance

- Ne jamais envoyer de mutation de cave à PLOUD.
- Isoler les données, inventaires, curseurs et caches de chaque entrée.
- Ne jamais avancer le curseur validé avant la persistance de l'instantané correspondant.
- Ne notifier aucun consommateur avant un commit réussi.
- Conserver dans les totaux physiques les positions non résolues ; ne jamais les convertir silencieusement en positions vides.
- Traiter un historique de mouvements incomplet comme une donnée incomplète, jamais comme un stock nul.
- Maintenir le contrat de réponse backend en cohérence avec les types frontend, les assertions de compilation et les tests de contrat.
