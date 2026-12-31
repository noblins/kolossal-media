# Montage des reels Kolossal (avatar de Mathias + cartes + sous-titres)

Outil utilisé pour les reels « Actu » (actu 9, 10, 11) et repris par la lecture automatique du planning Muse.
Résultat : vidéo verticale 1080×1920, 25 i/s, avatar de Mathias, logo HIROW en haut à gauche, bandeau en haut à droite,
cartes animées (chiffres, phrases clés, appel à l'action), sous-titres mot à mot en bas, son à -15 LUFS.

## Avatar et voix (ne pas changer)
- Avatar : look HeyGen « Professional in navy blazer » **31371f5c56c04c55b38699c85510ce02** (groupe « mathias noblinski »).
  C'est l'avatar validé par Mathias (visage, voix, gestuelle). Autre look du même visage déjà utilisé : « Professional in grey blazer »
  21be80f4863f4801ae19ad8e8cda3d8e (studio, pour les actualités).
- Changer de tenue ou de décor est permis, uniquement en partant de 31371f5c… (create_look_remix, prompt de moins de 1000 caractères,
  « garder exactement le même visage »). Comparer le visage avec une image de 31371f5c… avant de s'en servir ; au moindre doute, garder 31371f5c….
  Jamais un autre avatar, jamais l'avatar de Julie ou de quelqu'un d'autre.
- Voix : voix clonée de Mathias **ce67b83495444e3b810146407c16a928**, vitesse 1,15.

## Étapes
1. **Texte** : `script.txt`, le texte lu, avec les nombres en lettres (« douze pour cent ») pour que l'alignement fonctionne.
   30 à 45 s à l'oral, accroche dès la première phrase, vouvoiement.
2. **Voix** : HeyGen `create_speech_without_player` (voix ci-dessus, vitesse 1,15) → lien .wav.
   L'environnement de Claude ne télécharge pas depuis HeyGen : pousser `queue/<nom>-voix.txt` contenant
   `media/AAAA-MM/audio/<nom>-voix-brute.wav <lien>` ; le workflow « Récupérer les vidéos HeyGen » range le fichier en 1 à 2 minutes ; `git pull`.
3. **Pauses resserrées** : `python3 tools/montage-reel/tighten.py voix-brute.wav voix.wav` puis
   `ffmpeg -i voix.wav -b:a 192k media/AAAA-MM/audio/<nom>-voix.mp3`. Committer le mp3 (et `git rm` la version brute), pousser.
4. **Avatar** : HeyGen `create_video_from_avatar` avec avatarId 31371f5c56c04c55b38699c85510ce02, audioUrl = lien raw.githubusercontent.com du mp3,
   aspectRatio 9:16, engine `heygen-avatar-6`, resolution 1080p, sans sous-titres HeyGen. Suivre avec `get_video` (toutes les 30 s).
5. **Rapatrier l'A-roll** : `queue/<nom>-aroll.txt` avec `media/AAAA-MM/raw/<nom>-aroll.mp4 <lien>` ; `git pull` ; copier l'A-roll hors du dépôt,
   puis `git rm --cached` le fichier raw et committer (« aroll hors suivi ») : les rushs ne restent pas dans le dépôt.
6. **Montage** : copier `exemple_actu11.py` dans un dossier de travail, puis réécrire :
   - `MERGE` : groupes de mots lus en lettres à afficher en chiffres ;
   - les repères `T('mot')` (début du mot dans la voix) ;
   - la liste `spec` : `(début, fin, carte, position y, animation)`.
   Cartes prêtes (reel.py, svc.py) : `el_big` (grand chiffre + étiquette), `el_big2`, `el_tq_lines` (phrase sur fond turquoise),
   `el_mag_lines` (avertissement magenta), `el_white` (carte blanche, ex. « Groupe Facebook GLP-1 TUTO »), `el_team`, `el_steps`,
   `el_rows`, `el_end` (« Chaque semaine, l'actu GLP-1 en 30 secondes »), `el_sub_pill` (« Abonnez-vous »), `pill` (« Ne remplace pas l'avis de votre médecin »).
   Bandeau en haut à droite : variable d'environnement `BANDEAU` (« Actu · Science », « Actu · France », « Service · France »…).
   Lancer : `SCRIPT=script.txt BANDEAU='Actu · France' python3 main.py aroll.mp4 apercu.jpg 1,6,12,20,28` (planche d'aperçu),
   regarder la planche, corriger, puis `python3 main.py aroll.mp4 reel.mp4` (rendu complet).
7. **Contrôles** : planche de 8 à 12 images sur toute la durée (texte lisible, rien ne déborde, sous-titres synchrones, visage de Mathias),
   durée, première image = Mathias qui parle.
8. **Son** : `ffmpeg -i reel.mp4 -af loudnorm=I=-15:TP=-1.5:LRA=11 -c:v copy -c:a aac -b:a 192k reel-n.mp4`.
9. **Couverture** (facultatif) : voir `exemple_couverture_actu11.py`.
10. **Publication** : committer `media/AAAA-MM/videos/<nom>.mp4` (fichier par fichier, jamais `git add media/` en bloc), pousser,
    puis Buffer `upload_asset` avec le lien raw.githubusercontent.com et créer les publications.

## Règles de contenu
Vouvoiement ; pas de conseil médical personnel ; « Ne remplace pas l'avis de votre médecin » à l'écran et dans la légende ;
aucun chiffre de perte de poids ; pas de sources ; le compte ne prend pas le traitement (aucun vécu à la première personne) ;
fin vers hirow.me ou le groupe Facebook GLP-1 TUTO.
