# Release checklist

## Before merge

- [ ] Scope and acceptance criteria are clear
- [ ] Tests cover happy paths, failures, authorization, and idempotency
- [ ] Documentation and ADRs are current
- [ ] No real data, credentials, sessions, or local databases
- [ ] CI is green

## Before tag

- [ ] `main` is green and protected
- [ ] Changelog is updated
- [ ] Version is consistent
- [ ] Security review is complete
- [ ] Rollback path is documented
- [ ] Portfolio evidence is sanitized

## Before public visibility

- [ ] Repository history has been scanned for secrets
- [ ] Issues and pull requests contain no private information
- [ ] README represents implemented behavior accurately
- [ ] License and security policy are present
- [ ] Real operational repository remains private or separate
