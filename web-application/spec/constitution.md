# Project Constitution

## Core Principles

### I. Specification-First, Traceable Changes

Define user needs, expected behavior, and acceptance criteria before implementation. Keep each change traceable to an approved requirement, and update the relevant specification when implementation work uncovers a gap or a changed expectation. Do not invent Jira or Confluence workflows that are not specified.

### II. Secure, Least-Privilege Integrations

Treat Jira and Confluence data and credentials as sensitive. Use only the access required for the specified operation, keep credentials on the server and out of source control, client bundles, logs, and user-facing errors, and validate all external input. Never perform an externally visible or destructive action unless it is explicitly requested and authorized by the feature specification.

### III. Reliable Data and Explicit Failures

Preserve data integrity across API and database operations. Use transactions where a multi-step database change must be atomic, and make retries safe for operations that may have side effects. Distinguish missing, unavailable, and empty data; report integration, validation, and persistence failures clearly rather than silently dropping data or presenting success-shaped fallbacks.

### IV. Clear Responsibilities and Maintainable Design

Keep presentation in the React client, HTTP routing and request/response handling in the Express server, and durable relational data in PostgreSQL. Keep Jira/Confluence integration logic and persistence concerns out of UI components and route handlers where practical. Prefer small, cohesive changes and established project patterns over unnecessary abstractions.

### V. Verified Quality and Accessible UX

Add focused automated tests for changed behavior, including relevant failure paths. Verify changes with the narrowest applicable test, lint, or build command. User-facing flows must provide clear loading, empty, success, and error states and follow accessible interaction and semantic markup practices.

## Technology Standards

- Frontend: React 18 with Vite.
- Backend: Node.js with Express.
- Database: PostgreSQL 18, run via Docker for local development and other environments as specified by deployment requirements.
- Preserve these technology choices unless an approved specification and constitution amendment explicitly changes them.
- Keep configuration environment-specific. Do not commit secrets or environment-specific credentials.

## Development Workflow and Quality Gates

1. Confirm the feature specification and acceptance criteria before implementation.
2. Plan changes across client, server, and database boundaries; include migrations when schema changes are needed.
3. Implement in small, reviewable steps and cover the intended behavior and important error cases with tests.
4. Run the relevant tests and applicable lint/build checks; resolve failures caused by the change before completion.
5. Review the final behavior against the specification, security principles, and data-integrity requirements.

## Governance

This constitution applies to all features and implementation plans for the web application. If a feature specification conflicts with it, surface the conflict and resolve it through an explicit constitution or specification amendment; do not silently bypass a principle. Amendments must update this file and include a version/date change. Feature-specific details may add constraints but may not weaken these principles without an approved amendment.

**Version:** 1.0.0  
**Ratified:** 2027-01-01  
**Last amended:** 2027-01-01
