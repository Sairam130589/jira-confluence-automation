import assert from "node:assert/strict";
import { test } from "node:test";
import request from "supertest";
import { createApp } from "./app.ts";

test("liveness does not depend on PostgreSQL", async () => {
  const app = createApp({
    checkDatabase: async () => {
      throw new Error("database should not be checked for liveness");
    },
  });

  const response = await request(app).get("/api/health/live");

  assert.equal(response.status, 200);
  assert.deepEqual(response.body, { status: "alive" });
  assert.ok(response.headers["x-request-id"]);
});

test("readiness reports database failures without exposing their details", async () => {
  const app = createApp({
    checkDatabase: async () => {
      throw new Error("connection string contains sensitive data");
    },
  });

  const response = await request(app).get("/api/health/ready");

  assert.equal(response.status, 503);
  assert.equal(response.body.error.code, "DEPENDENCY_UNAVAILABLE");
  assert.match(response.body.error.message, /database is unavailable/i);
  assert.doesNotMatch(JSON.stringify(response.body), /sensitive data/i);
});

test("readiness succeeds only when the database check succeeds", async () => {
  const app = createApp({ checkDatabase: async () => undefined });

  const response = await request(app).get("/api/health/ready");

  assert.equal(response.status, 200);
  assert.deepEqual(response.body, {
    status: "ready",
    dependencies: { database: "available" },
  });
});

test("workbook template endpoint returns a non-cached .xlsx download", async () => {
  const app = createApp({ checkDatabase: async () => undefined });

  const response = await request(app).get("/api/reports/template");

  assert.equal(response.status, 200);
  assert.ok(/spreadsheetml\.sheet/.test(response.headers["content-type"] ?? ""));
  assert.ok(/attachment/.test(response.headers["content-disposition"] ?? ""));
  assert.equal(response.headers["cache-control"], "no-store");
});

test("malformed API requests return a safe error shape without stack details", async () => {
  const app = createApp({ checkDatabase: async () => undefined });

  const response = await request(app)
    .post("/api/not-configured")
    .set("Content-Type", "application/json")
    .send("{");

  assert.equal(response.status, 400);
  assert.equal(response.body.error.code, "INVALID_REQUEST");
  assert.ok(response.body.error.requestId);
  assert.doesNotMatch(response.text, /SyntaxError|stack|Unexpected token/i);
});
