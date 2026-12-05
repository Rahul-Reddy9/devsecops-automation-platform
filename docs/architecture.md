# Architecture

## Purpose and status

This document describes the intended architecture for `devsecops-automation-platform`, owned and authored by Rahul Reddy. The system is planned and will be implemented incrementally after approval of each phase. AWS ECR/EKS and other cloud activity are future options, not authorized actions. Early work should favor local development and free tools.

## Logical components

1. **API service:** Python and FastAPI expose the application interface. Request validation and explicit error handling form the API boundary.
2. **Persistence:** PostgreSQL stores application data. The service accesses it through a narrowly scoped data-access layer. Credentials are supplied at runtime through an approved secret mechanism, never committed or embedded in images.
3. **Tests:** Pytest exercises unit and integration behavior. Tests should be deterministic and avoid real cloud resources.
4. **CI orchestration:** Jenkins checks out the reviewed source revision and runs the pipeline stages. Credentials, if ever needed, are supplied through managed credentials and narrowly scoped identities; pipeline logs must redact sensitive values.
5. **Code quality:** SonarQube reports maintainability and code-quality findings. Its quality gate is one input to promotion, alongside security and test results.
6. **Source secret detection:** Gitleaks scans repository changes and relevant history where configured. A detected credential is treated as exposed: stop promotion, revoke or rotate it, and follow the incident process; removing it from the current tree alone is insufficient.
7. **Dependency and image analysis:** Trivy scans dependencies and built container images for known vulnerabilities and configuration issues. Scan results are tied to the exact artifact digest.
8. **Infrastructure-as-code analysis:** Checkov evaluates Terraform and Kubernetes-related configuration against configured policies before infrastructure changes are approved.
9. **Build and packaging:** Docker builds a versioned service image from a reviewed source revision. Builds should be reproducible, use trusted minimal base images, avoid embedding secrets, and run as a non-root user where feasible.
10. **Infrastructure provisioning:** Terraform describes infrastructure. A plan is reviewed before any apply. AWS resources, permissions, and costs require explicit approval before provisioning.
11. **Artifact registry:** AWS ECR is the planned registry in the AWS phase. Images are referenced by immutable digest for deployment and traceability.
12. **Runtime platform:** Kubernetes on AWS EKS is planned for a later phase. Helm packages deployment configuration. Workload permissions, network exposure, resource limits, health probes, and secret delivery are configured deliberately.
13. **GitOps delivery:** Argo CD reconciles approved, version-controlled desired state to Kubernetes. Promotion changes reference a reviewed image digest and configuration revision; drift and failed reconciliation are surfaced.
14. **Dynamic testing:** OWASP ZAP performs authorized dynamic testing against a designated non-production deployment. Scope, credentials, and target must be explicitly configured; scans must not target arbitrary or production systems.
15. **Observability:** Prometheus scrapes approved service and platform metrics; Grafana presents dashboards and alerts. Metrics and logs should avoid secrets and unnecessary personal data.

## Security flow

The intended CI security flow is:

1. A proposed change is reviewed and its source revision is identified.
2. The pipeline runs formatting or static checks as adopted, Pytest, and SonarQube analysis.
3. Gitleaks checks for exposed secrets. A confirmed secret blocks promotion and triggers credential revocation/rotation and incident handling.
4. Checkov evaluates infrastructure configuration; Trivy evaluates dependencies and the built image. Findings are classified using the security policy.
5. The image is built once, assigned a traceable version, scanned, and promoted by digest only if all required gates pass or a documented, time-limited exception is approved.
6. An authorized deployment change updates the GitOps configuration. Argo CD applies the desired state in the approved environment.
7. OWASP ZAP checks the authorized non-production endpoint. Runtime health and security-relevant signals are monitored through Prometheus and Grafana.

CI results should retain source revision, tool/version information, scan results, image digest, approval/exception reference, and deployment revision, while excluding secrets. Pipeline jobs use least privilege and should not grant cloud access to untrusted pull-request code.

## Deployment flow

### Local development

Developers run the API and tests locally with approved dependencies. PostgreSQL may be run locally in a later phase. No cloud resources are needed for this flow.

### Future controlled environment flow

After approval and implementation of the relevant phases: reviewed source → Jenkins quality and security gates → versioned Docker image → Trivy scan → authorized publication to ECR → reviewed Helm/GitOps configuration referencing the image digest → Argo CD reconciliation to EKS → health checks and Prometheus/Grafana monitoring → authorized OWASP ZAP test in non-production.

Terraform plans are reviewed separately and applied only after explicit authorization. No pipeline stage may autonomously create cloud resources or incur costs without that authorization.

## Trust boundaries and failure handling

- Treat pull-request code, build agents, registries, CI credentials, deployment credentials, cluster control plane, database, and external scanners as separate trust boundaries.
- Restrict credentials by purpose, environment, and duration. Do not print secrets or persist them in artifacts.
- Fail closed when a mandatory gate cannot run or its result is unknown. Do not treat a scanner outage or missing report as a pass.
- Stop release promotion on a policy-blocking finding, failed tests, an unverified artifact, or failed deployment health checks. Preserve evidence, notify the responsible owner through the established process, remediate, and rerun relevant checks.
- Allow exceptions only through the documented security policy, with a named approver, scope, rationale, compensating controls, and expiry.

## Architectural constraints

- Implement only after the phase is approved; this architecture does not authorize infrastructure or deployments.
- Keep local workflows useful without AWS.
- Keep application configuration external to source and images.
- Pin and trace dependencies and deployment artifacts as implementation matures.
- Revisit this document through reviewed changes when approved requirements change.
