# Deployment and Operations

## 1. Current deployment state

There is no production backend deployment yet. The repository currently contains a development FastAPI backend and a GitHub Actions test workflow. Supabase project provisioning, migrations, hosting, domains, and production secrets have not been configured as part of this project.

## 2. Development run

From the repository root:

```bash
cd backend
python -m venv .venv
# Activate the virtual environment for your shell.
python -m pip install -e ".[dev]"
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

Open `/health` and `/docs` on the local server. Do not expose the development server directly to the public internet.

## 3. Production prerequisites

- [ ] Choose and provision backend hosting.
- [ ] Configure HTTPS and a stable API domain.
- [ ] Provision Supabase project and define ownership/access.
- [ ] Review and approve SQL schema, constraints, indexes, and RLS policies.
- [ ] Create and test versioned database migrations.
- [ ] Configure production secrets outside Git.
- [ ] Implement JWT verification and authorization.
- [ ] Replace in-memory storage with a durable transactional repository.
- [ ] Configure WebSocket support and connection limits.
- [ ] Configure logs, metrics, error reporting, and alerting.
- [ ] Configure automated backups and verify restoration.
- [ ] Perform load, security, and failure-recovery tests.
- [ ] Publish privacy policy, terms, and account/data deletion process.

## 4. Release sequence

1. Run the complete CI suite.
2. Review migration changes and take a backup before applying them.
3. Deploy backend to a staging environment.
4. Run smoke tests for health, authentication, game creation, move submission, reconnect, and finalization.
5. Verify logs and database consistency.
6. Promote the tested build to production.
7. Monitor errors, latency, WebSocket disconnects, and database health.
8. Keep a rollback plan for both application and schema changes.

## 5. Secrets policy

Use the hosting provider's secret manager or GitHub Actions environment secrets where appropriate. Never put actual values in this document, README, source code, issue comments, or client applications. `.env.example` must contain placeholders only.

## 6. Recovery

Before public release, document:
- Backup frequency and retention.
- Point-in-time recovery availability.
- Restore owner and tested restore steps.
- Recovery point objective (RPO) and recovery time objective (RTO).
- Procedure for revoking/rotating compromised credentials.
