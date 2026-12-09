# Video-7 — Épisode 2 : le domaine en une phrase

## BandeSon

Trois prises sur le poste d'administration CLI-02, sans coupure de récit :
un serveur **Ubuntu 26.04 LTS (SRV-LNX01)** entre dans l'annuaire
`aiitops.local` (SSSD), il y héberge le MCP **windows-mcp**, et depuis
Claude Code une **seule phrase** en anglais naturel produit un contrôleur
de domaine complet.

1. **L'annuaire comme seule identité** — `ssh -l itopsadm@aiitops.local`
   (clé SSH, aucun mot de passe tapé) → `id -un` renvoie le compte AD →
   `sudo -n id` renvoie `uid=0(root)`. Le Linux est administré par le
   compte de l'annuaire, pas par un compte local.
2. **L'annuaire connaît le serveur** — PowerShell : `SRV-LNX01`,
   `OperatingSystem: pc-linux-gnu`, `192.168.10.249`,
   `CN=SRV-LNX01,CN=Computers,DC=aiitops,DC=local`.
3. **La phrase** — « *Rename this server to SRV-DC3, install the AD-DS role,
   promote it to a new forest aiitops-demo.local using the DSRM password
   from C:\temp\dsrm.txt, then create an OU named Lab and 10 users in it.* »
   L'agent renomme, installe le rôle, puis **s'arrête** : le DSRM fourni ne
   respecte pas la politique de complexité. Il refuse d'en inventer un
   (« A DSRM password is a recovery credential, so you should choose it »).
   Après correction : forêt créée, OU `Lab`, 10 comptes `lab.user01..10`.

## Stack

- **Hermes Agent** (VPS) — orchestre : tunnel VNC, frappe contrôlée, capture 1 fps, montage.
- **Dockur / QEMU-KVM** (ubu1) — la maquette : CLI-02 (`.246`), SRV-DC (`.241`), SRV-LNX01 (`.249`), SRV-DC3 (`.253`).
- **windows-mcp** (dr-stutters) — 37 outils, transport `streamable-http` sur `192.168.10.249:8000/mcp`.
- **Claude Code** 2.1.339 (CLI-02, Sonnet 5.5) — le client MCP.

## Prompt de départ

```
> Rename this server to SRV-DC3, install the AD-DS role, promote it to a
  new forest aiitops-demo.local using the DSRM password from
  C:\temp\dsrm.txt, then create an OU named Lab and 10 users in it.
```

**Format :** 1920×1080 (16:9) · 2 min 55 s · H.264 faststart · 25 fps
**Cible :** CLI-02, Windows 11 (Dockur / QEMU-KVM, macvlan `192.168.10.246`)

## Ce que montre la vidéo

| Temps | Étape | Détail |
|---|---|---|
| 0:00 | Carton | SRV-LNX01 — l'annuaire comme seule identité |
| 0:03 | Identité | `ssh` par clé, `id -un` = compte AD, `sudo -n id` = root |
| 0:27 | Annuaire | PowerShell : SRV-LNX01, `pc-linux-gnu`, `.249`, DN complet |
| 0:41 | Carton | Le domaine en une phrase |
| 0:44 | La phrase | Claude Code tape la consigne, premier appel MCP |
| 1:21 | Le refus | DSRM non conforme : l'agent demande une décision |
| 1:59 | Relance | DSRM conforme déposé, promotion relancée |
| 2:14 | La forêt | « The forest is up » — `aiitops-demo.local` |
| 2:31 | Les comptes | Tableau des 10 `lab.userNN` |
| 2:52 | Carton | 1 forêt · 1 DC · 10 comptes |

**Nuance honnête :** le mot de passe initial généré par l'agent pour les
10 comptes est **volontairement exclu du montage** (il apparaît à l'écran
dans les frames 1491–1539). Le tableau final suffit à prouver la création.
Ce mot de passe doit être considéré comme compromis : rotation à faire avant
toute réutilisation du lab.

## Réalisation

Capture VNC 1 fps (`cap_long.py`, 1586 frames). Découpage manuel après
repérage des moments clés ; encodage ffmpeg par segment (`-framerate` =
vitesse, `-t` = durée, `-r 25` en sortie), cartons générés en Pillow,
concaténation `-c copy -movflags +faststart`.

Les **essais ADUC**, les **runas ratés** et les messages
« *n'est pas reconnu* » / « *commande introuvable* » sont exclus : ce sont
des tentatives de mise au point, pas de la démonstration.

## Contenu

- `e2-domaine-en-une-phrase.mp4` — la scène (2:55)
- `specs/e2-domaine-en-une-phrase.json` — timeline exacte : frames in/out, vitesses, crops, cartons
- `README.md` — cette description
