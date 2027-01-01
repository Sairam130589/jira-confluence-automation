export type Migration = {
  version: number;
  sql: string;
};

export const migrations: Migration[] = [
  {
    version: 1,
    sql: `
      CREATE TABLE app_configuration (
        id smallint PRIMARY KEY DEFAULT 1 CHECK (id = 1),
        jira_base_url text,
        project_key text,
        report_jql text,
        updated_by text NOT NULL,
        updated_at timestamptz NOT NULL DEFAULT now()
      );

      CREATE TABLE user_roles (
        subject_id text PRIMARY KEY,
        role text NOT NULL CHECK (role IN ('viewer', 'report_generator', 'administrator')),
        updated_at timestamptz NOT NULL DEFAULT now()
      );

      CREATE TABLE audit_events (
        id uuid PRIMARY KEY,
        actor_subject text,
        event_type text NOT NULL,
        request_id uuid NOT NULL,
        created_at timestamptz NOT NULL DEFAULT now()
      );

      CREATE INDEX audit_events_created_at_idx ON audit_events (created_at);
    `,
  },
];

export const latestSchemaVersion = Math.max(
  ...migrations.map((migration) => migration.version),
);
