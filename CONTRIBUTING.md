# Contributing to OpenCloudDeck

OpenCloudDeck is in its foundation phase. Small, well-tested changes that preserve the security
model and plugin boundaries are welcome.

## Before opening a pull request

For significant features or new AWS service plugins, open an issue first. Describe:

- the developer problem being solved;
- required AWS read and write permissions;
- destructive or irreversible operations;
- expected audit events;
- how the change will be tested.

## Local setup

Requirements:

- Python 3.12+
- `uv`
- Node.js 24+
- npm 11+

Install dependencies:

```bash
make install
```

Run the API and frontend in separate terminals:

```bash
make dev-api
make dev-web
```

Run checks before submitting:

```bash
make test
make check
make build
```

## Contribution rules

- Never log credentials, session tokens, secret values, private keys, or authorization headers.
- AWS write operations must be opt-in, authorized, explicitly confirmed, and audited.
- Keep service-specific behavior in a plugin instead of the platform core.
- Declare the narrowest AWS permissions required by every plugin.
- Add tests for discovery, validation, authorization, and provider failure paths.
- Do not make the frontend responsible for enforcing authorization.

By contributing, you agree that your contribution is licensed under Apache License 2.0.

