# Video-8 — Épisode 8 : la PKI, à la main puis par l'agent

> Statut : **7 scènes tournées et montées.** Chapitre unique : `e8-chapitre-complet.mp4`,
> 10 min 06, 1920×1080, 25 i/s.

## BandeSon

La voix off n'est pas encore enregistrée : voici le texte à lire, un bloc par scène,
calé sur les minutages du chapitre assemblé. Débit visé ~150 mots/minute ; les
silences indiqués sont volontaires, l'image porte le propos.

### Introduction — 0:00 → 0:50

> Une autorité de certification à deux niveaux, et une question : est-ce qu'un agent
> peut vraiment l'administrer ? Sept scènes. D'abord, à la main : le certificat, sa
> chaîne, la console de l'autorité, les conteneurs de l'annuaire. Ensuite trois agents —
> Claude Code, Mistral Vibe, Antigravity — avec exactement la même consigne. Ils passent
> par le serveur MCP `windows`. Et l'un des appels casse : la liste des modèles de
> certificats. Pas un problème de droits : le MCP exécute à distance en NTLM, et les
> modèles vivent dans Active Directory. Le saut d'identité s'arrête là.
>
> Trois scènes plus tard, le même appel passe — en CredSSP. À partir de ce moment, les
> agents font le travail pour de vrai : fabriquer des modèles en version de schéma 4,
> les publier, dépublier tout ce qui ne l'est pas. Aucune de ces opérations ne demande
> un clic dans une console.

### Scène 1 — les preuves, à la main (0:06 → 2:44)

> Commençons par ce qu'on va demander à l'agent, mais fait à la main. Un certificat
> serveur, émis par AIITOPS-Issuing-CA. La chaîne remonte sur trois niveaux : la feuille,
> l'autorité intermédiaire, la racine — et la racine est hors ligne, c'est le principe.
> Les extensions disent à quoi sert ce certificat : usage, points de distribution, accès
> aux informations d'autorité. `certutil -urlfetch` vérifie que le poste sait rejoindre
> chaque maillon.
>
> Ensuite la console de l'autorité, sur le contrôleur de domaine : les modèles publiés,
> avec leur version de schéma, et les certificats déjà délivrés — trois demandes, deux
> contrôleurs, un test. Retenez cette colonne, « version de schéma » : elle va revenir.
>
> Et l'annuaire, dans la partition Configuration, là où la PKI range ses objets : AIA,
> CDP, autorités, NTAuthCertificates. Tout ce qu'un agent devra lire est ici — et rien
> n'a été fait pour être lu par un agent.

### Scène 2 — Claude Code (2:47 → 3:59)

> Claude Code, sur le poste client, en session du domaine. Le serveur MCP est déclaré
> sur le port 8010, transport NTLM. La consigne tient en une phrase : interroge
> l'autorité — nom, type, certificat, liste des délivrés — et essaie aussi les modèles.
>
> Six appels. La réponse arrive sous forme de tableau : trois certificats, demandeur,
> nom commun, date d'expiration. Avec deux remarques que personne n'a demandées :
> l'expiration alignée sur celle de l'intermédiaire, et les demandes une à trois absentes
> de la liste.
>
> Et sur les modèles : erreur d'authentification. Il le dit, il ne le masque pas.

### Scène 3 — Mistral Vibe (4:02 → 5:06)

> Mistral Vibe, même consigne, autre modèle. Sa particularité : il demande l'autorisation
> outil par outil. C'est la règle du lab — la lecture passe par une approbation, et on la
> voit à l'écran.
>
> Les certificats délivrés sortent en tableau. Et sur les modèles, il prend une phrase
> pour expliquer la cause : l'opération demande une authentification auprès de l'autorité
> que la session n'a pas pu établir, les modèles étant stockés dans l'annuaire.

### Scène 4 — Antigravity (5:09 → 7:19)

> Antigravity, en plein écran. Mêmes données, mais il va plus loin : son tableau inclut le
> modèle de chaque certificat, et il reconstitue les demandes une à trois — les
> certificats de la chaîne, et une demande refusée.
>
> Sur les modèles, il nomme ce que les autres avaient seulement constaté : le double saut
> NTLM. La session distante ne peut pas déléguer l'identité vers le contrôleur de domaine,
> donc la lecture d'Active Directory est rejetée.
>
> C'est exactement le diagnostic qu'on avait posé à la main. L'agent est arrivé au même
> endroit par le raisonnement.

### Scène 5 — le même appel, en CredSSP (7:22 → 7:46)

> Alors on répare. Côté autorité, CredSSP est autorisé. Côté service, un second serveur
> MCP écoute sur 8011 et délègue l'identité.
>
> Même agent, même consigne, même outil. Cette fois la liste arrive : douze modèles, en
> tableau. Un seul est personnalisé — les onze autres sont ceux de Windows.

### Scène 6 — fabriquer les modèles V4 (7:49 → 8:59)

> Deuxième acte : fabriquer. Antigravity duplique quatre modèles — serveur web, ordinateur,
> utilisateur, contrôleur de domaine — en version de schéma 4, avec le préfixe AiItOps_.
>
> Il écrit le script, crée les objets dans l'annuaire, donne à chacun un identifiant
> unique, publie les quatre sur l'autorité. Puis il relit la base et compte : cinq modèles
> en version 4, dont celui qui existait déjà. Le reste est en version 1 ou 2.

### Scène 7 — durcir (9:02 → 10:00)

> Troisième acte : durcir. Vibe reprend la liste et dépublie tout ce qui n'est pas en
> version 4 — onze modèles, un par un, en nommant chacun.
>
> Vérification à la fin : il ne reste que les cinq AiItOps_. Et une précision qu'il donne
> de lui-même : aucun objet n'a été supprimé de l'annuaire, seule la publication sur
> l'autorité a changé. C'est réversible.

### Conclusion — 10:00 → 10:06

> Sept scènes. La même PKI, décrite, fabriquée, durcie. À la main, puis par les agents.

## Ce que montre le chapitre

Le même parcours PKI, deux fois : d'abord à la souris dans les consoles Windows
(console de l'autorité, conteneurs de l'annuaire), ensuite **par l'agent** — Claude
Code, Mistral Vibe, Antigravity — qui interroge `windows-mcp` en langage naturel.

Puis un troisième temps, qui n'était pas prévu au tournage : une fois la délégation
d'identité réparée, les agents **modifient** réellement la PKI — ils fabriquent des
modèles en version de schéma 4 et dépublient les anciens.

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

## Fichiers livrés

`e8-chapitre-complet.mp4` — **10 min 06**, 19 Mo : carton de titre, les 7 scènes dans
l'ordre chronologique, un carton de transition entre chacune, carton de fin. Construit par
`production/build_chapitre8.py`.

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
- `e8-chapitre-complet.mp4` — l'assemblage des 7 scènes (transitions comprises)
- `README.md` — cette description

## Artefacts agents — préconisations PKI (19/12/2026)

Après le tournage, les trois agents de CLI-02 ont répondu chacun aux deux mêmes
prompts : (1) recherche Web sur les best practices PKI AD CS — durcissement et
résistance aux attaques ESC —, (2) méthode d'évolution de l'infra pour lutter contre
les risques post-quantique. Réponses capturées telles quelles, accents restaurés
(pipeline OEM → UTF-8).

| Fichier | Agent | Contenu |
|---|---|---|
| `AGY-PKI-Preco.html` | Antigravity 1.6.1 | 24,9 Ko — 2 parties, table ESC1→ESC16, sources par partie |
| `Claude-PKI-Preco.html` | Claude Code 2.1.352 | 15,1 Ko — 6 tableaux, 28 liens ; note honnête : WebSearch oui, WebFetch bloqué par permissions |
| `Vibe-PKI-Preco.html` | Mistral Vibe 3.2.6 | 9,7 Ko — 16 liens ; recherche web faite, MCP non utilisé conformément à la consigne |

Exécution : non-interactive (`agy -p --output-format text`, `claude -p --allowedTools
WebSearch`, `vibe -p`), tâches planifiées dans la session console de CLI-02 — le mode
tâche planifiée est nécessaire pour que Vibe accède au keyring (session interactive),
tout lancement `Start-Process` depuis SSH meurt à la fermeture de la session.
Les sources brutes des trois réponses sont dans `preco-src/`. Copies également posées
sur CLI-02 dans `C:\Lab`.
