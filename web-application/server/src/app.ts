import { randomUUID } from "node:crypto";
import express, {
  type ErrorRequestHandler,
  type Request,
  type Response,
} from "express";
import { rateLimit } from "express-rate-limit";
import helmet from "helmet";
import { pool } from "./db/pool.ts";
import { latestSchemaVersion } from "./db/migrations.ts";
import { createWorkbookTemplate } from "./reports/workbook.ts";

type AppDependencies = {
  checkDatabase: () => Promise<void>;
};

function writeError(
  response: Response,
  status: number,
  code: string,
  message: string,
  requestId: string,
): void {
  response.status(status).json({
    error: { code, message, requestId },
  });
}

function getRequestId(request: Request): string {
  return request.requestId;
}

declare module "express-serve-static-core" {
  interface Request {
    requestId: string;
  }
}

export function createApp(
  dependencies: AppDependencies = {
    checkDatabase: async () => {
      const result = await pool.query<{ version: number | null }>(
        "SELECT max(version) AS version FROM schema_migrations",
      );
      if (Number(result.rows[0]?.version ?? 0) < latestSchemaVersion) {
        throw new Error("Database migrations are incomplete.");
      }
    },
  },
): express.Express {
  const app = express();

  app.disable("x-powered-by");
  app.use(helmet());
  app.use((request, response, next) => {
    request.requestId = randomUUID();
    response.setHeader("X-Request-Id", request.requestId);
    response.on("finish", () => {
      console.info(
        JSON.stringify({
          event: "http_request",
          requestId: request.requestId,
          method: request.method,
          status: response.statusCode,
        }),
      );
    });
    next();
  });
  app.use(express.json({ limit: "100kb" }));
  app.use(
    "/api",
    rateLimit({
      windowMs: 60_000,
      limit: 120,
      standardHeaders: true,
      legacyHeaders: false,
    }),
  );

  app.get("/api/health/live", (_request, response) => {
    response.json({ status: "alive" });
  });

  app.get("/api/health/ready", async (request, response) => {
    try {
      await dependencies.checkDatabase();
      response.json({
        status: "ready",
        dependencies: { database: "available" },
      });
    } catch (error) {
      console.error(
        JSON.stringify({
          event: "readiness_check_failed",
          requestId: getRequestId(request),
          errorType: error instanceof Error ? error.name : "UnknownError",
        }),
      );
      writeError(
        response,
        503,
        "DEPENDENCY_UNAVAILABLE",
        "The database is unavailable or not initialized. Check the service and apply migrations.",
        getRequestId(request),
      );
    }
  });

  app.get("/api/reports/template", async (_request, response) => {
    const template = await createWorkbookTemplate();
    response.setHeader(
      "Content-Type",
      "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    );
    response.setHeader(
      "Content-Disposition",
      'attachment; filename="delivery-insights-template.xlsx"',
    );
    response.setHeader("Cache-Control", "no-store");
    response.send(template);
  });

  app.use("/api", (_request, response) => {
    writeError(
      response,
      404,
      "NOT_FOUND",
      "The requested API operation does not exist.",
      response.getHeader("X-Request-Id")?.toString() ?? "unknown",
    );
  });

  const errorHandler: ErrorRequestHandler = (error, request, response, next) => {
    if (response.headersSent) {
      next(error);
      return;
    }

    const status =
      typeof error === "object" &&
      error !== null &&
      "status" in error &&
      typeof error.status === "number" &&
      error.status >= 400 &&
      error.status < 500
        ? error.status
        : 500;
    const isClientError = status < 500;
    const code = isClientError ? "INVALID_REQUEST" : "INTERNAL_ERROR";
    const message = isClientError
      ? "The request is invalid or exceeds the allowed size."
      : "The server could not complete the request.";

    console.error(
      JSON.stringify({
        event: "http_request_failed",
        requestId: getRequestId(request),
        status,
        errorType: error instanceof Error ? error.name : "UnknownError",
      }),
    );
    writeError(response, status, code, message, getRequestId(request));
  };

  app.use(errorHandler);
  return app;
}

export const app = createApp();
