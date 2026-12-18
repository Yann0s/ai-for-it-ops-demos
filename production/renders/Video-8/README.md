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

## Limite et sa réparation : double saut NTLM → CredSSP

Sur le transport **NTLM** (`:8010`), `win_list_ca_templates` échoue pour **tous** les clients,
quel que soit le compte : `certutil -CATemplates` renvoie `0x800704dc (ERROR_NOT_AUTHENTICATED)`.
L'identité du service est vérifiée (`aiitops\administrateur` sur `SRV-PKI-ICA`) : le blocage n'est
pas un droit mais le **double saut NTLM** — la commande s'exécute sur l'ICA, qui ne peut pas
s'authentifier auprès d'AD depuis là, et c'est dans AD que vivent les modèles.

La liste des certificats délivrés, elle, reste disponible (`certutil -view` sur la base locale
de la CA) : c'est elle qui porte la démonstration dans les prises NTLM.

**Réparation CredSSP (`:8011`) — faite le 18/12, vérifiée :**

1. `Enable-WSManCredSSP -Role Server` + `Set-Item WSMan:\localhost\Service\Auth\CredSSP $true`
   sur l'ICA (`win_run_powershell` via le transport NTLM existant).
2. Le listener HTTPS (`:5986`) était **configuré mais mort** : le certificat référencé par le
   listener avait disparu de `Cert:\LocalMachine\My` (aucun certificat machine du tout), donc
   la liaison `http.sys` ne s'installait jamais — `curl https://...:5986` resetait la connexion.
   Recréé : `New-SelfSignedCertificate -DnsName 'SRV-PKI-ICA.aiitops.local'` (thumbprint
   `DFD04AA19D4279E6A20FBBA0F3D1E3845D1AB405`), puis listener via **`New-WSManInstance`**
   (le `winrm create` de la doc Microsoft dit « créé » mais n'installe rien si le certificat
   est absent — le piège du jour). Vérifié : `netsh http show sslcert` liste la liaison
   `0.0.0.0:5986` avec le hash du certificat.
3. `requests-credssp` installé dans le venv du service MCP sur `srv-lnx01` (via
   `python3 -m pip install --target`, le venv n'a ni pip ni uv).
4. Résultat mesuré : `win_system_info`, `win_adcs_ca_info` et **`win_list_ca_templates`**
   répondent tous via `:8011` — la liste des 11 modèles apparaît. NTLM `:8010` reste intact
   (même échec documenté des modèles), donc les prises tournées ce jour restent valides.

Le transport NTLM et le transport CredSSP coexistent : **deux serveurs MCP, deux récits** —
« ce qui échoue proprement » et « ce que la délégation débloque ». Matière de l'épisode dédié.

## Contenu

| Fichier | Durée | Agent / client | Ce qu'on y voit |
|---|---|---|---|
| `e8-scene1-preuves-manuelles.mp4` | 2 min 38 | **aucun agent** | certificat + chaîne + urlfetch, console `certsrv` du DC (modèles, délivrés), conteneurs `Public Key Services` dans l'annuaire |
| `e8-scene2-claude-code.mp4` | 1 min 13 | Claude Code 2.1.351 | 6 appels MCP, tableau des 3 certificats délivrés, deux remarques de l'agent |
| `e8-scene3-vibe.mp4` | 1 min 04 | Mistral Vibe 3.2.4 (GLM 5.3 Flash) | approbation outil par outil, tableau des délivrés, échec des modèles expliqué |
| `e8-scene4-antigravity.mp4` | 2 min 10 | Antigravity CLI 1.5.32 (Gemini 4.1 Nano) | 6 appels, délivrés **avec le modèle**, reconstitution des IDs 1-3, double saut nommé |
| `e8-scene5-claude-credssp.mp4` | 23 s | Claude Code 2.1.352 via :8011 | 12 modèles en tableau, remarque sur « inscription automatique » |
| `e8-scene6-agy-v4.mp4` | 1 min 10 | Antigravity 1.6.0 via :8011 | crée 4 modèles `AiItOps_*` en V4 (ADSI), les publie, vérifie |
| `e8-scene7-vibe-hardening.mp4` | 58 s | Mistral Vibe 3.2.6 via :8011 | dépublie les 11 modèles V1/V2, prouve qu'il reste 5 V4 |

Chaîne vérifiée après tournage (appel MCP direct, hors agent) : la CA ne publie plus que
`AiItOps_WebServer`, `AiItOps_Machine`, `AiItOps_User`, `AiItOps_DomainController` et
`AiItOps_SrvWeb` — les cinq en `msPKI-Template-Schema-Version = 4`.

Les durées sont mesurées à `ffprobe`, pas estimées.

La scène 1 est reconstruite par `production/build_scene1.py` à partir des rushes
1920×1080 de `ai-for-it-ops-docs/production/episode-08/rushes/` : les deux séquences
console (autorité, annuaire) sont accélérées 2×, ce sont des manipulations d'interface.
Les cartons de chapitre portent le même code visuel que les autres scènes.

- `specs/` — une spec par scène (timeline exacte, crop, vitesse, carton)
- `README.md` — cette description
