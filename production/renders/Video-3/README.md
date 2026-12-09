# Video-3 — Chapitre CLI-02 : la jonction au domaine en mode graphique

## BandeSon

Le client CLI-02 rejoint le domaine `aiitops.local` sans ligne de commande :
Claude Code ouvre `sysdm.cpl`, vérifie l'état du groupe de travail et guide
l'opérateur pas à pas. Le domaine et le nom d'utilisateur sont lus dans un
fichier local ; le mot de passe est collé depuis le coffre et n'apparaît
jamais en clair. « Bienvenue dans le domaine » — puis l'agent déclenche le
redémarrage lui-même.

## Stack

- **Hermes Desktop** (Mac) — poste de pilotage.
- **Hermes Agent** (VPS) — orchestre la prise : pilote VNC, presse-papiers, capture 1 fps, composition.
- **Dockur** (serveur Linux local, ubu1) — la maquette : CLI-02, Windows 11, `192.168.10.246/.247`.
- **Claude Code** 2.1.340 (CLI-02, Sonnet 5.5) — l'agent qui guide la manipulation.

## Consigne envoyée

```
> Join this computer to the domain aiitops.local. The domain and username
  are in C:\temp\domain-join.txt. Do not look for or print any password -
  I will type it myself in the dialog. Then reboot.
```

**Format :** 1920×1080 (16:9) · 3 min 05 · H.264 faststart · 25 fps
**Cible :** CLI-02, Windows 11 (Dockur / QEMU-KVM, macvlan `192.168.10.246`)

## Ce que montre la vidéo

| Temps | Étape | Détail |
|---|---|---|
| 0:00 | Carton | L'agent ouvre la console système |
| 0:03 | Consigne | Claude Code reçoit la consigne et lance `sysdm.cpl` |
| 0:26 | Carton | Saisie du domaine |
| 0:30 | GUI | Case « Domaine » cochée, `aiitops.local` saisi |
| 0:55 | Carton | Authentification |
| 0:59 | GUI | `AIITOPS\ItOpsAdm`, mot de passe collé (points uniquement) |
| 1:48 | Carton | Bienvenue dans le domaine |
| 1:52 | GUI | « Bienvenue dans le domaine aiitops.local » + `CLI-02.aiitops.local` |
| 2:08 | Carton | Redémarrage |
| 2:11 | Terminal | L'agent redémarre, écran de verrouillage |

**Vérifié après reboot :** `PartOfDomain = True`, `nltest /sc_verify` →
`NERR_Success` vers `\\SRV-DC.aiitops.local`.

## Réalisation

**Révision 2 (09/12/2026).** La v1 était composée par `compose_wide.py`
en trois bandes, avec un `crop 1920×662` étiré vers 1920×1080 : le bas de
l'écran était perdu et le texte grossi de 1,63×. Le rendu ne passait pas.

La v2 refait la prise de zéro et change de pipeline :

- **police Windows Terminal portée à 22** (défaut 16) et fenêtre maximisée ;
- **`compose_full.py`** — capture 1920×1080 utilisée telle quelle, aucun crop,
  aucun étirement, carton pleine page avant chaque scène.

**Limite connue :** les scènes d'interface gardent des fenêtres Windows de
~400×300 px dans un cadre 1920×1080. Lisibles sur un écran de bureau, pas sur
mobile. La correction (VM en 1280×720 pour les scènes GUI) n'a pas été
appliquée ici — la prise est acceptée en l'état.

**Exclu du montage :** les essais de lancement (Edge, tâches planifiées), et
surtout la **première prise** où l'agent a recopié le mot de passe en clair
dans sa réponse. Ces frames (≈250-280) ne sont pas montées ; le mot de passe
correspondant doit être considéré comme compromis et rotationné en fin de série.

## Contenu

- `cli02-join.mp4` — la scène (3:05)
- `specs/cli02-join.json` — timeline : frames in/out, vitesses, cartons
- `README.md` — cette description
