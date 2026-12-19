vibe.exe : Reading API keys from the system keyring (set them as environment variables to skip this)
Au caract�re C:\Lab\run-vibe-preco.ps1:9 : 1
+ & $vibe -p $prompt 2>&1 | Out-File -FilePath C:\Lab\preco-vibe-out.tx ...
+ ~~~~~~~~~~~~~~~~~~~~~~~
    + CategoryInfo          : NotSpecified: (Reading API key...s to skip this):String) [], RemoteException
    + FullyQualifiedErrorId : NativeCommandError
 
Recherche terminée (outils MCP du lab non utilisés, uniquement la recherche web). Voici les deux parties structurées.

# PARTIE 1 — Best practices PKI AD CS : durcissement et résistance aux attaques ESC

## 1.1 Durcissement de l'autorité de certification

Les recommandations convergentes de Microsoft, NIST et des éditeurs de sécurité :

- **Hiérarchie à deux niveaux** : une **root CA hors ligne** (déconnectée de tout réseau) et une ou plusieurs **subordinate/issuing CAs**. La root ne signe que les certificats des issuing CAs.
- **Tier 0** : traiter les serveurs CA comme les contrôleurs de domaine (séparation administrative, comptes dédiés, supervision).
- **Pas de co-location** d'autres services sur les issuing CAs.
- **Comptes d'administration dédiés**, RBAC strict pour la gestion des certificats ; permissions `Enroll`/`Autoenroll` jamais accordées à `Authenticated Users`/`Domain Users` sur les modèles sensibles.
- **AIA et CDP configurés** avant toute émission ; **renouvellement du certificat de CA à 50 % de sa durée de validité** ; patching et **journalisation d'audit granulaire** des émissions.

Sources : [Microsoft TechCommunity – Secure Configuration and Hardening of AD CS](https://techcommunity.microsoft.com/blog/coreinfrastructureandsecurityblog/secure-configuration-and-hardening-of-active-directory-certificate-services/4463240), [Microsoft Learn – PKI design considerations](https://learn.microsoft.com/en-us/windows-server/identity/ad-cs/pki-design-considerations), [SecureW2 – AD CS hardening](https://securew2.com/blog/active-directory-certificate-services-ad-cs-explained).

## 1.2 Durcissement des modèles de certificats

- EKU **spécifiques uniquement** ; supprimer l'OID `anyExtendedKeyUsage` (2.5.29.37.0) et les EKU sans usage.
- Activer **Manager Approval** et **Authorized Signature** sur les modèles à risque (WebServer, CodeSigning, SmartCardLogon, EnrollmentAgent).
- Maintenir à jour la **liste des extensions désactivées** côté CA (anti SAN arbitraires).
- Auditer et nettoyer régulièrement les templates (source fréquente d'ESC1/ESC15).

Sources : [Microsoft TechCommunity – Securing Your Certification Authorities](https://techcommunity.microsoft.com/blog/coreinfrastructureandsecurityblog/securing-your-certification-authorities-practical-pki-part-4/4549029), [SecureW2 – Template best practices](https://securew2.com/blog/ad-cs-certificate-templates-security-best-practices).

## 1.3 Résistance aux attaques ESC1–ESC16

Origine : recherche SpecterOps « Certified Pre-Owned » (Will Schroeder, Lee Christensen, 2021) pour ESC1–ESC8 ; catalogue complété par la communauté (ESC9–ESC16).

| Attaque | Cause racine | Mitigation |
|---|---|---|
| ESC1 | Template permettant au demandeur de fournir le SAN + EKU Client Auth | Désactiver « CT_FLAG_ENROLLEE_SUPPLIES_SUBJECT » / manager approval |
| ESC2 | EKU « Any Purpose » ou absent | EKU spécifiques uniquement |
| ESC3 | EKU Certificate Request Agent abusé | Restreindre le modèle Enrollment Agent |
| ESC4 | ACL faibles sur le template (WriteDacl/WriteProperty) | Durcir les ACL des objets PKI |
| ESC5 | ACL Excessives sur les objets PKI (CA, conteneurs) | Séparation des droits |
| ESC6 | `EDITF_ATTRIBUTESUBJECTALTNAME2` actif | Désactiver la clé registre |
| ESC7 | Droits « Manage CA » excessifs | RBAC strict |
| ESC8 | Relay NTLM vers Web Enrollment (certsrv) | Désactiver/limiter l enrollment web,對 NTML : activer la protection étendue |
| ESC9 | `CT_FLAG_NO_SECURITY_EXTENSION` | Activer l'extension de sécurité (strong mapping) |
| ESC10 | Mappage de certificat faible (registry CertificateMappingMethods) | **Strong certificate mapping** (KB5014754) |
| ESC11 | Relay NTLM vers ICPR (RPC non protégé) | Activer `IF_ENFORCEENCRYPTICERTREQUEST` |
| ESC12 | Clés CA sur YubiHSM mal protégé | HSM correctement configuré |
| ESC13 | Issuance Policy lié à un groupe privilégié | Revoir les policies d'émission |
| ESC14 | Mappage explicite faible / altSecurityIdentities | Strong mapping + nettoyage |
| ESC15 | EKU arbitraire via msPKI-Certificate-Application-Policy (CVE-2024-49019) | Patch + restriction des extensions |
| ESC16 | Security extension désactivée côté CA | Activer l'extension de sécurité |

Sources : [SpecterOps – Certified Pre-Owned](https://specterops.io/blog/2021/06/17/certified-pre-owned/), [The Hacker Recipes – AD CS](https://www.thehacker.recipes/ad/movement/adcs/), [SwissKyro Internal All The Things – ESC](https://swisskyrepo.github.io/InternalAllTheThings/active-directory/ad-adcs-esc/), [Metasploit – Attacking AD CS ESC](https://docs.metasploit.com/docs/pentesting/active-directory/ad-certificates/attacking-ad-cs-esc-vulnerabilities.html), [Encryption Consulting – ESC1–ESC16 playbook](https://www.encryptionconsulting.com/ad-cs-template-hardening/).

# PARTIE 2 — Évolution vers la PKI post-quantique (ML-KEM / ML-DSA)

## 2.1 Cadre normalisé

- **FIPS 203 (août 2024)** : ML-KEM (based on CRYSTALS-Kyber) — encapsulation de clés, résistant au quantique.
- **FIPS 204 (août 2024)** : ML-DSA (based on CRYSTALS-Dilithium) — signatures numériques.
- Les deux reposent sur des problèmes de treillis (MLWE), jugés résistants aux attaques quantiques. Sources : [NIST – First 3 Finalized PQC Standards](https://www.nist.gov/news-events/news/2024/08/nist-releases-first-3-finalized-post-quantum-encryption-standards), [CSRC PQC](https://csrc.nist.gov/projects/post-quantum-cryptography).

## 2.2 État du support Windows Server / AD CS (à vérifier sur Microsoft Learn)

D'après [Microsoft Learn – Post-Quantum Cryptography in AD CS](https://learn.microsoft.com/en-us/windows-server/identity/ad-cs/post-quantum-cryptography-overview) et les sources secondaires :

- **ML-DSA** : émettable par AD CS sur **Windows Server 2025** (templates CodeSigning, WebServer, User, Computer, signature de réponses OCSP, CA root et subordonnées). **Pas de migration in-place** : il faut installer une **nouvelle hiérarchie ML-DSA en parallèle**.
- **ML-KEM** : disponible pour l'**échange de clés hybride TLS 1.3** (ex. `X25519MLKEM768`) sur Windows 11 / Server 2025, mais **pas encore pour l'émission de certificats** AD CS (prévu dans des mises à jour futures).
- **Signatures composites** (ML-DSA + RSA/ECDSA) supportées via les API CNG — permettent une coexistence classique/quantique pendant la transition.
- Toutes les algorithms PQC nécessitent le stockage de clés **CNG** (plus les anciens CSP).

Sources : [Microsoft Learn PQC overview](https://learn.microsoft.com/en-us/windows-server/identity/ad-cs/post-quantum-cryptography-overview), [Microsoft TechCommunity – New Windows Features for a Post-Quantum World](https://techcommunity.microsoft.com/blog/microsoft-security-blog/new-windows-features-to-secure-today%E2%80%99s-data-in-a-post-quantum-world/4523370), [Windows Experience Blog](https://blogs.windows.com/windowsexperience/2026/12/18/moving-to-post-quantum-cryptography-with-windows/).

## 2.3 Méthode d'évolution en étapes concrètes (sur une autorité Windows Server)

1. **État des lieux** : inventaire des certificats, algorithmes, stockages de clés (CSP vs CNG), niveau de Windows Server ; identifier les charges « harvest now, decrypt later ».
2. **Durcissement préalable** : appliquer les mesures de la PARTIE 1 ( templates, ESC, strong mapping) — la PKI quantique héritera des faiblesses classiques sinon.
3. **Activer le TLS 1.3 hybride ML-KEM** (`X25519MLKEM768`) sur les serveurs pour protéger les sessions dès maintenant.
4. **Installer une hiérarchie ML-DSA parallèle** : nouvelle root offline + issuing CA ML-DSA sur Windows Server 2025 (pas de conversion in-place).
5. **Basculer les templates un par un** en CNG/ML-DSA, en commençant par CodeSigning et OCSP, puis User/Computer, puis TLS serveur ; tester l'interopérabilité.
6. **Utiliser des certificats composites** (ML-DSA + classique) pendant la transition pour garantir la confiance des deux côtés.
7. **Décommissionner progressivement** la chaîne classique (rotation, retrait des templates legacy) une fois la migration validée.
8. **Préparer ML-KEM pour l'émission de certificats** dès que Microsoft le rend disponible (mises à jour futures), en gardant l'approche hybride.

**Réserve** : la matrice exacte de support (versions de correctifs nécessaires, algorithmes composite acceptés) doit être confirmée sur Microsoft Learn au moment du déploiement — les sources secondary divergent sur certains détails. Je n'ai pas utilisé les outils MCP du lab, conformement à votre consigne.
