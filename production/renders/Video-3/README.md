# Video-3 — Chapitre CLI-02 : la jonction au domaine en mode graphique

## BandeSon

Le client CLI-02 rejoint le domaine `aiitops.local` sans ligne de commande :
Vibe ouvre `sysdm.cpl`, vérifie l'état du groupe de travail et guide
l'opérateur pas à pas. Les identifiants du domaine sont pré-étapés dans un
fichier local, le mot de passe est collé via le presse-papiers (jamais
affiché). « Bienvenue dans le domaine » — puis le redémarrage est déclenché
depuis l'interface.

## Stack

- **Hermes Desktop** (Mac) — poste de pilotage : on lance la prise et on suit l'exécution.
- **Hermes Agent** (VPS) — orchestre la scène : tunnel VNC, pilote la console et la GUI, capture les frames et compose.
- **Dockur** (serveur Linux local, ubu1) — la maquette : CLI-02, Windows 11, disque 64 Go qcow2, `192.168.10.247`.

## Prompt de départ

```
> le pc CLI-02 doit rejoindre le domaine aiitops.local en mode graphique :
  vibe ouvre la fenetre systeme, guide-moi, c'est moi qui clique.
```

**Format :** 1920×1080 (16:9) · 2 min 20 · H.264 faststart · pillarbox 1920×662
**Cible :** CLI-02, Windows 11 (Dockur / QEMU-KVM, macvlan `192.168.10.247`)

## Ce que montre la vidéo

| Étape | Détail |
|---|---|
| Vibe ouvre la console | `sysdm.cpl` lancé par l'agent, état workgroup vérifié |
| Jonction guidée | Modifier → Domaine `aiitops.local` → OK |
| Identifiants | compte du domaine, mot de passe collé (jamais affiché) |
| Bienvenue | « Bienvenue dans le domaine aiitops.local » |
| Redémarrage | déclenché depuis l'interface, écran de verrouillage |

**Vérifié après reboot :** `PartOfDomain = True`, localisateur de DC OK.

## Réalisation

Capture VNC 1 fps pilotée par l'agent (clics GUI via VNC, secret via
presse-papiers), composition `compose_wide.py` + spec (`prompt_rule: none`),
pillarbox 1920×662 (tout l'écran visible), encodage ffmpeg 30 fps faststart.
La prise est rejouable : specs incluses, snapshot `CLI-02_OK_CLI-IA` en amont.

## Contenu

- `cli02-join.mp4` — la scène
- `specs/cli02-join.json` — textes et cadrage de la composition
- `README.md` — cette description
