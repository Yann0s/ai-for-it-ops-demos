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

**Format :** 1920×1080 (16:9) · 3 min 27 s · H.264 faststart · 25 fps
**Cible :** CLI-02, Windows 11 (Dockur / QEMU-KVM, macvlan `192.168.10.246`)

## Introduction — le MCP en 37 outils

Six cartons ouvrent l'épisode et balaient les 37 outils exposés par
`windows-mcp`, par groupe, avec le cas d'usage qui justifie le groupe :

| Groupe | Outils | Cas d'usage montré |
|---|---|---|
| **Général** (10) | `win_run_powershell`, `win_run_powershell_json`, `win_run_command`, `win_system_info`, `win_list_features`, `win_install_feature`, `win_get_service`, `win_restart_service`, `win_rename_computer`, `win_reboot` | Inventorier, installer un rôle, redémarrer — sans RDP |
| **AD DS** (13) | `win_ad_domain_info`, `win_promote_to_dc`, users (list/get/create/set-password/delete), groups (list/create/add-member), OUs (list/create), `win_list_ad_computers` | Une forêt, une OU, dix comptes — en une phrase |
| **DNS** (5) | `win_list_dns_zones`, `win_get_dns_records`, `win_add_dns_a_record`, `win_add_dns_cname`, `win_remove_dns_record` | Publier un service : zone, enregistrement A, alias CNAME |
| **DHCP** (4) | `win_list_dhcp_scopes`, `win_create_dhcp_scope`, `win_list_dhcp_leases`, `win_add_dhcp_reservation` | Réserver l'adresse d'une machine depuis l'annuaire |
| **AD CS** (5) | `win_adcs_ca_info`, `win_install_adcs_ca`, `win_get_ca_certificate`, `win_list_ca_templates`, `win_sign_csr` | PKI interne : CA, modèles, export PEM, signature de CSR |

Les cinq groupes totalisent bien 37 outils (vérifié sur `tools/list` du
serveur, pas sur la documentation).

## Ce que montre la vidéo

| Temps | Étape | Détail |
|---|---|---|
| 0:00 | Carton | windows-mcp — 37 outils, un serveur MCP dans le domaine |
| 0:04 | Carton | Général (10) — inventorier, installer un rôle, redémarrer |
| 0:09 | Carton | AD DS (13) — forêt, OU, comptes, groupes |
| 0:15 | Carton | DNS (5) — zones, A, CNAME, suppression |
| 0:20 | Carton | DHCP (4) — étendues, baux, réservations |
| 0:26 | Carton | AD CS (5) — CA, modèles, PEM, signature de CSR |
| 0:31 | Carton | SRV-LNX01 — l'annuaire comme seule identité |
| 0:34 | Identité | `ssh` par clé, `id -un` = compte AD, `sudo -n id` = root |
| 0:58 | Annuaire | PowerShell : SRV-LNX01, `pc-linux-gnu`, `.249`, DN complet |
| 1:12 | Carton | Le domaine en une phrase |
| 1:15 | La phrase | Claude Code tape la consigne, premier appel MCP |
| 1:52 | Le refus | DSRM non conforme : l'agent demande une décision |
| 2:30 | Relance | DSRM conforme déposé, promotion relancée |
| 2:45 | La forêt | « The forest is up » — `aiitops-demo.local` |
| 3:02 | Les comptes | Tableau des 10 `lab.userNN` |
| 3:24 | Carton | 1 forêt · 1 DC · 10 comptes |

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

- `e2-domaine-en-une-phrase.mp4` — la scène (3:27)
- `specs/e2-domaine-en-une-phrase.json` — timeline exacte : frames in/out, vitesses, crops, cartons
- `README.md` — cette description
