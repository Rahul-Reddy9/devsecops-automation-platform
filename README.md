# DevSecOps Automation Platform

**Owner and author:** Rahul Reddy
**Repository:** `devsecops-automation-platform`

An incremental, security-focused delivery platform for a Python and FastAPI service. The project is being built from scratch, with security checks integrated into development, continuous integration, delivery, deployment, and runtime monitoring.

## Objectives

- Provide a maintainable FastAPI application with automated Pytest coverage.
- Make security checks visible and actionable throughout the software delivery lifecycle.
- Build reproducible container and infrastructure workflows, then deploy to Kubernetes through a controlled GitOps process.
- Add application and platform observability with Prometheus and Grafana.
- Keep early development local and cost-conscious; introduce AWS resources only after explicit approval.
- Document decisions, security gates, operational responsibilities, and phased implementation before implementation begins.

## Planned technology

| Area | Planned tools |
|---|---|
| API and tests | Python, FastAPI, Pytest |
| CI/CD and code quality | Jenkins, SonarQube |
| Security analysis | Gitleaks, Trivy, Checkov, OWASP ZAP |
| Packaging and infrastructure | Docker, Terraform |
| Registry and orchestration | AWS ECR and EKS (later phases), Kubernetes, Helm |
| Deployment automation | Argo CD |
| Observability and data | Prometheus, Grafana, PostgreSQL |

The tools are planned components, not a claim that they are installed or deployed. AWS use, cloud costs, and external deployments require explicit approval.

## Delivery approach

Work proceeds one approved phase at a time. Phase 0 establishes project instructions, architecture, roadmap, security policy, and repository layout. Application code and automation are deferred to later approved phases. Each phase is reviewed before proceeding.

See [the architecture](docs/architecture.md), [the roadmap](docs/project-roadmap.md), [the security policy](docs/security-policy.md), and [the planned repository structure](docs/repository-structure.md).

## Secret scanning

The repository uses Gitleaks **v8.30.1** with its default rules. On Windows, open PowerShell at the repository root and run:

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\scripts\scan-secrets.ps1 -InstallOnly
.\scripts\scan-secrets.ps1
```

The script downloads the official Windows release into the ignored `.tools/` directory and verifies its pinned SHA-256 before use. The scan checks tracked and non-ignored working-tree files plus Git history, redacts detected values in console output, and returns a non-zero exit code for findings or scan errors. It does not write a report file containing secrets. Jenkins Gitleaks execution is temporarily disabled because of an unresolved upstream dependency security concern in v8.30.1; activation requires a suitable security reassessment or Rahul's explicit approval. See [the security policy](docs/security-policy.md) for details and incident response.

## Python SAST with Bandit

Static Application Security Testing (SAST) analyzes source code for common security-sensitive coding patterns without running the application. This project uses Bandit **1.9.4**, pinned in the development dependencies, to inspect Python code in `application/` with Bandit's default checks. Run it from the repository root in the project environment:

```powershell
.\.venv\Scripts\python.exe -m bandit -c pyproject.toml -r application
```

Bandit findings include a rule, severity, confidence, and location. Review each finding in context and remediate unsafe behavior; the command fails when findings are reported. Do not suppress meaningful findings. A narrowly scoped `# nosec` is appropriate only after confirming a false positive or documented safe use and explaining the rationale inline. Bandit is a pattern-based aid, not proof that the application is secure. Jenkins enforcement is **pending approval**; this phase does not modify the Jenkins pipeline.

## Safety boundaries

Do not commit secrets or credentials. Do not initialize or mutate Git history, provision cloud resources, incur cloud costs, install dependencies, start containers, or deploy unless explicitly authorized for the active phase. Never overwrite or delete existing files without permission.
