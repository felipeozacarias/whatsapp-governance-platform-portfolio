# Quality gates

## Pull request gates

A pull request may merge only when:

- lint passes;
- strict type checking passes;
- the security scan has no unaccepted high-severity finding;
- automated tests pass;
- total coverage remains at or above 70%;
- critical approval, authorization, and idempotency paths remain covered;
- documentation is updated when behavior changes;
- no real or sensitive data is present.

## Release blockers

The following block a release:

- any route capable of sending without individual approval;
- failing critical tests;
- exposed secret or WhatsApp session material;
- silent synchronization conflict or duplicate message import;
- unverified database backup or restore when production data is involved;
- high or critical vulnerability without documented acceptance;
- real data in portfolio artifacts.

## Evidence

GitHub Actions uploads JUnit and coverage XML as short-retention workflow
artifacts. Generated reports are evidence, not source, and are not committed.
