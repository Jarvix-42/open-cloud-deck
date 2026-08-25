# Architecture

OpenCloudDeck is a self-hosted control plane composed of a React frontend, a FastAPI control-plane
API, background workers, and service plugins.

```text
Browser → React UI → FastAPI control plane → AWS plugin → AWS APIs
                         │
                         ├── authorization and policy
                         ├── operation planning
                         ├── audit events
                         └── background jobs
```

## Trust boundaries

The frontend is an untrusted presentation layer. Every authorization decision, confirmation check,
and AWS mutation is enforced by the backend.

The API never returns AWS credentials to the browser. For self-hosted development, Boto3 uses the
standard AWS credential chain. For connected accounts, the platform assumes a customer role and
uses short-lived STS credentials.

## Plugin boundary

Plugins contribute metadata, capabilities, required permissions, and API routers. The core owns:

- authentication and organizations;
- account connections;
- authorization and approvals;
- audit recording;
- operation execution and retries;
- plugin lifecycle;
- shared UI contracts.

AWS-specific API calls belong in their corresponding plugin.

## Resource ownership

Future persistence will distinguish managed, imported, and observed resources. Until persistent
ownership is implemented, the EC2 plugin discovers resources and exposes only guarded start, stop,
and reboot actions. Termination is deliberately excluded.

## Current milestone

The first milestone includes:

- platform health and plugin inventory APIs;
- EC2 discovery across a selected region;
- EC2 CPU metrics through CloudWatch;
- start, stop, and reboot operations protected by an installation-level opt-in and exact-instance
  confirmation;
- structured request and audit logging;
- a responsive React infrastructure dashboard.

PostgreSQL and Redis are present as opt-in local services but are not yet runtime dependencies.

