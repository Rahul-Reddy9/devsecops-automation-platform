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

## Safety boundaries

Do not commit secrets or credentials. Do not initialize or mutate Git history, provision cloud resources, incur cloud costs, install dependencies, start containers, or deploy unless explicitly authorized for the active phase. Never overwrite or delete existing files without permission.
