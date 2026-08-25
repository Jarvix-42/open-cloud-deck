# OpenCloudDeck

> An open-source, plugin-driven developer control plane for AWS.

OpenCloudDeck aims to make AWS infrastructure easier to deploy, operate, monitor, and understand—without forcing every developer or early-stage startup to become an AWS expert.

Instead of navigating multiple AWS consoles and connecting services manually, teams will be able to manage applications, infrastructure, logs, metrics, deployments, domains, and operational actions through one consistent interface.

> [!IMPORTANT]
> OpenCloudDeck is currently in the architecture and early development stage. It is not yet ready for production use.

## The problem

AWS provides powerful infrastructure services, but operating even a moderately sized application can involve many separate products and interfaces:

* EC2 for virtual machines
* ECS for container orchestration
* ECR for container images
* CloudWatch for logs, metrics, and alarms
* S3 for object storage
* Lambda for serverless functions
* Route 53 for DNS
* ACM for certificates
* Elastic Load Balancing for traffic management
* IAM for access control
* Cost Explorer for cost visibility

Developers often need to move between these services, understand how they are connected, configure permissions, inspect logs, monitor deployments, and avoid dangerous changes.

OpenCloudDeck intends to provide a simpler application-centric experience on top of AWS.

## Vision

The long-term goal is to provide the simplicity of a modern developer platform while keeping infrastructure inside the user's own AWS account.

A developer should be able to:

1. Connect an AWS account securely.
2. Discover existing infrastructure.
3. View resources by application and environment.
4. Deploy and update applications.
5. Inspect metrics and logs.
6. Open secure browser-based EC2 terminal sessions.
7. Configure domains, HTTPS, storage, alerts, and scaling.
8. Preview the impact and estimated cost of a change.
9. Apply the change through an approval-controlled workflow.
10. Review a complete audit trail or roll back when supported.

OpenCloudDeck is not intended to replace AWS. It is intended to provide a safer and more understandable operating layer over AWS.

## Core principles

### Application-centric

Users should primarily work with applications and environments—not disconnected AWS resource identifiers.

### Secure by default

OpenCloudDeck will prefer:

* Temporary AWS credentials
* IAM role assumption
* Least-privilege permissions
* AWS Systems Manager Session Manager
* Explicit approval for destructive operations
* Secret redaction
* Detailed audit history

Permanent AWS access keys and PEM-file storage will not be the default connection methods.

### Open source

The frontend, backend, plugin SDK, official plugins, deployment configuration, and documentation will be developed openly.

Teams will be able to self-host the complete platform.

### Plugin-driven

AWS service integrations should be implemented as plugins rather than hard-coded into the platform core.

Contributors should be able to add support for services such as Route 53, RDS, SES, SQS, SNS, or API Gateway without restructuring the entire application.

### Preview before execution

Infrastructure changes should follow a consistent lifecycle:

```text
Request → Validate → Authorize → Plan → Approve → Execute → Verify → Audit
```

When possible, users should see:

* Resources being created, updated, replaced, or deleted
* Expected service interruption
* Estimated cost impact
* Required permissions
* Available rollback or recovery options

### No AI-first design

The initial releases will focus on building a dependable AWS control plane.

AI-assisted recommendations and operations are planned only after the platform has reliable infrastructure data, metrics, audit history, policies, and safety controls.

## Planned capabilities

### AWS account management

* Secure AWS account connection using IAM roles
* Temporary credentials through AWS STS
* Multi-account support
* Multi-region resource discovery
* Connection health and permission checks
* Read-only and operator access modes

### Application inventory

* Applications and environments
* Resource ownership
* Resource relationship mapping
* Tags and metadata
* Managed, imported, and observed resources
* Infrastructure drift detection

### EC2

* Instance discovery
* Create, start, stop, reboot, resize, and terminate
* CPU, network, disk, and status metrics
* Browser terminal using Systems Manager Session Manager
* EBS volume and snapshot management
* Security-group visibility
* Operational quick actions
* Scheduled start and stop
* Cost estimates

### ECS and ECR

* Cluster and service discovery
* Task and deployment visibility
* CPU and memory metrics
* Container Insights integration
* Task-definition revisions
* Service scaling
* Container image visibility
* Deployment progress
* Rollbacks
* CloudWatch log integration

### CloudWatch

* Metrics and dashboards
* Live-log streaming
* Log search and filtering
* Alarms
* Deployment and infrastructure events
* Application health views

### S3

* Bucket discovery
* File browsing
* Upload and download
* Versioning visibility
* Lifecycle configuration
* Encryption and public-access checks
* Retention-aware deletion workflows

### Lambda

* Function discovery
* Invocation
* Deployment
* Version and alias management
* Environment configuration
* Metrics and logs
* Trigger visibility

### Networking and domains

Planned plugins include:

* Route 53
* AWS Certificate Manager
* Elastic Load Balancing
* VPC visibility
* Security groups
* Domain and HTTPS workflows

A future workflow may allow developers to connect a domain to an application while OpenCloudDeck coordinates DNS records, certificates, load balancers, and verification.

## Plugin architecture

OpenCloudDeck will support two types of plugins.

### Standard plugins

Standard plugins will use:

* Python
* Boto3
* YAML or JSON UI schemas
* Pydantic validation
* Core platform UI components

A contributor should be able to create many AWS integrations without writing React.

### Advanced plugins

Advanced plugins may provide custom React components for interfaces that cannot be represented effectively using schemas, including:

* Browser terminals
* Live-log explorers
* Architecture graphs
* Advanced monitoring dashboards
* File browsers

### Example plugin layout

```text
plugins/aws_route53/
├── README.md
├── plugin.yaml
├── pyproject.toml
├── backend/
│   └── aws_route53/
│       ├── plugin.py
│       ├── client.py
│       ├── discovery.py
│       ├── actions.py
│       ├── schemas.py
│       ├── permissions.py
│       └── tests/
└── frontend/
    ├── pages/
    ├── components/
    └── index.ts
```

Each plugin should explicitly declare:

* Required AWS permissions
* Supported resource types
* Read and write capabilities
* Destructive actions
* Approval requirements
* Configuration schemas
* UI contributions
* Audit events

Third-party plugin isolation and signing will be introduced before an external plugin marketplace is supported.

## Planned technology stack

### Backend

* Python
* FastAPI
* Boto3
* Pydantic
* PostgreSQL
* Redis
* Background job workers
* WebSockets
* Alembic

### Frontend

* React
* TypeScript
* Vite
* Reusable UI component system
* Schema-driven plugin interfaces

### Deployment

* Docker
* Docker Compose
* Self-hosted installation
* Infrastructure-as-code templates
* Production deployment documentation

## Planned repository structure

```text
open-cloud-deck/
├── backend/
│   ├── clouddeck/
│   │   ├── api/
│   │   ├── auth/
│   │   ├── aws/
│   │   ├── audit/
│   │   ├── database/
│   │   ├── jobs/
│   │   ├── models/
│   │   ├── plugins/
│   │   ├── policies/
│   │   └── security/
│   ├── migrations/
│   └── tests/
├── frontend/
│   └── src/
│       ├── api/
│       ├── app/
│       ├── components/
│       ├── layouts/
│       ├── pages/
│       ├── plugins/
│       ├── routes/
│       └── styles/
├── plugin-sdk/
│   ├── python/
│   └── frontend/
├── plugins/
│   ├── aws_ec2/
│   ├── aws_ecs/
│   ├── aws_ecr/
│   ├── aws_s3/
│   └── aws_cloudwatch/
├── deployment/
├── docs/
├── examples/
└── docker-compose.yml
```

This structure may evolve as the initial architecture is implemented.

## Resource ownership

OpenCloudDeck will distinguish between three resource states:

| State    | Meaning                                                    |
| -------- | ---------------------------------------------------------- |
| Managed  | Created and controlled by OpenCloudDeck                    |
| Imported | Existing infrastructure intentionally added for management |
| Observed | Discovered infrastructure available only for visibility    |

This distinction is important for safe update and deletion workflows.

Deleting an application must not accidentally delete an imported database, retained S3 bucket, shared hosted zone, or externally managed resource.

## Security model

Security is a primary part of the project—not a later feature.

Planned controls include:

* AWS IAM role assumption
* Unique external IDs
* Temporary STS credentials
* Least-privilege plugin permissions
* Role-based access control
* Approval workflows
* Append-only audit records
* Sensitive-value redaction
* Encrypted stored configuration
* Destructive-action protection
* Session expiration and revocation
* Plugin permission previews
* CloudTrail-compatible activity
* Dependency and container scanning
* Responsible vulnerability disclosure

OpenCloudDeck will not ask users to disable AWS security controls for convenience.

## Logging

The platform will separate three categories of logs.

### Audit logs

Records who requested, approved, and executed a change.

### Operation logs

Records each step performed by OpenCloudDeck while interacting with AWS.

### Application logs

Displays logs generated by customer workloads and retrieved from services such as CloudWatch.

Credentials, session tokens, secret values, authorization headers, private keys, and protected environment variables must never appear in logs.

## Roadmap

### Phase 1 — Foundation

* Open-source backend and frontend
* Authentication and organizations
* AWS account connection
* Multi-account and multi-region discovery
* Plugin SDK
* RBAC and policy enforcement
* Job execution engine
* Audit logs
* Docker Compose self-hosting
* Initial EC2, ECS, ECR, S3, and CloudWatch plugins

### Phase 2 — AWS operations

* Lambda
* Route 53
* ACM
* Load balancers
* RDS
* API Gateway
* SQS and SNS
* Secrets Manager
* Browser-based EC2 terminal
* Backups and snapshots
* Cost visibility

### Phase 3 — Application workflows

* Git repository integration
* Application deployments
* Environment creation
* Domains and HTTPS
* Preview environments
* Rollbacks
* Autoscaling
* Scheduled jobs
* Resource relationship graph
* Git-backed desired configuration
* Drift detection

### Phase 4 — Ecosystem

* External plugin SDK
* Signed plugin registry
* Isolated plugin execution
* Advanced approval workflows
* Policy templates
* Enterprise authentication
* Public API and webhooks
* High-availability deployment
* Hosted platform option

### Phase 5 — Intelligence

* Cost recommendations
* Resource rightsizing
* Failure diagnosis
* Log summarization
* Security recommendations
* Scaling suggestions
* Natural-language change requests
* Mandatory plans and approvals before AI-proposed operations

## Project status

OpenCloudDeck is under active early development.

The first development milestone will focus on:

1. Establishing the backend and frontend foundations.
2. Defining a stable plugin contract.
3. Connecting AWS accounts securely.
4. Discovering EC2 resources.
5. Displaying EC2 state and CloudWatch metrics.
6. Executing one safe, audited EC2 operation.

The first development slice now includes a FastAPI control plane, a React dashboard, a plugin
registry, EC2 discovery, CloudWatch CPU metrics, and guarded EC2 start/stop/reboot actions.

No production release is currently available.

## Development

Requirements:

- Python 3.12+
- [`uv`](https://docs.astral.sh/uv/)
- Node.js 24+
- npm 11+

Install dependencies:

```bash
make install
```

Start the API and frontend in separate terminals:

```bash
make dev-api
make dev-web
```

Open `http://localhost:5173`. The API documentation is available at
`http://localhost:8000/docs`.

OpenCloudDeck uses the standard AWS credential chain for local development. Copy `.env.example`
to `.env` to select a region, profile, or assumable role. AWS mutations remain disabled unless
`OCD_AWS_ALLOW_MUTATIONS=true` is explicitly configured.

Alternatively, run the current stack with Docker:

```bash
docker compose up --build
```

See [Architecture](docs/architecture.md), [Plugin development](docs/plugins.md), and
[Contributing](CONTRIBUTING.md) for more details.

## Contributing

Contributions will be welcome as the initial architecture is established.

Planned contribution areas include:

* AWS service plugins
* Backend development
* Frontend components
* Security reviews
* Infrastructure-as-code templates
* Documentation
* Testing
* Accessibility
* UI/UX design

Before building a major feature, contributors should open an issue describing:

* The problem being solved
* The proposed approach
* Required AWS permissions
* Security considerations
* Destructive operations
* Testing strategy

Contribution guidelines and plugin development documentation will be added during Phase 1.

## License

OpenCloudDeck is licensed under the [Apache License 2.0](LICENSE).

## Disclaimer

OpenCloudDeck is an independent open-source project and is not affiliated with, endorsed by, or sponsored by Amazon Web Services.

AWS, Amazon Web Services, and the names of AWS services are trademarks of Amazon.com, Inc. or its affiliates.

This project is in early development. Do not use it to manage production infrastructure until a stable release and security review are available.

---

If this project interests you, watch the repository, join the discussions, or contribute to the architecture and initial plugins.
