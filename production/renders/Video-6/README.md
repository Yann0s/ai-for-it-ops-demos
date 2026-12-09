# Video-6 — Chapitre CLI-02 : l'agent pilote le domaine depuis le client

## BandeSon

Vibe (Mistral) tourne sur le poste d'administration, en session du domaine.
La consigne : ouvrir la console Utilisateurs et Ordinateurs Active Directory
et montrer les deux contrôleurs. L'agent lance `dsa.msc` lui-même, exécute
l'inventaire des contrôleurs en PowerShell en lecture seule — noms, sites,
adresses IP — puis guide l'opérateur dans la navigation jusqu'à l'OU
« Domain Controllers » : SRV-DC et SRV-DC2, listés depuis le client.

## Stack

- **Hermes Desktop** (Mac) — poste de pilotage.
- **Hermes Agent** (VPS) — orchestre la scène : tunnel VNC, pilote la console et la GUI, capture et compose.
- **Dockur** (serveur Linux local, ubu1) — la maquette : CLI-02 (`192.168.10.247`), DC SRV-DC (`.241`) et SRV-DC2 (`.245`).

## Prompt de départ

```
> vibe : ouvre aduc et montre les deux controleurs du domaine
```

**Format :** 1920×1080 (16:9) · 1 min 42 · H.264 faststart · pillarbox 1920×662
**Cible :** CLI-02, Windows 11 (Dockur / QEMU-KVM, macvlan `192.168.10.247`)

## Ce que montre la vidéo

| Étape | Détail |
|---|---|
| L'agent agit | Vibe lance `dsa.msc` lui-même (processus MMC) |
| Inventaire | PowerShell lecture seule : SRV-DC `.241` / SRV-DC2 `.245`, sites |
| Navigation guidée | l'opérateur déplie le domaine → OU Domain Controllers |
| Le plan | SRV-DC et SRV-DC2 listés (Ordinateur, GC, site) depuis le client |

**Nuance honnête :** le mode computer use de Vibe (plan Free/hosted) n'a pas
d'outil de pilotage d'écran connecté dans cette session — l'agent pilote via
ses commandes et guide l'opérateur. Un plan supérieur qui expose le
computer-use permettrait un pilotage 100 % agent, refilmable à l'identique.

## Réalisation

Capture VNC 1 fps, composition `compose_wide.py` + spec (`prompt_rule: none`),
pillarbox 1920×662, encodage ffmpeg 30 fps faststart. Specs incluses.

## Contenu

- `cli02-mcp.mp4` — la scène
- `specs/cli02-mcp.json` — textes et cadrage de la composition
- `README.md` — cette description
