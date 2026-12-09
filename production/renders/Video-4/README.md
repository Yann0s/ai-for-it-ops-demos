# Video-4 — Chapitre CLI-02 : RSAT, le client devient la console d'administration

## BandeSon

Trois capacités Windows installées depuis le client — AD DS, GPMC et DNS —
puis les consoles MMC ouvertes **à distance** : ADUC listant les deux
contrôleurs de domaine, et le Gestionnaire DNS connecté à SRV-DC avec la zone
du domaine. Le poste d'administration ne touche plus le serveur.

## Stack

- **Hermes Desktop** (Mac) — poste de pilotage.
- **Hermes Agent** (VPS) — orchestre la scène : tunnel VNC, pilote la console et la GUI, capture et compose.
- **Dockur** (serveur Linux local, ubu1) — la maquette : CLI-02 (`192.168.10.247`) face aux DC SRV-DC (`.241`) et SRV-DC2 (`.245`).

## Prompt de départ

```
> installer rsat sur le client : ad ds, gpmc, dns,
  puis ouvrir les mmc depuis le client
```

**Format :** 1920×1080 (16:9) · 2 min 39 · H.264 faststart · 25 fps — **plein cadre, cartons de consigne**
**Cible :** CLI-02, Windows 11 (Dockur / QEMU-KVM, macvlan `192.168.10.247`)

## Ce que montre la vidéo

| Étape | Détail |
|---|---|
| Installations | `add-windowscapability` ×3 : AD DS, GPMC, DNS — installed |
| Avertissement | le client local ne gère pas un domaine : il faut un compte du domaine |
| ADUC à distance | `runas /user:aiitops\administrateur mmc dsa.msc` |
| Le plan | Domain Controllers : SRV-DC + SRV-DC2 (GC, site) depuis le client |
| DNS à distance | connexion au serveur SRV-DC, zone `aiitops.local` : SOA, NS ×2, A records |

## Réalisation

Capture VNC 1 fps, composition `compose_wide.py` + spec (`prompt_rule: none`),
pillarbox 1920×662, encodage ffmpeg 30 fps faststart. Specs incluses :
prises rejouables à l'identique.

## Contenu

- `cli02-rsat.mp4` — la scène
- `specs/cli02-rsat.json` — textes et cadrage de la composition
- `README.md` — cette description
