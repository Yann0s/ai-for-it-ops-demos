# AD CS — Installation, préconisations, durcissement

**Artefact d'analyse — chapitre E3 « AI for IT & OPS »**
Statut : **à valider avant implémentation**. Rien ici n'est encore appliqué au lab.
Date : 09/12/2026 · Auteur : Hermes Agent · Révision 1

---

## 0. Objet et périmètre

Le chapitre E3 doit montrer une PKI interne pilotée par un agent MCP
(`win_adcs_ca_info`, `win_install_adcs_ca`, `win_get_ca_certificate`,
`win_list_ca_templates`, `win_sign_csr`). Or AD CS est, avec les contrôleurs
de domaine, l'actif le plus dangereux d'un SI Windows : un modèle de certificat
mal configuré suffit à donner les droits Domain Admin sans exploiter la moindre
vulnérabilité logicielle. Une démo « ça marche » qui laisse une PKI par défaut
derrière elle serait un très mauvais signal pour la chaîne.

Ce document sert donc à trancher **avant** de filmer :

1. ce qu'on installe réellement dans le lab (et ce qu'on simule),
2. les réglages appliqués au moment de l'installation (pas après),
3. les contrôles qu'on peut montrer à l'écran comme preuve de durcissement,
4. l'écart assumé entre le lab (forêt jetable, un seul hôte) et une PKI de production.

Sources principales : Microsoft DART (blog Core Infrastructure & Security),
CISA/NSA AA23-278A, le blog PKI d'Uwe Gradenegger, l'article AD CS d'Ayi Nedjimi.
Compléments : Microsoft Learn (PKI design considerations, KB5014754, KB5005413),
SpecterOps « Certified Pre-Owned », et la littérature ESC9→ESC17 (2023-2026).

---

## 1. Décisions d'architecture à trancher

| # | Décision | Recommandation | Conséquence lab |
|---|---|---|---|
| D1 | Hiérarchie | **Deux niveaux** : root *standalone* hors ligne + CA d'émission *enterprise* | Faisable : 2 VM, root arrêtée après signature |
| D2 | Root hors ligne | **Oui**, jamais jointe au domaine, carte réseau retirée après installation | VM `srv-ca-root`, réseau coupé après le `.cer` signé |
| D3 | HSM | Recommandé en prod, **non** en lab (coût) ; documenter l'écart | Clé sur disque, VM root éteinte et snapshot protégé |
| D4 | Algorithme | Root RSA 4096 / SHA-256 ; émission RSA 2048 (ou ECDSA P-256 si tout le parc suit) | RSA 2048 partout, le plus compatible avec les clients de démo |
| D5 | Nommage CA | `AIITOPS-Root-CA` / `AIITOPS-Issuing-CA` — **jamais** un FQDN, jamais le nom de la machine | Le nom reste dans tous les certificats émis : irréversible |
| D6 | Durées | Root 15-20 ans, émission 10 ans, certificats 1-2 ans ; renouvellement à mi-vie | Root 15 ans / émission 10 ans |
| D7 | CDP / AIA | HTTP + LDAP, **configurés avant la première émission** | Serveur web sur la CA d'émission (`http://pki.aiitops.local/crl`) |
| D8 | OCSP | Optionnel ; à trancher plus tard (complexité++) | **Non** en E3, CRL seulement |
| D9 | Templates | Aucun template par défaut publié : `LoadDefaultTemplates=0` dans `CAPolicy.inf` | Indispensable, c'est le cœur de la démo de durcissement |
| D10 | Séparation des rôles | `RoleSeparationEnabled=1` + groupes dédiés | Faisable avec 3 comptes de service |
| D11 | Web Enrollment | **Désactivé** | C'est aussi ce qui ferme ESC8 : à montrer |
| D12 | Tiering | CA = **Tier 0**, dans une OU dédiée, hors du chemin des admins quotidiens | Lab : OU `Tier0`, compte `ItOpsAdm` non utilisé pour la CA |

**Point de désaccord entre sources, à trancher consciemment :** DART recommande de
laisser l'ACE `Authenticated Users : Read` sur **tous** les templates (nécessaire
pour que les clients voient le template), alors que Gradenegger documente
l'intérêt de restreindre la *lecture de la configuration de la CA* aux
non-privilégiés (fuite d'information via RPC/certutil pour un attaquant en
reconnaissance). Les deux ne portent pas sur le même objet : on garde
`Authenticated Users: Read` sur les templates, et on restreint la **configuration
de la CA** (`Manage CA`, RPC) aux groupes dédiés.

---

## 2. Installation — séquence

### 2.1 Root CA (standalone, hors ligne)

```
1. Windows Server 2022/2025, groupe de travail, jamais joint au domaine.
2. C:\Windows\CAPolicy.inf avant l'installation du rôle :
```

```ini
[Version]
Signature="$Windows NT$"
MajorVersion=1
MinorVersion=0

[PolicyStatementExtension]
Policies=InternalPolicy

[InternalPolicy]
OID=1.3.6.1.4.1.99999.1.1
Notice="Legal Policy Statement"
URL=http://pki.aiitops.local/cps.txt

[Certsrv_Server]
RenewalKeyLength=4096
RenewalValidityPeriod=Years
RenewalValidityPeriodUnits=15
CRLPeriod=Months
CRLPeriodUnits=6
CRLDeltaPeriod=Days
CRLDeltaPeriodUnits=0
LoadDefaultTemplates=0
AlternateSignatureAlgorithm=0
```

```
3. Rôle AD CS → « Standalone Root CA », clé RSA 4096, SHA-256.
4. Publier le certificat racine (certutil -ca.cert root.cer) et le CRL.
5. Copier root.cer + root.crl + backup de la clé (certutil -backup) sur USB.
6. Éteindre la VM, retirer la carte réseau, coffrer le média.
```

DART est catégorique : une root connectée au réseau est considérée compromise et
doit être reconstruite. Une root hors ligne **n'a pas besoin d'être patchée ni
surveillée** — c'est le seul serveur du SI dans ce cas. La seule opération
régulière est la signature du CRL racine (durée 6-18 mois, ce qui force à
rouvrir physiquement la machine et donc à documenter la procédure).

### 2.2 CA d'émission (enterprise, jointe au domaine)

```
1. Windows Server 2022/2025 joint au domaine, OU Tier0 dédiée.
2. CAPolicy.inf spécifique (pas de LoadDefaultTemplates ici, mais pas de
   publication automatique des templates par défaut pour autant).
3. Rôle AD CS → « Enterprise Subordinate CA » → génère un .req
4. .req → USB → root CA → délivre le certificat subordonné → retour USB
5. Installer le certificat subordonné, redémarrer le service.
6. Configurer CDP/AIA AVANT toute émission (l'extension est figée dans
   chaque certificat émis : la modifier après coup ne corrige pas l'existant).
7. Publier le certificat racine dans NTAuthCertificates et dans
   « Trusted Root Certification Authorities » via GPO.
8. certutil -setreg ca\AuditFilter 127  puis redémarrer CertSvc.
9. certutil -setreg ca\RoleSeparationEnabled 1
10. Installer le module TameMyCerts si l'on veut une politique d'émission
    réellement contrôlée (voir §5).
```

**Pourquoi deux niveaux plutôt qu'une root enterprise :** avec une root
enterprise unique, la clé racine vit sur un serveur joint au domaine et
administrable par les Domain Admins. La compromission d'un admin devient la
compromission de toute la PKI — et donc de tout ce qui fait confiance aux
certificats émis.

---

## 3. Préconisations — templates et permissions

### 3.1 Règles de conception

| Règle | Pourquoi |
|---|---|
| **Ne jamais publier ni utiliser un template par défaut** (schéma v1) | Contrôles manquants + ESC15 (injection d'EKU) |
| Dupliquer un template v2+ et le nommer selon l'usage | Traçabilité, audit |
| Un template = **un** EKU explicite | ESC2 (Any Purpose) |
| `ENROLLEE_SUPPLIES_SUBJECT` **interdit**, sauf avec approbation obligatoire | ESC1, ESC17 |
| Approbation par un administrateur sur tout template à sujet fourni | Filet de sécurité humain |
| Pas d'autoenrollment hors 802.1X / cas machine à mapping 1:1 | Sinon inflation de certificats et surface d'attaque |
| Jamais d'EKU EFS sans agent de récupération | Perte de données irréversible |
| Le template « Domain Controller » par défaut **non publié** | Sinon les DC s'enrôlent seuls avec un template non maîtrisé |

### 3.2 ACL — modèle cible

| Objet | ACE par défaut | Cible |
|---|---|---|
| Template (tous) | `Authenticated Users: Read` | **Conserver** (nécessaire au fonctionnement) |
| Template | `Domain Admins`, `Enterprise Admins` : Full | **Retirer** → remplacer par `SG-CA-TemplateManagers` |
| Template | ACE du créateur (utilisateur) | **Retirer** (identité via groupe uniquement) |
| Objet CA dans AD (`CN=Public Key Services`) | Domain/Enterprise Admins | **Retirer** → `SG-CA-Admins` |
| CA — *Manage CA* | Domain Admins | `SG-CA-Admins` uniquement |
| CA — *Issue and Manage Certificates* | Administrators | `SG-CA-Officers` (validation des demandes) |
| CA — *Request Certificates* | Authenticated Users | **Conserver** |

DART insiste : si `Domain Admins` ou `Enterprise Admins` sont compromis, la PKI
**doit être considérée compromise**, même si l'attaquant n'y a pas été vu. C'est
la raison du retrait de ces groupes des ACL de templates.

### 3.3 Comptes

- Trois identités distinctes : `ca-admin` (Manage CA), `ca-officer` (émission),
  `ca-template` (gestion des modèles). Aucune ne fait de la bureautique.
- `RoleSeparationEnabled=1` interdit qu'un même compte cumule deux rôles — y
  compris un Domain Admin. **Effet de bord à connaître** : mal configuré, plus
  personne ne peut administrer la CA (rattrapable par un admin local du serveur).
- LAPS sur la CA et sur la root (root : mot de passe local en coffre physique).

---

## 4. Durcissement — configuration de la CA

| Contrôle | Commande / réglage | Risque couvert |
|---|---|---|
| Audit complet | `certutil -setreg ca\AuditFilter 127` | Détection (tous les ESC) |
| Séparation des rôles | `certutil -setreg ca\RoleSeparationEnabled 1` | ESC7 |
| `EDITF_ATTRIBUTESUBJECTALTNAME2` **désactivé** | `certutil -getreg policy\EditFlags` → le bit `0x40000` doit être absent | ESC6 |
| Liste d'extensions désactivées vide | `certutil -getreg CA\DisableExtensionList` → l'OID `1.3.6.1.4.1.311.25.2` (SID) ne doit **pas** y être | ESC16 |
| Web Enrollment **désinstallé** | `Uninstall-AdcsWebEnrollment` | ESC8 |
| Si Web Enrollment nécessaire : EPA « Required » + Require SSL | KB5021989 | ESC8 |
| NTLM restreint sur la CA | `Restrict NTLM: Incoming NTLM traffic` = Deny All | ESC8, relay |
| SMB signing obligatoire | GPO | Relay/PTT |
| LLMNR / NBT-NS désactivés | GPO | Poisoning → relay |
| Accès RPC à la CA restreint | pare-feu local sur les named pipes RPC | Reconnaissance / ESC7 |
| Rôle ADCS « Web Enrollment » et « NDES » non installés | — | ESC8, NDES abuse |

### 4.1 Côté contrôleurs de domaine

| Contrôle | Réglage |
|---|---|
| Strong certificate binding | `HKLM\SYSTEM\CurrentControlSet\Services\Kdc\StrongCertificateBindingEnforcement = 2` (Full) |
| KB5014754 appliqué | patch mensuel ≥ mai 2022, enforcement par défaut depuis 2025 |
| NTAuthCertificates | contient **uniquement** les CA internes légitimes (`certutil -viewstore -enterprise NTAuth`) |
| Surveillance des écritures | alerte sur `GenericWrite`/`WriteDacl` vers des comptes privilégiés (ESC9/ESC10/ESC14) |

`StrongCertificateBindingEnforcement=2` est le seul réglage qui ferme
simultanément ESC9, ESC10, ESC14 et les variantes de mappage faible. En mode
0/1, le KDC accepte un certificat dont le SAN pointe vers un autre compte.

### 4.2 Surveillance

- Auditer **tous** les filtres ADCS (valeur 127), puis surveiller en priorité
  les événements de demande / émission / refus (source `CertificationAuthority`,
  journal Application : 4886, 4887, 4888).
- Alimenter un SIEM (Sentinel, Wazuh, ELK) : une émission de certificat hors
  horaires ou pour un compte de service inconnu est le signal le plus net.
- Brancher Microsoft Defender for Identity (agent AD CS) si disponible : il
  détecte les abus de templates et les demandes suspectes.
- Surveiller la santé PKI : expiration CRL, expiration CA, taille de la base
  (`certutil -databaselocations`).

---

## 5. Cartographie ESC1 → ESC17

Vue consolidée des chemins d'escalade documentés, avec le contrôle de
vérification et la contre-mesure. Les commandes de contrôle supposent un accès
en lecture à la CA (auditeur) — les tests offensifs se font avec `certipy find`,
jamais en production sans mandat.

| ID | Condition d'exploitation | Contrôle | Contre-mesure |
|---|---|---|---|
| **ESC1** | Template : `ENROLLEE_SUPPLIES_SUBJECT` + EKU client auth + enrollment bas privilège | `certutil -template` / `certipy find -vulnerable` | Retirer le flag ; approbation obligatoire |
| **ESC2** | EKU *Any Purpose* ou SubCA | Inspection des EKU | EKU explicites uniquement |
| **ESC3** | Template *Certificate Request Agent* accessible | Droits d'enrollment | Restreindre, approbation, scope |
| **ESC4** | ACL d'écriture sur un template (`WriteDacl`, `WriteProperty`) | ACL des objets `pKICertificateTemplate` | `SG-CA-TemplateManagers` seul en écriture |
| **ESC5** | ACL faibles sur l'objet CA dans AD | ACL `CN=Public Key Services` | PKI Tier 0, ACL dédiées |
| **ESC6** | `EDITF_ATTRIBUTESUBJECTALTNAME2` actif | `certutil -getreg policy\EditFlags` | Désactiver le flag |
| **ESC7** | *Manage CA* / *Manage Certificates* trop larges | `certsrv.msc` → Security | Groupes dédiés + `RoleSeparationEnabled` |
| **ESC8** | Relay NTLM vers Web Enrollment / NDES / ICPR | Services installés, EPA, SSL | Désinstaller, EPA Required, NTLM bloqué, signing |
| **ESC9** | `CT_FLAG_NO_SECURITY_EXTENSION` + `GenericWrite` sur un compte | Flags du template + ACL | Retirer le flag, binding = 2 |
| **ESC10** | `StrongCertificateBindingEnforcement` = 0 ou 1 | Registre KDC | = 2 |
| **ESC11** | Relay RPC vers l'interface de demande (ICPR) sans signature | Interface exposée | Désactiver ICPR ou exiger la signature RPC |
| **ESC12** | Clé CA sur YubiHSM avec `AuthKeysetPassword` stocké sur disque | Fournisseur de clé de la CA | Coffre du secret HSM, ou HSM correctement déployé |
| **ESC13** | Issuance Policy OID liée à un groupe AD privilégié | `certutil -getreg policy` + OID | Supprimer les liens OID→groupe |
| **ESC14** | Mappage explicite faible (`altSecurityIdentities` non strict) | Attributs des comptes | Binding = 2, X509IssuerSerialNumber strict |
| **ESC15** | Template de schéma **v1** (injection d'EKU via la demande) | `msPKI-Template-Schema-Version` | Schéma v2+, patch nov. 2024 (CVE-2024-49019) |
| **ESC16** | OID SID dans `CA\DisableExtensionList` | `certutil -getreg CA\DisableExtensionList` | Retirer l'OID, redémarrer CertSvc |
| **ESC17** | Template *Server Authentication* + SAN fourni → clients WSUS en HTTPS | Templates serveur + SAN | Pas de SAN libre, approbation, WSUS en HTTP interne ou PKI maîtrisée |

Deux enseignements de cette cartographie :

1. **Douze des dix-sept se règlent sur les templates et les ACL**, pas sur le
   réseau. C'est un problème de configuration, pas de périmètre.
2. Les plus récentes (ESC13 à ESC17, 2024-2026) ne exploitent pas un bug mais des
   **fonctionnalités légitimes mal comprises** (issuance policies, mappage,
   schéma v1, SAN). D'où l'intérêt d'une politique d'émission externe
   (TameMyCerts) plutôt que de la seule discipline humaine.

---

## 6. Application au lab — ce qu'on peut réellement montrer

### 6.1 Faisable et fidèle

| Élément | Mise en œuvre |
|---|---|
| Root standalone hors ligne | VM `srv-ca-root`, réseau retiré après signature du subordonné |
| CA d'émission enterprise | VM `srv-ca01` jointe à `aiitops.local`, OU `Tier0` |
| `LoadDefaultTemplates=0` | Dans `CAPolicy.inf` — vérifiable à l'écran (`certsrv` vide) |
| Aucun template par défaut publié | Preuve visuelle forte pour la vidéo |
| Audit 127 + séparation des rôles | Deux `certutil -setreg` + preuve dans `certsrv.msc` |
| Web Enrollment non installé | Choix à l'installation |
| Strong binding = 2 | Registre KDC, vérifiable sur SRV-DC |
| `certipy find` en lecture seule | Montre l'état « avant/après » — **excellent plan de vidéo** |
| Export PEM + signature de CSR par l'agent | `win_get_ca_certificate`, `win_sign_csr` |

### 6.2 Ce qu'on simule ou qu'on assume

| Écart | Raison | Comment le dire à l'écran |
|---|---|---|
| Pas de HSM | Coût, pas d'utilité pédagogique | Carton « hors périmètre lab » |
| Root éteinte mais sur le même hôte | Un seul serveur physique | Mention explicite |
| Pas d'OCSP | Complexité | CRL uniquement, assumé |
| Un seul site, pas de réseau segmenté | Lab | Mention |
| Forêt de démo jetable | `aiitops-demo.local` | Déjà le cas en E2 |

### 6.3 Ce qu'il ne faut **pas** faire dans le lab

- Publier `DomainController` par défaut pour « aller plus vite ».
- Activer `EDITF_ATTRIBUTESUBJECTALTNAME2` pour faire marcher un test.
- Laisser le Web Enrollment installé « au cas où ».
- Utiliser `ItOpsAdm` (Domain Admin) pour administrer la CA : ce serait
  exactement l'anti-pattern que l'épisode prétend dénoncer.

---

## 7. Checklist de validation (à l'écran, dans l'ordre)

```powershell
# 1. Hiérarchie (la CA d'émission est bien émise par la root hors ligne)
Get-ChildItem Cert:\LocalMachine\CA | Select-Object Subject, Issuer
# 2. Templates publiés
certutil -CATemplates                            # aucun template par défaut
# 3. Audit
certutil -getreg CA\AuditFilter                  # 7f (127)
# 4. Séparation des rôles
certutil -getreg CA\RoleSeparationEnabled        # 1
# 5. ESC6
certutil -getreg policy\EditFlags                # bit 0x40000 absent
# 6. ESC16
certutil -getreg CA\DisableExtensionList         # OID SID absent
# 7. Services installés
Get-WindowsFeature Adcs-*                        # Web-Enrollment : Not installed
# 8. Binding fort (sur le DC)
Get-ItemProperty HKLM:\SYSTEM\CurrentControlSet\Services\Kdc -Name StrongCertificateBindingEnforcement
# 9. NTAuth
certutil -viewstore -enterprise NTAuth
# 10. Vue attaquant (lecture seule)
certipy find -u audit@aiitops.local -p *** -dc-ip 192.168.10.241 -stdout
```

Les points 3 à 6 sont les quatre commandes qui font la démonstration : elles
tiennent en un écran et prouvent que la PKI n'est pas « par défaut ».

---

## 8. Coût et ordre de grandeur

| Poste | Lab (Dockur) | Production type |
|---|---|---|
| VMs | 2 (root 2 vCPU/4 Go, CA 4 vCPU/8 Go) | idem + HSM |
| Disque | 60 Go root, 100 Go CA | 100-200 Go selon volume |
| HSM | — | 8-25 k€ selon modèle et licences |
| Effort installation | 2-3 h | 2-5 j (dont procédures de cérémonie de clé) |
| Effort durcissement | 1-2 h | 1-2 j (ACL, GPO, SIEM, tests) |
| Run récurrent | CRL root 2×/an | CRL, revues d'ACL trimestrielles, audit annuel |

---

## 9. Points à trancher avant d'implémenter

1. **Root hors ligne réelle ou simulée ?** Recommandation : réelle (réseau coupé),
   c'est le geste le plus démonstratif et il ne coûte qu'une VM.
2. **TameMyCerts dès E3 ou en E4 ?** Recommandation : le mentionner en E3,
   l'implémenter en E4 — c'est un sujet à part entière (politique d'émission).
3. **`certipy` à l'écran ?** Recommandation : oui, en lecture seule, sur la forêt
   de démo. C'est ce qui transforme « on a durci » en « on a vérifié ».
4. **OCSP ?** Recommandation : non en E3.
5. **Nom de la CA** : `AIITOPS-Root-CA` / `AIITOPS-Issuing-CA` — à figer
   maintenant, le nom reste dans tous les certificats.
6. **Le lab garde-t-il `aiitops-demo.local` (forêt jetable) ou bascule-t-il sur
   `aiitops.local` ?** Recommandation : rester sur la forêt de démo jetable.

---

## 10. Sources

| Source | Apport principal |
|---|---|
| **Microsoft DART — « Secure Configuration and Hardening of AD CS »** (techcommunity, R. Arestia) | Root hors ligne non négociable ; audit 127 ; séparation des rôles (`RoleSeparationEnabled`) ; refonte des ACL de templates ; ne pas utiliser les templates par défaut ni l'autoenrollment ; approbation sur sujet fourni |
| **CISA/NSA AA23-278A** | AD CS comme misconfiguration n°1 (web enrollment, SAN fourni par l'utilisateur) ; désactiver web enrollment ou EPA+SSL ; bloquer NTLM ; SMB signing ; LLMNR/NBT-NS ; séparation des privilèges ; hygiène des identifiants |
| **Uwe Gradenegger — blog PKI** | Détails Windows : `EDITF_ATTRIBUTESUBJECTALTNAME2`, extension SID, TameMyCerts, attestation YubiKey PIV, ML-DSA/NDES, publication de CRL, restriction RPC de la config CA, `CRYPT_E_REVOCATION_OFFLINE` |
| **Ayi Nedjimi — « AD CS Exploitation : ESC1 à ESC16 »** | Cartographie offensive ESC1-ESC13, PKINIT, Certipy/Certify, CA = actif Tier 0, strong binding, surveillance continue |
| Microsoft Learn — PKI design considerations | CDP/AIA configurés avant émission ; nommage CA ; durée et renouvellement à mi-vie |
| Microsoft KB5014754 / KB5005413 | Mappage fort obligatoire (2025) ; mitigation du relay NTLM vers AD CS |
| SpecterOps « Certified Pre-Owned » (2021) | Origine des ESC1-ESC8 ; >90 % des AD on-prem avaient au moins une faiblesse AD CS |
| Littérature ESC14-ESC17 (2024-2026) | Mappage faible, schéma v1/EKUwu (CVE-2024-49019), `DisableExtensionList`, WSUS HTTPS |
