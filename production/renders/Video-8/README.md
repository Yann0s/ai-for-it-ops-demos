# Video-8 — Épisode 8.1 : les preuves PKI, à la main puis par l'agent

> Statut : **en cours de tournage**. Les prises d'agents (séquences A/B/C) ne sont pas
> encore filmées ; la scène des preuves manuelles est filmée mais pas composée.

## Ce que montre le chapitre

Le même parcours PKI, deux fois : d'abord à la souris dans les consoles Windows
(console de l'autorité, conteneurs de l'annuaire), ensuite **par l'agent** — Claude
Code, Mistral Vibe, Antigravity — qui interroge `windows-mcp` en langage naturel.

| Scène | Contenu | Prise |
|---|---|---|
| `e8-scene1` | Preuves manuelles : certificat feuille, chaîne à trois niveaux, `certutil -urlfetch`, console `certsrv` du DC, conteneurs PKI dans l'annuaire | faite (frames 1920×1080) |
| `e8-scene2` | Claude Code (CLI-02) interroge la PKI via le MCP | à tourner |
| `e8-scene3` | Mistral Vibe, même demande | à tourner |
| `e8-scene4` | Antigravity (Mac), même parcours en GUI | à tourner |

## Ce que le MCP expose réellement (vérifié le 16/12)

`tools/list` sur `http://192.168.10.249:8010/mcp` : **42 outils**. Groupe AD CS (7) :
`win_adcs_ca_info`, `win_install_adcs_ca`, `win_get_ca_certificate`,
`win_list_ca_templates`, `win_sign_csr`, `win_ca_request`, `win_install_ca_chain`.

Mesuré sur l'ICA `AIITOPS-Issuing-CA` :

- `win_adcs_ca_info` → nom, type « autorité secondaire d'entreprise » — **OK**
- `win_get_ca_certificate` → le PEM de l'ICA — **OK**
- `win_list_ca_templates` → `CertUtil: 0x800704dc (WIN32: 1244 ERROR_NOT_AUTHENTICATED)`
  — l'identité NTLM du MCP n'a pas les droits de lecture sur les modèles. **C'est le
  plan « l'appel qui échoue proprement »**, à garder au montage.

## Réalisation

Pipeline du dépôt : capture VNC (`production/vm_capture.py`), composition plein cadre
(`production/compose_full.py`), cartons de consigne. Aucun recadrage : la capture
1920×1080 est utilisée telle quelle.

## Limite assumée : pas de liste des modèles

`win_list_ca_templates` échoue pour **tous** les clients, quel que soit le compte :
`certutil -CATemplates` renvoie `0x800704dc (ERROR_NOT_AUTHENTICATED)`. L'identité du service
est vérifiée (`aiitops\administrateur` sur `SRV-PKI-ICA`) : le blocage n'est pas un droit mais
le **double saut NTLM** — la commande s'exécute sur l'ICA, qui ne peut pas s'authentifier
auprès d'AD depuis là, et c'est dans AD que vivent les modèles.

La liste des certificats délivrés, elle, reste disponible (`certutil -view` sur la base locale
de la CA) : c'est elle qui porte la démonstration.

**À faire (épisode dédié à la délégation)** : réparer le service CredSSP `:8011` sur
`srv-lnx01` (`Enable-WSManCredSSP -Role Server` côté ICA, transport `credssp` +
`requests-credssp` côté service). Décision du 17/12 : garder les prises actuelles en attendant.

## Contenu

| Fichier | Durée | Agent / client | Ce qu'on y voit |
|---|---|---|---|
| `e8-scene2-claude-code.mp4` | 1 min 13 | Claude Code 2.1.351 | 6 appels MCP, tableau des 3 certificats délivrés, deux remarques de l'agent |
| `e8-scene3-vibe.mp4` | 1 min 04 | Mistral Vibe 3.2.4 (GLM 5.3 Flash) | approbation outil par outil, tableau des délivrés, échec des modèles expliqué |
| `e8-scene4-antigravity.mp4` | 2 min 10 | Antigravity CLI 1.5.32 (Gemini 4.1 Nano) | 6 appels, délivrés **avec le modèle**, reconstitution des IDs 1-3, double saut nommé |

Les durées sont mesurées à `ffprobe`, pas estimées.

- `specs/` — une spec par scène (timeline exacte, crop, vitesse, carton)
- `README.md` — cette description
