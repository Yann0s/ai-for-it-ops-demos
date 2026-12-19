Voici une étude structurée en deux parties couvrant le durcissement d'une PKI **Active Directory Certificate Services (AD CS)** (architecture, autorité, modèles et résistance à **ESC1–ESC16**) puis une méthodologie concrète de transition vers la **cryptographie post-quantique (PQC)**.

---

## PARTIE 1 : Best Practices de sécurisation d'une PKI AD CS et résistance aux attaques ESC1 à ESC16

Une infrastructure AD CS intégrée à Active Directory doit être considérée comme un actif **Tier 0** au même titre que les contrôleurs de domaine (DC) : la compromission d'une autorité de certification (CA) ou d'un modèle mal configuré permet généralement une élévation de privilèges immédiate vers *Domain Admin* et une persistance durable (*Golden Certificates*).

### 1.1 Durcissement de l'architecture et de l'Autorité de Certification (CA)

* **Architecture à deux niveaux et Tier 0 strict :**
  * Déployer une **Root CA hors-ligne (Offline Standalone Root CA)**, non jointe au domaine, éteinte hors cérémonies de signature (renouvellement SubCA / publication CRL), et une ou plusieurs **Enterprise Subordinate CAs (Issuing CAs)** dédiées.
  * **Ne jamais installer AD CS sur un contrôleur de domaine** ni colocaliser de rôles tiers sur le serveur CA. Privilégier **Windows Server Core** et administrer la CA uniquement depuis des postes d'administration dédiés (**PAW** – *Privileged Access Workstations*).
* **Protection cryptographique et séparation des rôles (RBAC) :**
  * Protéger les clés privées de la Root CA et des Issuing CAs à l'aide d'un **HSM** (module matériel de sécurité) via un fournisseur **CNG KSP**, en sécurisant strictement les secrets d'authentification au HSM (contre ESC12).
  * Séparer les rôles AD CS (*CA Administrator* vs *Certificate Manager* / Officer) et restreindre les ACL sur les objets AD de la partition `CN=Public Key Services,CN=Configuration` aux seuls administrateurs Tier 0.
* **Durcissement des paramètres de la CA et des interfaces d'enrôlement :**
  * Désactiver le flag global dangereux `EDITF_ATTRIBUTESUBJECTALTNAME2` :
    `certutil -setreg policy\EditFlags -EDITF_ATTRIBUTESUBJECTALTNAME2`
  * Garantir la présence de l'extension de sécurité SID (`szOID_NTDS_CA_SECURITY_EXT`, OID `1.3.6.1.4.1.311.25.2`) en vérifiant qu'elle ne figure pas dans `DisableExtensionList` :
    `certutil -setreg policy\DisableExtensionList -1.3.6.1.4.1.311.25.2`
  * Imposer le chiffrement sur l'interface RPC d'enrôlement (`MS-ICPR`) :
    `certutil -setreg CA\InterfaceFlags +IF_ENFORCEENCRYPTICERTREQUEST`
  * **Interfaces Web (Web Enrollment `/certsrv`, CES/CEP, NDES) :** les désactiver si elles ne sont pas strictement nécessaires. Si requises, les héberger idéalement sur un serveur distinct (ou cloisonné), imposer **HTTPS uniquement**, activer **EPA (*Extended Protection for Authentication*)** dans IIS et désactiver l'authentification NTLM au profit de Kerberos.
* **Mappage fort des certificats (KB5014754) :**
  * Basculer les contrôleurs de domaine en mode **Full Enforcement** :
    `HKLM\SYSTEM\CurrentControlSet\Services\Kdc\StrongCertificateBindingEnforcement = 2`
  * Restreindre côté Schannel (`CertificateMappingMethods`) les méthodes aux mappages forts uniquement (suppression du mappage faible par UPN / sujet / émetteur-sujet).
* **Journalisation et audit continu :**
  * Activer l'audit AD CS et remonter vers le SIEM les événements clés : **4886/4887** (demande reçue / certificat émis — surveiller les SAN inhabituels), **4888** (refusé), **4898/4899** (modification de modèle), ainsi que les modifications LDAP sur `CN=Certificate Templates` et `CN=Enrollment Services`.
  * Auditer régulièrement la configuration avec **Certipy**, **Certify**, **BloodHound** (collecte ADCS) ou **Locksmith**.

### 1.2 Durcissement des modèles de certificats (*Certificate Templates*)

* **Moindre privilège sur l'enrôlement et l'administration :** ne jamais accorder `Enroll` / `Autoenroll` à `Authenticated Users` ou `Domain Users` sur des modèles sensibles ; restreindre `WriteProperty`, `WriteDacl`, `WriteOwner`, `GenericWrite` et `GenericAll` aux seuls comptes Tier 0.
* **Sujet et SAN :** désactiver **« Supply in the request »** (`CT_FLAG_ENROLLEE_SUPPLIES_SUBJECT`) sur tout modèle permettant l'authentification. Utiliser **« Build from this Active Directory information »**. Si un SAN fourni par le demandeur est indispensable (ex. certificats serveurs Web), retirer tout EKU d'authentification client et activer **l'approbation par un gestionnaire de certificats** (`CT_FLAG_PEND_ALL_REQUESTS`).
* **Contrôle des EKU et Issuance Policies :** proscrire les EKU génériques (*Any Purpose* `2.5.29.37.0`, absence d'EKU) et isoler strictement *Certificate Request Agent* (`1.3.6.1.4.1.311.20.2.1`). Auditer les liens `msDS-OIDToGroupLink` reliant une politique d'émission à un groupe AD.
* **Hygiène du catalogue :** dépublier les modèles par défaut inutilisés (notamment *SubCA*, *Administrator*, modèles **Version 1** obsolètes) et ne jamais activer le flag `CT_FLAG_NO_SECURITY_EXTENSION` (`0x80000`).

### 1.3 Cartographie et résistance aux attaques ESC1 à ESC16

| Vecteur | Vulnérabilité / Mécanisme d'attaque | Remédiation principale |
| :--- | :--- | :--- |
| **ESC1** | Modèle avec `CT_FLAG_ENROLLEE_SUPPLIES_SUBJECT`, EKU d'authentification client (PKINIT/Smart Card/Client Auth), enrôlement ouvert et sans approbation manager : usurpation d'un compte privilégié via le SAN. | Désactiver *Supply in the request*, ou retirer les EKU d'authentification client, ou imposer l'approbation manager + restreindre les droits `Enroll`. |
| **ESC2** | Modèle avec EKU *Any Purpose* (`2.5.29.37.0`) ou sans aucun EKU (type *SubCA*), utilisable à toute fin (y compris agent d'enrôlement ou authentification). | Supprimer l'EKU *Any Purpose*, définir des EKU explicites minimaux et dépublier les modèles inutilisés. |
| **ESC3** | Abus de l'EKU *Certificate Request Agent* (`1.3.6.1.4.1.311.20.2.1`) permettant d'enrôler un certificat **au nom d'un autre utilisateur** (*Enrollment Agent*) sur un second modèle d'authentification. | Restreindre l'enrôlement du modèle *Enrollment Agent* à des comptes dédiés/Tier 0, imposer des *Application Policy restrictions* et l'approbation manager. |
| **ESC4** | ACL permissives sur l'objet **Certificate Template** dans AD (`WriteProperty`, `WriteDacl`, `WriteOwner`, `GenericAll`) permettant de le modifier pour le rendre vulnérable (ex. en ESC1). | Durcir les ACL de tous les modèles dans `CN=Certificate Templates` (écriture réservée au Tier 0). |
| **ESC5** | ACL permissives sur l'infrastructure PKI dans AD (objet ordinateur de la CA, `pKIEnrollmentService`, `NTAuthCertificates`, conteneur `Public Key Services`). | Auditer et verrouiller les ACL de toute la branche `CN=Public Key Services` et du compte ordinateur/OS de la CA en Tier 0. |
| **ESC6** | Flag global `EDITF_ATTRIBUTESUBJECTALTNAME2` activé sur la CA, autorisant l'injection d'un SAN sur **n'importe quel** modèle (exploitable notamment sans Strong Mapping). | Désactiver le flag via `certutil -setreg policy\EditFlags -EDITF_ATTRIBUTESUBJECTALTNAME2`, redémarrer `certsvc` et appliquer KB5014754. |
| **ESC7** | Droits excessifs sur la CA : `ManageCA` (CA Admin) permettant d'activer des flags/modèles vulnérables, ou `ManageCertificates` (Officer) permettant d'approuver des demandes malveillantes. | Auditer la sécurité de la CA et retirer tout principal non-Tier 0 de `ManageCA` et `ManageCertificates`. |
| **ESC8** | Relais NTLM (ex. après coercition *PetitPotam* / *DFSCoerce*) vers les interfaces HTTP AD CS (`/certsrv`, CES, NDES) pour obtenir un certificat au nom d'un DC ou serveur cible. | Désactiver Web Enrollment si inutile ; sinon imposer **HTTPS**, activer **EPA** sur IIS, désactiver NTLM et bloquer la coercition réseau. |
| **ESC9** | Flag `CT_FLAG_NO_SECURITY_EXTENSION` (`0x80000`) présent sur un modèle (`msPKI-Enrollment-Flag`), omettant l'extension SID (`1.3.6.1.4.1.311.25.2`). Combiné à un contrôle sur un compte (modification UPN), permet l'usurpation. | Retirer `CT_FLAG_NO_SECURITY_EXTENSION` des modèles et forcer `StrongCertificateBindingEnforcement = 2` (KB5014754). |
| **ESC10** | Mappage faible au niveau registre sur les DC : `StrongCertificateBindingEnforcement = 0` (KDC) ou `CertificateMappingMethods` autorisant le mappage par UPN (`0x4`) côté Schannel. | Passer `StrongCertificateBindingEnforcement` à `2` (Full Enforcement) et retirer les bits faibles de `CertificateMappingMethods` sur tous les DC. |
| **ESC11** | Relais NTLM vers l'interface RPC d'enrôlement AD CS (`ICertPassage` / MS-ICPR) lorsque le chiffrement RPC n'est pas forcé sur la CA. | Activer `IF_ENFORCEENCRYPTICERTREQUEST` (`certutil -setreg CA\InterfaceFlags +IF_ENFORCEENCRYPTICERTREQUEST`) et redémarrer la CA. |
| **ESC12** | Accès système/shell sur une CA utilisant un HSM (ex. YubiHSM2) dont les identifiants/clés d'accès sont exposés, permettant de forger des *Golden Certificates* via la clé privée CA. | Isoler le serveur CA en Tier 0, durcir l'accès au HSM (authentification forte, secrets protégés, séparation des opérateurs) et surveiller toute exécution sur la CA. |
| **ESC13** | Modèle doté d'une **Issuance Policy** dont l'OID est lié à un groupe AD privilégié via l'attribut `msDS-OIDToGroupLink` (*Authentication Mechanism Assurance* / AMA), conférant les droits du groupe lors de l'authentification. | Auditer tous les objets `msPKI-Enterprise-Oid` portant `msDS-OIDToGroupLink` ; ne jamais lier un groupe privilégié à un modèle enrôlable par des utilisateurs standards. |
| **ESC14** | Mappage explicite faible dans l'attribut `altSecurityIdentities` (`X509RFC822`, `X509IssuerSubject`, etc.) ou droits d'écriture sur cet attribut, permettant de lier un certificat contrôlé à un compte cible. | Remplacer les mappages faibles par des mappages forts (`X509IssuerSerialNumber`, `X509SKI`, `X509SHA1PublicKey`), verrouiller les droits d'écriture sur `altSecurityIdentities` et appliquer KB5014754. |
| **ESC15** | Vulnérabilité **« EKUwu » (CVE-2024-49019)** affectant les modèles **Version 1** : un demandeur peut injecter des *Application Policies* arbitraires (ex. Client Auth) prenant le pas sur les EKU du modèle. | Appliquer le correctif Microsoft de novembre 2024 (**CVE-2024-49019**), supprimer/remplacer les modèles v1 par des modèles v2+ et restreindre `Supply in the request`. |
| **ESC16** | Désactivation globale de l'extension de sécurité SID (`1.3.6.1.4.1.311.25.2`) au niveau du registre de la CA (`DisableExtensionList`), supprimant le SID de **tous** les certificats émis (effet global d'ESC9). | Retirer `1.3.6.1.4.1.311.25.2` de `policy\DisableExtensionList`, redémarrer la CA et maintenir `StrongCertificateBindingEnforcement = 2`. |

### 1.4 Sources (Partie 1)

* **SpecterOps** – Will Schroeder & Lee Christensen, *Certified Pre-Owned: Abusing Active Directory Certificate Services* (ESC1–ESC8) et travaux ultérieurs sur ESC13, ESC14 et ESC16 (`specterops.io`).
* **Microsoft Learn / Support** – *Securing Public Key Infrastructure (PKI)*, *Enterprise Access Model*, et **KB5014754** (*Certificate-based authentication changes on Windows domain controllers* – CVE-2022-26923 / 26931 / 34691) (`learn.microsoft.com`, `support.microsoft.com`).
* **ANSSI** – *Recommandations de sécurité relatives à Active Directory* (cloisonnement Tier 0, isolation de la PKI, PAW, HSM) (`cyber.gouv.fr`).
* **Certipy (Oliver Lyak)** – Documentation et matrice de détection ESC1–ESC16 (`github.com/ly4k/Certipy`).
* **TrustedSec** – Recherche *EKUwu* / **ESC15 (CVE-2024-49019)** sur l'injection d'Application Policies dans les modèles v1.
* **The Hacker Recipes** – Référentiel technique AD CS ESC1 à ESC16 (`thehacker.recipes`).

---

## PARTIE 2 : Méthode d'évolution de la PKI AD CS face aux risques post-quantiques (PQC)

### 2.1 Menace quantique, standards NIST et échéances

L'algorithme de Shor menace à terme la totalité de la cryptographie asymétrique déployée dans AD CS (**RSA**, **ECDSA**, **ECDH**). Deux risques dictent la priorité d'action :
1. **Confidentialité immédiate (*Harvest Now, Decrypt Later* – HNDL) :** des flux chiffrés aujourd'hui (TLS, VPN, LDAPS) peuvent être capturés et déchiffrés ultérieurement par un ordinateur quantique.
2. **Intégrité et confiance long terme :** les autorités racines (durée de vie 15–20 ans), signatures de code et archives signées doivent anticiper la transition bien avant la maturité quantique.

Pour y répondre, le **NIST** a publié en août 2024 les standards finaux **FIPS 203 (ML-KEM)** et **FIPS 204 (ML-DSA)** (ainsi que **FIPS 205 / SLH-DSA** pour les signatures sans état basées sur le hachage), accompagnés de la feuille de route **NIST IR 8547** (dépréciation de RSA/ECC après **2030**, interdiction après **2035**). En France, l'**ANSSI** fixe des jalons de qualification dès **2027–2028**, considère déraisonnable l'achat de produits non prêts PQC après **2030**, et **recommande impérativement l'hybridation** durant la phase de transition.

### 2.2 Rôles distincts de ML-KEM et ML-DSA dans l'écosystème Windows / AD CS

Il est essentiel de distinguer les deux familles d'algorithmes, qui n'interviennent pas au même niveau de l'infrastructure :

* **ML-KEM (FIPS 203, ex-CRYSTALS-Kyber) – Échange de clés / Confidentialité :**
  * Utilisé pour établir des clés de session résistantes au quantique (remplacement de ECDHE/DH), notamment dans **TLS 1.3 via Schannel** (groupes hybrides `X25519_MLKEM768`, `secp256r1_mlkem768`, `secp384r1_mlkem1024`).
  * **Ne sert pas à signer des certificats X.509** ; sa mise en œuvre dans Windows dépend de **SymCrypt** et de la pile TLS 1.3 (Schannel / IIS / HTTP.sys).
* **ML-DSA (FIPS 204, ex-CRYSTALS-Dilithium) – Signatures numériques / PKI :**
  * Remplace RSA/ECDSA pour signer les certificats, les CRL, les réponses OCSP et le code (Authenticode).
  * Supporté nativement dans **AD CS sur Windows Server 2025** depuis la mise à jour de mai 2026 (**KB5087539**), uniquement via des **CNG Key Storage Providers (KSP)** (les anciens CSP sont exclus), sous trois jeux de paramètres :
    * `ML-DSA-44` (niveau NIST 2 – taille de clé `10496` bits) ;
    * `ML-DSA-65` (niveau NIST 3 – taille de clé `15616` bits) ;
    * `ML-DSA-87` (niveau NIST 5 – taille de clé `20736` bits).
  * **Point critique :** ML-DSA est un algorithme de **signature uniquement** (il ne supporte pas le chiffrement de clé / Key Encipherment) et intègre son propre hachage (paramètre `NoHash` dans AD CS).

### 2.3 Stratégie de migration hybride (Double couche et certificats composites)

Conformément aux doctrines de l'**ANSSI**, du **NIST** et aux travaux de l'**IETF LAMPS**, une bascule « Big Bang » en PQC pur est risquée (risque de rupture applicative et risque d'une faille cryptanalytique encore inconnue sur les réseaux euclidiens). La stratégie repose sur deux niveaux d'hybridation complémentaires :

1. **Hybridation immédiate au niveau du transport (TLS 1.3 + ML-KEM) :**
   * Combiner un échange de clés hybride **`X25519_MLKEM768`** (sécurité en « ET » logique : il faut casser X25519 *et* ML-KEM-768) tout en conservant les certificats d'authentification RSA/ECDSA existants. Cela neutralise immédiatement la menace *Harvest Now, Decrypt Later* sans casser les clients legacy.
2. **Coexistence PKI en parallèle (*Dual-Stack*) puis évolution vers les certificats composites :**
   * Microsoft **ne supporte pas la migration *in-place*** d'une CA classique (RSA/ECDSA) vers ML-DSA. Il faut bâtir une **nouvelle hiérarchie AD CS parallèle** (Root CA + SubCA ML-DSA) coexistant avec la PKI historique.
   * Durant la transition, les services critiques peuvent opérer en double pile (certificat classique pour les clients anciens, certificat PQC pour les clients modernes), avant de converger vers les **certificats composites IETF LAMPS** (combinant dans un même certificat X.509 une signature classique ECDSA/RSA et une signature ML-DSA, ex. spécifications *Composite Signatures* / *Composite KEM* de l'IETF LAMPS) à mesure de leur intégration dans Windows CNG, les HSM et les middlewares clients.

### 2.4 Étapes concrètes d'évolution sur une autorité Windows Server

#### Phase 0 – Préparation, inventaire et crypto-agilité (prérequis)
1. **Cartographier l'existant (CBOM – *Cryptographic Bill of Materials*) :** inventorier tous les certificats, modèles, durées de validité, protocoles consommateurs (LDAPS, Kerberos PKINIT, IIS, VPN, 802.1X, signature de code, NDES/SCEP) et la compatibilité PQC des HSM et équipements réseau.
2. **Éliminer les CSP hérités :** migrer dès maintenant les modèles et clés existants des anciens CSP vers **CNG KSP**, prérequis indispensable pour toute opération PQC sous Windows.
3. **Mettre à niveau le socle OS :** planifier le déploiement de **Windows Server 2025** (avec **KB5087539** / mises à jour cumulatives mi-2026+ ; pas de rétroportage AD CS ML-DSA vers Server 2019/2022) et de **Windows 11 24H2+** pour les postes pilotes.
4. **Appliquer le durcissement anti-ESC (Partie 1)** avant de bâtir toute nouvelle hiérarchie afin de ne pas répliquer de dettes de sécurité.

#### Phase 1 – Activer ML-KEM hybride sur TLS 1.3 (protection HNDL immédiate)
Sur les serveurs Windows Server 2025 à jour (serveurs Web/IIS, portails d'enrôlement, services Schannel) :
1. Vérifier que **TLS 1.3** est actif (ML-KEM ne fonctionne pas en TLS 1.2).
2. Activer et prioriser le groupe hybride `X25519_MLKEM768` (ou `secp384r1_mlkem1024` pour des exigences type CNSA 2.0) en PowerShell :
   ```powershell
   Enable-TlsEccCurve -Name "X25519_MLKEM768" -Position 0
   Get-TlsEccCurve
   Restart-Service W3SVC
   ```
3. **Industrialisation par GPO :** configurer `Computer Configuration > Administrative Templates > Network > SSL Configuration Settings > ECC Curve Order` en plaçant `X25519_MLKEM768` en première position, suivi des courbes classiques de repli (`X25519`, `NistP256`, `NistP384`).
4. **Tests réseau :** valider la traversée des pare-feu, proxies TLS et répartiteurs de charge (l'échange ML-KEM augmente sensiblement la taille du `ClientHello` TLS, ce qui peut provoquer une fragmentation sur certains équipements anciens).

#### Phase 2 – Déployer une hiérarchie AD CS parallèle en ML-DSA (Windows Server 2025)
1. **Préparer le fichier `C:\Windows\CAPolicy.inf`** sur la future **Offline Standalone Root CA** avant l'installation du rôle :
   ```ini
   [Version]
   Signature="$Windows NT$"

   [Certsrv_Server]
   RenewalKeyLength=20736
   RenewalHashAlgorithm=NoHash
   AlternateSignatureAlgorithm=1

   [BasicConstraintsExtension]
   Critical=True
   ```
2. **Installer la Standalone Offline Root CA** en `ML-DSA-87` (recommandé pour une racine long terme ; utiliser un HSM compatible CNG ML-DSA en production à la place du *Software KSP*) :
   ```powershell
   Install-AdcsCertificationAuthority `
       -CAType StandaloneRootCA `
       -CACommonName "Corp-PQC-Root-CA" `
       -KeyLength 20736 `
       -HashAlgorithm NoHash `
       -CryptoProviderName "ML-DSA:87#Microsoft Software Key Storage Provider" `
       -Force
   ```
3. **Installer l'Enterprise Subordinate CA (Issuing CA)** sur un serveur Windows Server 2025 dédié (Tier 0, Server Core), en `ML-DSA-65` (`15616`) ou `ML-DSA-87` (`20736`) :
   ```powershell
   Install-AdcsCertificationAuthority `
       -CAType EnterpriseSubordinateCA `
       -CACommonName "Corp-PQC-Issuing-CA-01" `
       -KeyLength 20736 `
       -HashAlgorithm NoHash `
       -CryptoProviderName "ML-DSA:87#Microsoft Software Key Storage Provider" `
       -Force
   ```
4. **Signer la requête SubCA** sur la Root CA hors-ligne, installer le certificat signé sur l'Issuing CA, configurer les points de distribution **CDP/AIA** (HTTPS) et déployer un **Online Responder (OCSP)** Windows Server 2025 configuré pour signer les réponses en ML-DSA.

#### Phase 3 – Diffuser la confiance et lancer les modèles pilotes
1. **Distribuer la nouvelle Root CA PQC en avance :** publier le certificat racine dans Active Directory (`certutil -dspublish -f Corp-PQC-Root-CA.crt RootCA`) et le pousser par GPO/MDM afin que tous les postes et serveurs compatibles établissent la chaîne de confiance bien avant la bascule de production.
2. **Créer des modèles de certificats CNG ML-DSA ciblés :**
   * Configurer l'onglet *Cryptography* sur le fournisseur CNG KSP en choisissant **ML-DSA** (ex. `ML-DSA-65`), algorithme de hachage **NoHash**, et usage strictement en **Signature** (*Request Handling > Purpose = Signature*).
   * Démarrer par les cas d'usage pilotes matures : **signature de code / scripts PowerShell** (`Set-AuthenticodeSignature`), **signature OCSP**, puis services internes TLS contrôlés.
   * Vérifier dès la création l'absence de toute dérive ESC (pas de SAN libre, ACL Tier 0, extension SID active).

#### Phase 4 – Gestion des impacts opérationnels et bascule progressive (2027–2035)
* **Anticiper les impacts de taille et performance :** les clés publiques et signatures ML-DSA sont nettement plus volumineuses que ECDSA/RSA (plusieurs kilooctets par certificat/signature). Surveiller la taille des chaînes TLS, des CRL, des réponses OCSP, des tickets/échanges Kerberos (PKINIT), la réplication AD (partition Configuration) et les performances des HSM.
* **Étendre progressivement aux rôles périphériques et au composite :** intégrer le support PQC sur **CEP/CES/NDES**, les équipements réseau/MDM et les certificats **composites IETF LAMPS** dès leur disponibilité générale sur les clients et serveurs du SI.
* **Planifier le retrait de la PKI classique :** réduire progressivement les durées de validité de la hiérarchie RSA/ECDSA, basculer l'auto-enrôlement par vagues (postes → serveurs → authentification AD/PKINIT) et planifier le décommissionnement complet de la PKI classique avant les échéances **2030–2035**.

### 2.5 Sources (Partie 2)

* **NIST** – **FIPS 203** (*Module-Lattice-Based Key-Encapsulation Mechanism Standard* – ML-KEM), **FIPS 204** (*Module-Lattice-Based Digital Signature Standard* – ML-DSA), **FIPS 205** (SLH-DSA) et **NIST IR 8547** (*Transition to Post-Quantum Cryptography Standards*) (`csrc.nist.gov`).
* **Microsoft** – Documentation *Post-Quantum Cryptography in Windows* (SymCrypt, CNG KSP, Schannel TLS 1.3 `X25519_MLKEM768` et support natif **ML-DSA dans AD CS** sur Windows Server 2025 à partir de **KB5087539**) (`learn.microsoft.com`, Microsoft Tech Community).
* **ANSSI** – Avis et guides de transition vers la cryptographie post-quantique (jalons 2027–2030 et recommandation d'hybridation) (`cyber.gouv.fr`).
* **IETF LAMPS Working Group** – Spécifications des certificats composites (*Composite ML-DSA Signatures* et *Composite ML-KEM* pour X.509/PKIX) (`datatracker.ietf.org`, `rfc-editor.org`).
* **PKI Solutions / Sysadmins.lv / Richard Hicks** – Retours techniques de déploiement ML-DSA sur AD CS Windows Server 2025 (`pkisolutions.com`, `sysadmins.lv`, `richardhicks.com`).
