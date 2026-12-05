# Project roadmap

**Owner and author:** Rahul Reddy
This roadmap is a sequence of proposed phases. Approval is required before starting each phase. Phase completion includes review of that phase before moving forward.

## Phase 0 — Project foundation (current)

- Establish permanent repository instructions.
- Document objectives, planned architecture and trust boundaries.
- Define phased delivery, security policy, and directory responsibilities.
- **Exit:** documents are reviewed for consistency and Rahul approves Phase 1.

## Phase 1 — Local application foundation

- Create the minimal Python/FastAPI service and health endpoint.
- Define configuration and error-handling conventions without embedding secrets.
- Add Pytest unit tests and local developer instructions.
- **Exit:** service starts locally and tests pass; review API and configuration boundaries.

## Phase 2 — Quality and local security checks

- Add formatting/static quality conventions and SonarQube integration design/configuration.
- Integrate Gitleaks and define secret incident handling.
- Document reproducible local checks and report handling.
- **Exit:** checks run on the approved workflow and block or report according to policy.

## Phase 3 — Container and CI pipeline

- Add a least-privilege Docker image and local build/run guidance.
- Add Jenkins pipeline stages for tests, quality, secret, dependency, and image checks.
- Integrate Trivy; retain traceable reports and image digests.
- **Exit:** pipeline produces a verified local artifact and fails closed for missing required gates.

## Phase 4 — Infrastructure and Kubernetes configuration

- Add Terraform and Kubernetes/Helm configuration, with Checkov policy checks.
- Review permissions, networking, resource limits, secrets delivery, and deployment health checks.
- Do not provision infrastructure until separately approved.
- **Exit:** configuration is reviewed and policy checks pass; any apply remains separately authorized.

## Phase 5 — AWS registry and cluster (explicit approval required)

- Design and, only after explicit approval, provision the minimum required AWS ECR/EKS resources.
- Publish approved images by digest and deploy through reviewed Helm configuration.
- Track estimated and actual cost, access scope, and teardown plan before provisioning.
- **Exit:** authorized non-production deployment is healthy, traceable, and reviewed.

## Phase 6 — GitOps and dynamic testing

- Configure Argo CD to reconcile reviewed desired state.
- Add scoped OWASP ZAP testing against an authorized non-production target.
- Validate promotion, rollback, scanner failure, and deployment failure paths.
- **Exit:** GitOps reconciliation and dynamic security workflow are reviewed and operational.

## Phase 7 — Data and observability

- Integrate PostgreSQL with migration, backup, access, and data-retention plans.
- Add Prometheus metrics and Grafana dashboards/alerts with data minimization.
- Review operational runbooks and recovery procedures.
- **Exit:** observability and persistence are tested in the approved environment and reviewed.

## Phase 8 — Hardening and release readiness

- Review threat model, dependency lifecycle, access control, resilience, and incident response.
- Validate security gates and exception expiry handling end to end.
- Complete documentation and operational handoff.
- **Exit:** release readiness review approves the defined release scope.

## Phase sequencing rules

- Phases may be adjusted through explicit review, but work does not silently cross a phase boundary.
- Cloud resources, external deployments, and cost-bearing actions require explicit approval in addition to phase approval.
- Any phase that encounters unexpected errors, permission failures, or quota limits stops safely; investigate and obtain direction before risky retries.
