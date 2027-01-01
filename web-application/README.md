# Jira Delivery Insights

## Local development

Requirements: Node.js 22.18 or later, npm, and Docker Compose.

1. From this directory, install dependencies:

   ```powershell
   npm install
   ```

2. Create a local environment file and start PostgreSQL 18:

   ```powershell
   Copy-Item .env.example .env
   docker compose up -d db
   ```

   The example values are for local development only. Do not use them for a
   deployed environment.

3. Apply database migrations and start the client and API:

   ```powershell
   npm run db:migrate
   npm run dev
   ```

   The client is available at `http://localhost:5173`. The API listens at
   `http://127.0.0.1:3001` and is proxied by Vite for `/api` requests.

4. Verify service health:

   - `GET /api/health/live` reports whether the API process is running.
   - `GET /api/health/ready` checks PostgreSQL and returns an explicit
     unavailable response if the database cannot be reached.

## Quality checks

Run these from this directory:

```powershell
npm run typecheck
npm run lint
npm test
npm run build
```

The current client is a setup/status shell. SSO and Jira access must be
implemented and configured before it can display delivery data; it does not
use sample or shared-account Jira data.
