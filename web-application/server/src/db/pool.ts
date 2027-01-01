import "../config/environment.ts";
import { Pool } from "pg";

export const pool = new Pool({
  connectionString: process.env.DATABASE_URL,
  connectionTimeoutMillis: 3_000,
  idleTimeoutMillis: 30_000,
  max: 10,
});
