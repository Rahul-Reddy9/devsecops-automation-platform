# Project instructions

These instructions apply to all work in this repository.

## Project identity and scope

- Project: `devsecops-automation-platform`
- Owner and author: Rahul Reddy
- Build the project from scratch. Open-source software may inform architecture, but do not clone or copy another project.
- Work one approved phase at a time. Do not begin a later phase until Rahul approves it.
- For each task, inspect the workspace and relevant files before editing.
- For the current Phase 0, create or edit only the six documentation and instruction files named in the approved request. Do not implement the application.

## Safe development

- Never delete, rename, move, or overwrite an existing file without explicit permission. Inspect existing content first; if a requested path already exists, stop and ask before replacing it.
- Never run `git add`, `git commit`, or `git push`. Do not initialize Git unless explicitly approved.
- Never create AWS resources, deploy, or incur cloud costs without explicit approval.
- Never expose, store, or commit credentials, tokens, private keys, or other secrets. Use placeholders in documentation and examples; do not read credential stores.
- Prefer local development and free tools. Do not install dependencies, start containers, or deploy unless the active phase authorizes it.
- Stop safely on unexpected errors, permission failures, or quota limits. Explain the issue and do not retry in a way that could cause side effects.
- Keep changes limited to the active, approved phase and its deliverables.

## Engineering and verification

- Use Python and FastAPI for the service, with Pytest for tests.
- Keep CI checks explicit and fail closed for security policy violations. Document exceptions with owner, rationale, scope, and expiry; never silently suppress findings.
- Treat secrets, source code, dependencies, container images, infrastructure-as-code, Kubernetes configuration, and runtime behavior as security review surfaces.
- Review each phase's changes for consistency and scope. Run only checks appropriate to the approved phase; do not add tests or perform external actions unless requested or authorized.
- Report changed files and verification results clearly. Report Git status without staging or committing.

## Planned platform components

The roadmap may introduce Jenkins, SonarQube, Gitleaks, Trivy, Checkov, Docker, Terraform, AWS ECR/EKS, Kubernetes, Helm, Argo CD, OWASP ZAP, Prometheus, Grafana, and PostgreSQL in later phases. Their inclusion in planning does not authorize installation, cloud provisioning, deployment, or use of credentials.
