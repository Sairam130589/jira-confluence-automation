import "../config/environment.ts";
import { pool } from "./pool.ts";
import { migrations } from "./migrations.ts";

async function migrate(): Promise<void> {
  const client = await pool.connect();

  try {
    await client.query(`
      CREATE TABLE IF NOT EXISTS schema_migrations (
        version integer PRIMARY KEY,
        applied_at timestamptz NOT NULL DEFAULT now()
      )
    `);

    for (const migration of migrations) {
      await client.query("BEGIN");

      try {
        const result = await client.query<{ version: number }>(
          "SELECT version FROM schema_migrations WHERE version = $1",
          [migration.version],
        );

        if (result.rowCount === 0) {
          await client.query(migration.sql);
          await client.query("INSERT INTO schema_migrations (version) VALUES ($1)", [
            migration.version,
          ]);
        }

        await client.query("COMMIT");
      } catch (error) {
        await client.query("ROLLBACK");
        throw error;
      }
    }

    console.info(JSON.stringify({ event: "database_migrations_complete" }));
  } finally {
    client.release();
    await pool.end();
  }
}

migrate().catch((error: unknown) => {
  console.error(
    JSON.stringify({
      event: "database_migrations_failed",
      errorType: error instanceof Error ? error.name : "UnknownError",
    }),
  );
  process.exitCode = 1;
});
