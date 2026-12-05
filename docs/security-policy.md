# Security policy

## Purpose and scope

This policy defines proposed security gates for source, dependencies, containers, infrastructure, deployment, and runtime testing in `devsecops-automation-platform`. It applies to developer workflows and CI/CD as those are implemented. Rahul Reddy is the project owner and author. Tooling named here is planned; this policy does not authorize installation, deployment, or cloud use.

## Required gates and thresholds

| Gate | Tool | Default blocking threshold |
|---|---|---|
| Automated tests | Pytest | Any test failure or missing required test result blocks promotion. |
| Code quality | SonarQube | Failed configured quality gate blocks promotion. New-code thresholds must be configured before enforcement; do not invent a passing result when no gate is configured. |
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
