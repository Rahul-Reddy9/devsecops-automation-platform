# Planned repository structure

The following is the target layout, introduced incrementally as phases are approved. Items marked **planned** do not need to exist yet. Keep each phase limited to its approved scope.

```text
devsecops-automation-platform/
├── AGENTS.md                    # Permanent project instructions and safety rules
├── README.md                    # Project purpose, objectives, and entry points
├── pyproject.toml               # Planned Python project and tool configuration
├── Jenkinsfile                  # Planned CI pipeline definition
├── Dockerfile                   # Planned API container build
├── .dockerignore                # Planned container build exclusions
├── .gitignore                   # Planned generated/local file exclusions
├── app/                          # Planned FastAPI application package
│   ├── __init__.py
│   ├── main.py                  # API construction and routes
│   ├── config.py                # Validated non-secret settings and secret references
│   ├── api/                     # Route and request/response boundaries
│   ├── services/                # Application use cases
│   └── db/                      # Planned persistence and PostgreSQL access
├── tests/                       # Pytest unit and integration tests; synthetic data only
├── docs/
│   ├── architecture.md          # Components, trust/security flow, deployment flow
│   ├── project-roadmap.md       # Approved-phase sequence and exit criteria
│   ├── security-policy.md       # Gates, thresholds, exceptions, and response
│   └── repository-structure.md  # Directory responsibilities and target layout
├── scripts/                     # Planned local developer and validation helpers
├── infra/                       # Planned Terraform; no apply without approval
├── deploy/                      # Planned Kubernetes and Helm desired state
├── argocd/                      # Planned Argo CD application definitions
├── monitoring/                  # Planned Prometheus rules and Grafana dashboards
└── security/                    # Planned scanner configuration and policy data
```

## Responsibilities and boundaries

- **Root files:** project guidance, overview, dependency/tool configuration, CI and container entry points. Never store secrets here.
- **`app/`:** API and business behavior; keep route handling, use cases, configuration, and persistence responsibilities clear.
- **`tests/`:** fast unit tests and explicitly marked integration tests. Default tests must not create cloud resources or require production data.
- **`docs/`:** architecture, operating policy, phase plans, and decision records as adopted. Keep documentation aligned with the implemented state and identify future plans as planned.
- **`scripts/`:** reproducible local tasks, with safe defaults and no implicit deployment or cloud provisioning.
- **`infra/`:** Terraform source and environment inputs. Never commit secrets or state files; plans require review and apply requires explicit authorization.
- **`deploy/` and `argocd/`:** Kubernetes/Helm desired state and GitOps application configuration. Reference approved images by digest and externalize secrets.
- **`monitoring/`:** Prometheus rules and Grafana dashboards; avoid secret or unnecessary personal data in metrics.
- **`security/`:** versioned configuration for Gitleaks, Trivy, Checkov, SonarQube, and OWASP ZAP as adopted. Exceptions must be narrow, reviewed, and expire.

Directories are added only when an approved phase needs them. Generated reports, credentials, local environment files, Terraform state, and runtime data must be excluded from version control through appropriate ignore rules when those are introduced.
