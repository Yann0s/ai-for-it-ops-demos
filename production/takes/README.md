# production/takes — prises d'agents (épisode 8.1)

Scripts de tournage des scènes où **l'agent** interroge la PKI via `windows-mcp`.
Tous sont appelés par un raccourci du Bureau (`C:\Users\Public\Desktop`) : le SSH
ouvre les processus en **session 0**, donc sans bureau — seul un double-clic sur un
raccourci affiche une fenêtre. La souris VNC répond, la frappe clavier est à éviter
(AZERTY contre table US), d'où des scripts à argument plutôt qu'un prompt tapé.

## Piège du lab : deux comptes `user02`

| Compte | Profil | Agents installés |
|---|---|---|
| `cli-02\user02` (local) | `C:\Users\User02` | `claude.exe` 2.1.340, `vibe.exe` |
| `aiitops\user02` (domaine) | `C:\Users\user02.AIITOPS` | aucun |

La session du bureau est ouverte par le **compte de domaine**, qui n'a pas le droit de
lire le profil local : lancer `claude.exe` depuis le bureau échoue en « Accès refusé ».
Lancer depuis le SSH marche mais n'affiche aucune fenêtre. Il faut donc installer (et
authentifier) les agents sous le compte qui tient la session, ou ouvrir la session avec
le compte local — décision utilisateur.

## Fichiers

- `check-agents.ps1` — présence de `claude`/`vibe`, WinRM 5985/5986 vers l'ICA et le DC
- `check-mcp-config.ps1` — endpoint MCP déclaré par chaque agent (les deux pointent sur `:8010`)
- `take-a-claude-pki.ps1` — prise A : Claude Code, consigne PKI en argument
- `diag-desktop.ps1` — qui tient la session du bureau et que peut-il lire
