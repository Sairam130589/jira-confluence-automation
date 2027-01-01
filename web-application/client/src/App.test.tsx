import { afterEach, describe, expect, it, vi } from "vitest";
import { cleanup, render, screen } from "@testing-library/react";
import App from "./App";

afterEach(() => {
  cleanup();
  vi.restoreAllMocks();
});

describe("application status", () => {
  it("shows readiness only after the API and database respond", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue({
        ok: true,
        json: async () => ({ status: "ready" }),
      }),
    );

    render(<App />);

    expect(await screen.findByRole("status")).toHaveTextContent("Ready");
    expect(screen.getByText(/sign-in and Jira integration/i)).toBeVisible();
  });

  it("shows an explicit unavailable state when readiness fails", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue({
        ok: false,
        json: async () => ({
          error: { message: "The database is unavailable. Try again." },
        }),
      }),
    );

    render(<App />);

    expect(await screen.findByRole("status")).toHaveTextContent("Unavailable");
    expect(
      screen.getByText("The database is unavailable. Try again."),
    ).toBeVisible();
  });
});
