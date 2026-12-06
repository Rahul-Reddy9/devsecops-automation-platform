# Security policy

## Purpose and scope

This policy defines proposed security gates for source, dependencies, containers, infrastructure, deployment, and runtime testing in `devsecops-automation-platform`. It applies to developer workflows and CI/CD as those are implemented. Rahul Reddy is the project owner and author. Tooling named here is planned; this policy does not authorize installation, deployment, or cloud use.

## Required gates and thresholds

| Gate | Tool | Default blocking threshold |
|---|---|---|
| Automated tests | Pytest | Any test failure or missing required test result blocks promotion. |
| Code quality | SonarQube | Failed configured quality gate blocks promotion. New-code thresholds must be configured before enforcement; do not invent a passing result when no gate is configured. |
| Python static analysis | Bandit | Any reported finding blocks the local check; review severity and confidence, fix unsafe code, and document a narrow false-positive suppression only when justified. Jenkins enforcement is pending approval. |
| Secret detection | Gitleaks | Any confirmed credential or private key blocks promotion, regardless of age or severity. |
| Dependency and image vulnerabilities | Trivy | Block Critical and High exploitable findings in shipped/runtime scope. Medium and lower findings are recorded and triaged. |
| Infrastructure configuration | Checkov | Block Critical and High policy findings for planned deployable infrastructure. Other findings are recorded and triaged. |
| Dynamic application testing | OWASP ZAP | Block release for confirmed Critical or High exploitable findings in the authorized test scope; triage Medium and lower findings. |
| Deployment health | Kubernetes/Argo CD | Failed health checks, failed reconciliation, unknown artifact digest, or drift from approved desired state blocks promotion. |

Severity follows the scanner's severity when available, with exploitability and reachable impact included in triage. If a scanner cannot run, its required gate is unknown and promotion is blocked. Scanner versions, configuration, and policy thresholds should be pinned or recorded when implemented.

## Handling findings

1. Stop the affected promotion when a blocking finding appears.
2. Preserve the relevant source revision, report, artifact digest, tool/version, and environment without including secrets.
3. Assign an owner and remediate. Rerun affected checks on the corrected revision/artifact.
4. For a detected secret, treat it as compromised: revoke or rotate it promptly, investigate use, and remove it from active code and history using an approved process. History cleanup does not replace rotation.
5. For vulnerability findings, assess reachability and exposure, but do not downgrade severity solely to make a gate pass. Record evidence for any reclassification.
6. For deployment or scanner failure, hold promotion and restore a known-good state if needed; do not bypass an unknown result.

## Secret scanning with Gitleaks

- Gitleaks v8.30.1 is pinned in `scripts/scan-secrets.ps1` for local scans. It uses the default upstream rules; no custom allowlist is configured.
- On Windows PowerShell, run `Set-ExecutionPolicy -Scope Process Bypass`, then `.\scripts\scan-secrets.ps1 -InstallOnly` and `.\scripts\scan-secrets.ps1` from the repository root. The script downloads the official Windows release into the ignored `.tools/` directory and verifies the pinned archive SHA-256 before execution.
- Jenkins Gitleaks execution is temporarily disabled: the `Secret Scanning` stage is absent from the Jenkinsfile, so Jenkins does not download or execute Gitleaks. The local implementation remains available. Re-enable Jenkins scanning only after a suitable security reassessment or Rahul's explicit approval.
- The scan examines tracked and non-ignored working-tree files and Git history. Git's standard ignore rules keep virtual environments, caches, local `.env` files, and generated artifacts out of the working-tree scan; tracked files are still scanned even if an ignore rule later matches them.
- Gitleaks console output is run with full redaction. It reports finding metadata without printing secret values. No persistent Gitleaks report file is created, because scan reports can themselves contain sensitive material. Jenkins should not archive or copy unredacted scanner output.
- A non-zero Gitleaks exit code, whether caused by a finding or scan error, causes the local script to fail. Jenkins enforcement is inactive while the stage is disabled. Do not suppress findings or add broad allowlists. Report false positives through a narrowly scoped, reviewed exception process.
- **Upstream risk (reviewed 2026-12-06):** Gitleaks v8.30.1's `go.mod` includes the dependency versions named in upstream issue #2305, including `golang.org/x/sys` v0.30.0, `golang.org/x/text` v0.22.0, `golang.org/x/crypto` v0.35.0, `github.com/ulikunitz/xz` v0.5.12, and `github.com/nwaples/rardecode/v2` v2.1.0. The issue remains open and the official releases page lists no later release with the proposed dependency updates. The issue is a report, not a maintainer-confirmed advisory, and exploitability through this project's scan settings has not been established. Jenkins activation remains disabled until a suitable security reassessment or Rahul's explicit approval. Do not treat a successful local scan as clearance of this tool risk.

### Responding to a detected secret

Treat every detected credential as compromised. Revoke or rotate it immediately with the issuing service, assess logs and access for misuse, and notify the project owner through the incident channel. Remove the value from the working tree and follow the approved history-removal procedure, but do not treat deletion from Git history as a substitute for rotation: copies may already exist in clones, forks, caches, or logs. Keep incident reports free of the secret value.

### Preventing future commits

- Keep real credentials in approved runtime or CI secret stores. Never put them in source, configuration examples, test fixtures, command lines, or build output.
- Keep `.env` files ignored and use nonfunctional placeholders in `.env.example`.
- Run `.\scripts\scan-secrets.ps1` before committing. Review new files and staged changes, and do not bypass a failing scan.
- Jenkins Gitleaks execution is currently disabled; local scanning does not replace careful review or safe credential handling.

## Python SAST with Bandit

- Static Application Security Testing (SAST) inspects source code for potentially unsafe patterns without executing the application. Bandit analyzes Python syntax trees with plugins for common security issues; it complements tests and review but cannot prove the absence of vulnerabilities.
- Bandit **1.9.4** is pinned as `bandit[toml]==1.9.4` in the development dependencies. It is configured in `pyproject.toml` and the documented scan targets only `application/`; tests, virtual environments, caches, build outputs, and Git metadata are excluded. The default Bandit checks run without a broad skip list.
- Run locally from the repository root using `.venv\Scripts\python.exe -m bandit -c pyproject.toml -r application`. The command exits non-zero for reported findings; all findings block the local check pending review and remediation.
- Interpret severity as impact and confidence as how strongly the pattern matches. Review the source and data flow, prefer safe APIs and validation, then rerun the scan. Do not suppress meaningful findings. If a result is demonstrably a false positive or safe use, use a narrowly scoped `# nosec` naming the rule and explain the rationale beside it; review that exception later.
- Jenkins Bandit enforcement is **pending approval**. The current Jenkinsfile is unchanged and has no Bandit stage. A proposed stage belongs after dependency installation and before tests, but it must not be activated without Rahul's approval. The Gitleaks stage remains disabled.

## Exceptions

An exception must be documented before a release proceeds and include: finding/reference, affected component and environment, rationale, risk assessment, compensating controls, named approver, accountable owner, and expiry date. Exceptions must be narrow and time-limited, reviewed at expiry, and removed when remediation is complete. Secret exposures and failed deployment health checks cannot be waived as routine exceptions. Any exception workflow and approver authority must be agreed before implementation.

## Credentials and data

- Never commit credentials, tokens, private keys, or production data.
- Supply secrets at runtime through an approved secret manager or CI credential mechanism, with least privilege and rotation.
- Redact secrets from logs, reports, test fixtures, screenshots, and artifacts.
- Use synthetic or minimized data for development and testing. Limit personal data in telemetry and logs.
- Do not read, export, or copy credential stores as part of routine project work.

## Supply chain and infrastructure

- Review dependency changes and use supported, traceable versions.
- Build images from trusted base images, avoid embedded credentials, and deploy by immutable digest.
- Review Terraform plans and Kubernetes/Helm changes before apply or release.
- Use least-privilege CI identities and isolate untrusted change validation from deployment credentials.
- AWS provisioning, cloud costs, and deployment require explicit approval. No automated pipeline may infer that approval.

## Policy changes and incident handling

Changes to thresholds or exceptions require review and a documented rationale. On suspected credential exposure, unauthorized deployment, or material security incident, stop affected automation, preserve non-sensitive evidence, revoke impacted credentials where authorized, notify the project owner through the established channel, and resume only after containment and review. Do not publish sensitive incident details in repository artifacts.
