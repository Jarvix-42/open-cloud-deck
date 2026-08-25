# Security policy

OpenCloudDeck can perform privileged cloud operations. Security reports must not be posted in a
public issue.

## Supported versions

The project has not published a production-ready release. The `main` branch receives security
fixes during early development.

## Reporting a vulnerability

Use GitHub's private vulnerability reporting feature for this repository. Include:

- the affected component and version or commit;
- reproduction steps;
- potential AWS permissions and resources affected;
- proof-of-concept material with secrets removed;
- recommended mitigations, if known.

Do not include real AWS credentials, private keys, customer data, or active exploit endpoints.

## Security invariants

- The browser never receives AWS credentials.
- AWS access uses the standard credential chain or temporary STS role sessions.
- Mutations are disabled by default.
- Destructive actions require a dedicated design and stronger approvals before implementation.
- External Python plugins are disabled by default because they execute inside the API process.
- Logs must redact secrets and authentication material.

