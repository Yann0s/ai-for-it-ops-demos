# Video-5 — Chapitre CLI-02 : le fond d'écran Mistral imposé par GPO

## BandeSon

Une GPO « Fond Ecran Mistral » est créée depuis le client (GPMC ouvert en
compte du domaine) et liée au domaine : la stratégie « Papier peint du
Bureau » pointe vers `\\srv-dc\NETLOGON\mistral-wallpaper.jpg` — le logo M
pixel de Mistral, posé sur le partage NETLOGON du contrôleur. `gpupdate`,
déconnexion du compte local, connexion avec le compte du domaine : le logo
s'affiche plein écran dès l'ouverture de session.

## Stack

- **Hermes Desktop** (Mac) — poste de pilotage.
- **Hermes Agent** (VPS) — orchestre la scène : tunnel VNC, pilote la console et la GUI, capture et compose.
- **Dockur** (serveur Linux local, ubu1) — la maquette : CLI-02 (`192.168.10.247`), DC SRV-DC (`.241`, NETLOGON).

## Prompt de départ

```
> gpo fond d'ecran avec logo mistral :
  creer la gpo, la lier, gpupdate, et montrer le resultat a la connexion
```

**Format :** 1920×1080 (16:9) · 2 min 47 · H.264 faststart · pillarbox 1920×662
**Cible :** CLI-02, Windows 11 (Dockur / QEMU-KVM, macvlan `192.168.10.247`)

## Ce que montre la vidéo

| Étape | Détail |
|---|---|
| GPMC | GPO « Fond Ecran Mistral » créée et liée au domaine |
| GPME | Bureau → Bureau → « Papier peint du Bureau » → Activé |
| Image | UNC `\\srv-dc\NETLOGON\mistral-wallpaper.jpg` (logo M pixel officiel) |
| Application | `gpupdate /force` sans erreur |
| Résultat | déconnexion User02 → connexion domaine → **logo Mistral plein écran** |

## Réalisation

Capture VNC 1 fps, composition `compose_wide.py` + spec (`prompt_rule: none`),
pillarbox 1920×662, encodage ffmpeg 30 fps faststart. Specs incluses : prises
rejouables à l'identique. Le logo vient du kit de marque Mistral (variante
gradient), composé en 1920×1080 sur fond sombre.

## Contenu

- `cli02-gpo.mp4` — la scène
- `specs/cli02-gpo.json` — textes et cadrage de la composition
- `README.md` — cette description
