import "dotenv/config";
import { app } from "./app.ts";
import { pool } from "./db/pool.ts";

const portValue = Number(process.env.API_PORT ?? 3001);
const host = process.env.API_HOST ?? "127.0.0.1";

if (!Number.isInteger(portValue) || portValue < 1 || portValue > 65_535) {
  throw new Error("API_PORT must be an integer between 1 and 65535.");
}

const server = app.listen(portValue, host, () => {
  console.info(JSON.stringify({ event: "api_listening", host, port: portValue }));
});

let isShuttingDown = false;

async function shutdown(signal: string): Promise<void> {
  if (isShuttingDown) {
    return;
  }
  isShuttingDown = true;

  console.info(JSON.stringify({ event: "api_shutdown_started", signal }));
  server.close(async (error) => {
    if (error) {
      console.error(
        JSON.stringify({ event: "api_shutdown_failed", errorType: error.name }),
      );
      process.exitCode = 1;
    }

    await pool.end();
  });
}

process.once("SIGINT", () => void shutdown("SIGINT"));
process.once("SIGTERM", () => void shutdown("SIGTERM"));
