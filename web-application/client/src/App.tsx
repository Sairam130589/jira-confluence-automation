import { useEffect, useState } from "react";

type ServiceState =
  | { kind: "loading" }
  | { kind: "ready" }
  | { kind: "unavailable"; message: string };

async function loadReadiness(signal: AbortSignal): Promise<void> {
  const response = await fetch("/api/health/ready", { signal });
  if (!response.ok) {
    const result: unknown = await response.json();
    const message =
      typeof result === "object" &&
      result !== null &&
      "error" in result &&
      typeof result.error === "object" &&
      result.error !== null &&
      "message" in result.error &&
      typeof result.error.message === "string"
        ? result.error.message
        : "The API is not ready. Check its configuration and try again.";
    throw new Error(message);
  }
}

export default function App() {
  const [serviceState, setServiceState] = useState<ServiceState>({
    kind: "loading",
  });

  useEffect(() => {
    const controller = new AbortController();
    loadReadiness(controller.signal)
      .then(() => setServiceState({ kind: "ready" }))
      .catch((error: unknown) => {
        if (controller.signal.aborted) {
          return;
        }
        setServiceState({
          kind: "unavailable",
          message:
            error instanceof Error
              ? error.message
              : "The API could not be reached. Check the service and retry.",
        });
      });

    return () => controller.abort();
  }, []);

  return (
    <main className="app-shell">
      <header className="topbar">
        <a className="brand" href="/" aria-label="Jira Delivery Insights home">
          <span className="brand-mark" aria-hidden="true">
            J
          </span>
          <span>Delivery Insights</span>
        </a>
        <span className="environment-label">Internal workspace</span>
      </header>

      <section className="hero" aria-labelledby="page-title">
        <p className="eyebrow">Jira delivery workspace</p>
        <h1 id="page-title">Delivery, at a glance.</h1>
        <p className="hero-copy">
          Sprint progress and stakeholder reporting in one place, using the
          access and data you are authorized to see.
        </p>
      </section>

      <section className="status-panel" aria-labelledby="service-status-title">
        <div className="status-heading">
          <div>
            <p className="eyebrow">Service status</p>
            <h2 id="service-status-title">Application foundation</h2>
          </div>
          <span
            className={`status-pill status-${serviceState.kind}`}
            role="status"
          >
            {serviceState.kind === "loading"
              ? "Checking"
              : serviceState.kind === "ready"
                ? "Ready"
                : "Unavailable"}
          </span>
        </div>
        {serviceState.kind === "loading" && (
          <p>Checking API and database readiness…</p>
        )}
        {serviceState.kind === "ready" && (
          <p>
            The API and database are responding. Sign-in and Jira integration
            must be configured before delivery data can be displayed.
          </p>
        )}
        {serviceState.kind === "unavailable" && (
          <p className="error-message">{serviceState.message}</p>
        )}
      </section>

      <section className="capability-grid" aria-label="Planned capabilities">
        <article className="capability-card">
          <div className="card-icon" aria-hidden="true">
            01
          </div>
          <p className="eyebrow">Sprint dashboard</p>
          <h2>See the sprint clearly</h2>
          <p>
            Review issue status and estimates for a permitted board and sprint.
            History-based metrics will be shown only when Jira provides them.
          </p>
          <span className="card-state">Integration setup required</span>
        </article>
        <article className="capability-card">
          <div className="card-icon" aria-hidden="true">
            02
          </div>
          <p className="eyebrow">Stakeholder report</p>
          <h2>Prepare the weekly update</h2>
          <p>
            Validate a project workbook and generate a transient PowerPoint
            download for review.
          </p>
          <a className="template-link" href="/api/reports/template">
            Download workbook template
          </a>
          <span className="card-state">Integration setup required</span>
        </article>
      </section>

      <footer className="page-footer">
        Jira content is never shown from sample data or another user’s session.
      </footer>
    </main>
  );
}
