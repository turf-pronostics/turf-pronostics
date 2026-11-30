TURF-PRONOSTICS — KIT DE DÉMARRAGE

CONTENU
- generate.py : récupère la page source, produit feed.xml et affiche-quinte.png.
- requirements.txt : bibliothèques nécessaires.

INSTALLATION
1. Installer Python 3.
2. Ouvrir un terminal dans ce dossier.
3. Exécuter : pip install -r requirements.txt
4. Exécuter chaque jour : python generate.py

AUTOMATISATION À 08H00
Windows : utiliser le Planificateur de tâches et programmer generate.py tous les jours à 08:00.
macOS/Linux : créer une tâche cron à 08:00 (0 8 * * *).
Le fuseau horaire doit être Europe/Paris.

IMPORTANT
- Ce kit génère les fichiers localement ; il ne les héberge pas sur Internet.
- Pour disposer d'une adresse RSS publique, déposer feed.xml sur un hébergement web ou un service de stockage public.
- La publication Facebook/Instagram/X n'est pas activée par ce kit : elle nécessite des comptes professionnels/permissions API et une configuration séparée dans Make ou les outils officiels.
- Vérifier les conditions d'utilisation et obtenir l'autorisation de Turf-Pronostics avant de republier ses sélections. Conserver un lien et l'attribution à la source.
- Contrôler le résultat extrait chaque jour, notamment si la structure du site change.
- Les paris comportent des risques. Réservé aux personnes majeures. Jouez avec modération.
