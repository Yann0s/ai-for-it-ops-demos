# PKI AD CS : durcissement et évolution post-quantique

**Fiabilité des sources.** J'ai lu directement les pages Microsoft Learn sur ML-DSA. Pour le reste, je n'ai vu que des résumés de recherche, car l'ouverture des pages a été refusée par les permissions. Les points marqués † viennent de mes connaissances, sans source vérifiée ici. Aucune commande n'a été exécutée.

---

## PARTIE 1 : Bonnes pratiques AD CS et résistance aux ESC

### 1.1 Durcissement de l'autorité

| Domaine | Recommandation |
|---|---|
| **Hiérarchie** | Racine autonome hors domaine et hors ligne, avec une ou plusieurs sous-autorités d'entreprise émettrices ([Microsoft, conception PKI](https://learn.microsoft.com/windows-server/identity/ad-cs/pki-design-considerations)) |
| **Clés** | HSM, en priorité pour la racine ([Securing PKI, annexe F](https://technet.microsoft.com/en-us/library/dn786440.aspx)) |
| **Administration** | Traiter la CA en Tier 0, comme un DC, et l'administrer depuis des postes dédiés ([Securing PKI, contrôles techniques](https://technet.microsoft.com/en-us/library/dn786426.aspx)) |
| **Rôles** | Les attribuer à des groupes. Les administrateurs de CA et gestionnaires de certificats ne doivent pas être administrateurs locaux ([AD CS Security Guidance](https://learn.microsoft.com/en-us/archive/technet-wiki/10942.ad-cs-security-guidance)) |
| **Surface** | Supprimer l'enrôlement Web et CES s'ils sont inutiles. Sinon, HTTPS et EPA obligatoires, NTLM désactivé ([Defender for Identity](https://learn.microsoft.com/en-us/defender-for-identity/security-posture-assessments/certificates)) |
| **Continuité** † | Sauvegarder base, clé et registre, surveiller l'expiration des CRL et tester la restauration |

### 1.2 Durcissement des modèles

1. **Dépublier les modèles inutilisés** : c'est la mesure la moins coûteuse ([NHIMG](https://nhimg.org/adcs-esc-attack-catalogue-guide)).
2. **Construire le sujet depuis AD.** Si « Fourni dans la demande » est indispensable, exiger l'approbation d'un gestionnaire et un groupe d'enrôlement restreint.
3. **Limiter les EKU** : pas de « Any Purpose » ni d'EKU vide. †
4. **Restreindre les ACL** : pas d'Enroll pour *Domain Users* ou *Authenticated Users* sur un modèle sensible, et aucun droit d'écriture hors Tier 0. †
5. **Remplacer les modèles de schéma V1** par des copies V2 ou plus. †
6. **Réduire la durée de vie** et rendre les clés non exportables. †

### 1.3 Matrice ESC1 à ESC16

Définitions et parades sont recoupées avec [SpecterOps](https://docs.specterops.io/ghostpack-docs/Certify.wik-mdx/4-escalation-techniques), [Encryption Consulting](https://encryptionconsulting.com/ad-cs-template-hardening) et [NHIMG](https://nhimg.org/adcs-esc-attack-catalogue-guide), puis complétées par mes connaissances †.

| ESC | Faiblesse | Parade principale |
|---|---|---|
| **1** | Sujet fourni par le demandeur + EKU d'authentification | Sujet issu d'AD, approbation, droits restreints |
| **2** | EKU « Any Purpose » ou absent | EKU explicites et minimaux |
| **3** | Abus d'agent d'enrôlement | Restreindre les agents sur la CA et les droits sur le modèle |
| **4** | ACL du modèle modifiables | Retirer WriteDACL, WriteOwner et GenericAll |
| **5** | ACL faibles sur les objets PKI (conteneurs AD, compte de la CA) | Audit des ACL, Tier 0 |
| **6** | `EDITF_ATTRIBUTESUBJECTALTNAME2` actif sur la CA | Retirer le drapeau |
| **7** | Droits ManageCA ou ManageCertificates excessifs | Séparation des rôles, revue des ACL de la CA |
| **8** | Relais NTLM vers l'enrôlement HTTP | Supprimer le rôle, ou HTTPS + EPA sans NTLM |
| **9** | Modèle sans extension SID (`NO_SECURITY_EXTENSION`) | Retirer le drapeau, mappage fort |
| **10** | Mappage faible côté DC (Kerberos ou Schannel) | Mappage fort, retrait du mappage UPN Schannel |
| **11** | Relais NTLM vers l'interface RPC | `IF_ENFORCEENCRYPTICERTREQUEST` |
| **12** | Accès à la CA exposant la clé d'un YubiHSM | Corriger le HSM, interdire l'accès shell à la CA |
| **13** | Politique d'émission liée à un groupe AD | Inventorier les liens OID-groupe, restreindre l'enrôlement |
| **14** | `altSecurityIdentities` faible ou modifiable | Mappages forts, protection en écriture de l'attribut |
| **15** | Injection d'Application Policies, modèles V1 (CVE-2024-49019) | Correctif, retrait des V1, droits restreints |
| **16** | Extension SID désactivée pour toute la CA | Nettoyer `DisableExtensionList` |

- **ESC16 échappe à un audit des modèles** : le réglage se trouve dans le registre de la CA ([Netwrix](https://netwrix.com/en/resources/blog/esc9-esc16-same-flaw-different/)).
- **Le catalogue évolue** : le [wiki Certipy](https://github.com/ly4k/Certipy/wiki) va désormais jusqu'à ESC17.

### 1.4 Contrôles sur la CA †

```powershell
# Lecture
certutil -getreg policy\EditFlags              # ESC6
certutil -getreg CA\InterfaceFlags             # ESC11
certutil -getreg policy\DisableExtensionList   # ESC16 : 1.3.6.1.4.1.311.25.2 doit être absent

# Correction, après test d'impact
certutil -setreg policy\EditFlags -EDITF_ATTRIBUTESUBJECTALTNAME2
certutil -setreg CA\InterfaceFlags +IF_ENFORCEENCRYPTICERTREQUEST
certutil -setreg CA\AuditFilter 127
Restart-Service certsvc
```

### 1.5 Mappage fort et détection

- **KB5014754** : le mode compatibilité a pris fin avec les mises à jour de septembre 2025 ([Microsoft](https://support.microsoft.com/help/5014754)). La clé `StrongCertificateBindingEnforcement` n'est ensuite plus prise en compte ([AskDS](https://techcommunity.microsoft.com/blog/askds/-/4451386)). Vérifiez que **tous** les DC sont à jour.
- **Limite** : le mappage fort freine surtout ESC6, 9, 10, 14 et 16. Il ne corrige pas à lui seul ESC1, car un attaquant peut aussi fournir le SID. †
- **Journaux** † : événements 4886 et 4887 (demande, émission), 4899 et 4900 (modèle modifié) sur la CA ; 39 et 41 (mappage faible) sur les DC.
- **Outils** : capteur Defender for Identity sur la CA. Certipy, Certify ou BloodHound pour un audit autorisé et récurrent.

**Ordre de traitement conseillé :** ESC1, 6, 8, 11, 15 et 16, puis les ACL (4, 5, 7), puis 2, 3, 9, 10, 13 et 14. ESC12 ne compte qu'avec un YubiHSM.

---

## PARTIE 2 : Évolution post-quantique

### 2.1 Deux risques, deux algorithmes

| Algorithme | Rôle | Risque traité | Place dans la PKI |
|---|---|---|---|
| **ML-KEM** (FIPS 203) | Établissement de clé | « Capturer maintenant, déchiffrer plus tard » : **déjà actuel** | Surtout TLS, VPN et S/MIME, pas la signature de la CA |
| **ML-DSA** (FIPS 204) | Signature | Falsification de certificats, **future** | CA, certificats, CRL, OCSP |

**Conséquence :** traiter d'abord l'échange de clés TLS, qui ne demande pas de changer les certificats. La migration de la CA se prépare en parallèle, car elle est plus longue.

### 2.2 Calendrier de référence

- **NIST** : RSA et ECDSA dépréciés après 2030 et interdits dans ses standards après 2035, avec des échéances plus courtes pour certains systèmes fédéraux ([NIST IR 8547](https://nvlpubs.nist.gov/nistpubs/ir/2026/NIST.IR.8547.pdf)).
- **ANSSI** : migration des systèmes sensibles visée d'ici fin 2030, et exigences de qualification dès 2027 pour les produits les plus critiques ([Le Monde Informatique](https://www.lemondeinformatique.fr/cybersecurite-conformite/ia-et-cryptographie-l-anssi-maintient-le-cap-sur-2030)). L'agence encourage l'**hybridation** ([ANSSI](https://cyber.gouv.fr/enjeux-technologiques/cryptographie-post-quantique/)).

### 2.3 Ce qu'AD CS permet aujourd'hui

| Capacité | État |
|---|---|
| CA racine ou secondaire ML-DSA-44/65/87 | **Oui**, Windows Server 2025 + KB5087539 ([Microsoft](https://learn.microsoft.com/en-us/windows-server/identity/ad-cs/ml-dsa-overview)) |
| Clients | Windows 11 26H2, ou 24H2/25H2 avec KB5067036 (même source) |
| Conversion d'une CA existante | **Non**, nouvelle installation obligatoire (même source) |
| NDES | **Non** pour ML-DSA (même source) |
| Carte à puce, PKINIT | Non pris en charge, rester en RSA ([Encryption Consulting](https://www.encryptionconsulting.com/ml-dsa-support-for-your-microsoft-pki/)) |
| Certificats ML-KEM et composites | Prévus, sans date ([i3solutions](https://i3solutions.com/answers/post-quantum-readiness-microsoft-ad-cs/), [Encryption Consulting](https://www.encryptionconsulting.com/ml-dsa-support-for-your-microsoft-pki/)) |
| Authentification TLS par certificat ML-DSA | **Sources contradictoires**, à tester |
| HSM | Dépend du fournisseur ; exemple publié par [Kryptus](https://kryptus.com/wp-content/uploads/2026/06/appnote-adcs-ml-dsa-knet-en.pdf) |

Côté normes X.509, ML-DSA est couvert par la RFC 9881, ML-KEM par la [RFC 9935](https://mailarchive.ietf.org/arch/msg/ietf-announce/Au2XEeP8P_VnIftlPRG2ZLBaaBA/) et les signatures composites par la [RFC 10073](https://www.rfc-editor.org/rfc/rfc10073.html) (novembre 2026).

### 2.4 Stratégie recommandée : deux hiérarchies parallèles

```
Hiérarchie A (existante)          Hiérarchie B (nouvelle)
Racine RSA/ECC hors ligne         Racine ML-DSA-87 autonome, hors ligne
      │                                 │
CA émettrice RSA                  CA émettrice ML-DSA-65 ou 87
      │                                 │
Carte à puce, NDES, VPN,          Signature de code interne, OCSP,
équipements, applis anciennes     puis TLS et postes compatibles
```

« Hybride » recouvre trois choses distinctes :
1. **Échange de clés hybride** (X25519MLKEM768) : disponible, à déployer en premier.
2. **Coexistence de deux PKI** : le seul modèle réaliste avec AD CS aujourd'hui.
3. **Certificats composites** : normalisés, mais pas encore dans AD CS.

La hiérarchie B émet du ML-DSA **pur**. Elle ne répond donc pas, seule, à une exigence de signature hybride.

### 2.5 Étapes concrètes

**Phase 0 : assainir.** Corriger d'abord les ESC. Une PKI post-quantique avec un modèle ESC1 reste compromise par une simple demande de certificat.

**Phase 1 : inventorier**
- Recenser modèles, certificats, algorithmes, durées de vie, HSM, équipements et applications.
- Classer par durée de confidentialité requise et par difficulté de remplacement.
- Ajouter une clause PQC aux achats.

**Phase 2 : protéger les flux TLS**
- Passer en TLS 1.3 et activer X25519MLKEM768. Il est pris en charge par Schannel, mais **désactivé par défaut** ([Microsoft Learn](https://learn.microsoft.com/en-us/windows/win32/secauthn/tls-supported-groups-in-windows-11-24h2-and-later)).
- Sur Windows Server 2025, la FAQ Microsoft cite KB5099536 ([Microsoft](https://techcommunity.microsoft.com/blog/post-quantum-crypto-tech-blog/windows-tls-1-3-and-post-quantum-crypto-faq/4556389)).
- Vérifier le groupe négocié : sans prise en charge des deux côtés, la connexion retombe en classique sans erreur.

**Phase 3 : piloter la hiérarchie B**

Racine autonome, d'après le [guide Microsoft](https://learn.microsoft.com/en-us/windows-server/identity/ad-cs/configure-ml-dsa-certification-authority) :

```powershell
Install-AdcsCertificationAuthority `
  -CAType StandaloneRootCA `
  -CACommonName "Contoso PQC Root CA" `
  -KeyLength 20736 `
  -HashAlgorithm NoHash `
  -CryptoProviderName "ML-DSA:87#Microsoft Software Key Storage Provider"
```

1. En production, remplacer le fournisseur logiciel par le KSP de votre HSM, si sa prise en charge de ML-DSA est confirmée.
2. Configurer CDP et AIA **avant** d'émettre, puis publier racine et CRL. †
3. Installer la CA émettrice d'entreprise, faire signer sa demande par la racine, puis remettre celle-ci hors ligne.
4. Contrôler le magasin **NTAuth** : une CA d'entreprise y est publiée automatiquement. La retirer si elle ne sert pas à l'authentification. †
5. Dupliquer les modèles : Key Storage Provider, compatibilité Windows Server 2008 ou plus, usage **Signature** seul ([Microsoft](https://learn.microsoft.com/en-us/windows-server/identity/ad-cs/configure-ml-dsa-certificate-templates)).
6. Déployer l'OCSP ML-DSA et valider avec `certutil -verify -urlfetch` ([Microsoft](https://learn.microsoft.com/en-us/windows-server/identity/ad-cs/configure-ml-dsa-online-responder)).

**Phase 4 : tester les effets de taille**

| | Clé publique | Signature † |
|---|---|---|
| RSA-2048 † | 256 o | 256 o |
| ML-DSA-44 | 1 312 o | 2 420 o |
| ML-DSA-65 | 1 952 o | 3 309 o |
| ML-DSA-87 | 2 592 o | 4 627 o |

À vérifier en priorité : fragmentation EAP-TLS/RADIUS, pare-feu et inspection TLS, équilibreurs de charge, cartes à puce et taille de la base de la CA.

**Phase 5 : migrer par vagues**
1. Signature de code interne et OCSP.
2. TLS interne entre systèmes compatibles.
3. Certificats de postes et d'utilisateurs, hors ouverture de session.
4. Carte à puce, NDES et VPN, quand Microsoft et les éditeurs le permettront.

Pour chaque vague : pilote, critères de succès, et retour possible au modèle RSA.

**Phase 6 : retirer la confiance classique.** Tant que la CA RSA reste dans NTAuth et les racines de confiance, un attaquant quantique pourrait forger des certificats acceptés. La protection n'est donc effective qu'une fois cette confiance **retirée**, pas au moment où la CA ML-DSA est ajoutée.

### 2.6 Calendrier proposé

| Période | Objectif |
|---|---|
| **2027, 1er semestre** | ESC corrigés, inventaire fait, TLS hybride en pilote |
| **2027, 2e semestre** | Hiérarchie B en préproduction, HSM choisi |
| **2028-2029** | Migration par vagues, réévaluation des composites et de PKINIT |
| **Fin 2030** | Systèmes sensibles migrés |
| **Avant 2035** | Retrait complet de la hiérarchie RSA/ECC |

### À retenir

1. Corrigez les ESC maintenant : c'est le risque immédiat.
2. Activez l'échange de clés hybride en TLS, sans attendre la nouvelle PKI.
3. Montez une hiérarchie ML-DSA **parallèle**, en pilote.
4. Gardez RSA pour l'ouverture de session par carte à puce et NDES.
5. Évitez tout nouveau certificat RSA/ECC valide au-delà de 2035, et raccourcissez les durées de vie.
