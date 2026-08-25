# GitHub publication strategy

## Repository recommendation

Use a dedicated repository named `whatsapp-governance-platform` under the
`felipeozacarias` account. Do not mix this project with the existing automation
or functional QA challenge repositories.

## Publication stages

### Stage 1 — private baseline

Publish the POC as a private repository after:

- local database and generated artifacts are excluded;
- no credentials, sessions, real conversations, or personal files are present;
- source, tests, CI, architecture, QA plan, security model, and roadmap are included;
- local tests pass.

Recommended first commit:

```text
chore: establish portfolio-ready POC baseline
```

### Stage 2 — remote quality validation

Keep the repository private until:

- GitHub Actions passes lint, type checking, security scan, and tests;
- branch protection is enabled for `main`;
- secret scanning and Dependabot are configured where available;
- the README and public documentation contain only fictitious examples;
- the first pull request workflow is exercised.

### Stage 3 — public portfolio release

Make a sanitized repository public only after the remote baseline is green.
Create the first public tag after validation:

```text
v0.1.0-poc
```

The public release should demonstrate:

- test strategy and evidence;
- risk-based architecture;
- zero-send safety boundary;
- auditability and data governance;
- clear roadmap toward the read-only connector MVP.

## Items that belong in Git

- application and connector source code;
- automated tests;
- CI workflows;
- Docker configuration;
- architecture and ADRs;
- QA plan and quality gates;
- threat model and security policy;
- fictitious examples and public portfolio documentation.

## Items that must remain outside Git

- `.env` files and credentials;
- WhatsApp browser profile, cookies, sessions, or QR codes;
- local SQLite databases;
- exported chats and real attachments;
- coverage and JUnit files generated locally;
- production backups and logs;
- internal reports containing private paths or operational data.

## Branch and release policy

- `main` is protected and always releasable;
- changes use short-lived branches and pull requests;
- CI must pass before merge;
- Conventional Commits and squash merge are preferred;
- tags are created only from green commits on `main`;
- no real connector execution is shown in public evidence.
