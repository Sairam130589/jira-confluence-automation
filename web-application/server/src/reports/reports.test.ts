import assert from "node:assert/strict";
import { test } from "node:test";
import { getReportWindows } from "./dates.ts";
import { assessMilestone, assessProjectRag } from "./rag.ts";
import {
  createWorkbookTemplate,
  loadWorkbook,
  validateWorkbook,
} from "./workbook.ts";

test("report windows use the most recent Monday in Asia/Kolkata", () => {
  const mondayRun = getReportWindows(new Date("2027-01-04T04:00:00.000Z"));
  assert.deepEqual(mondayRun, {
    reportDate: "2027-01-04",
    accomplishments: { start: "2026-12-21", end: "2027-01-04" },
    plan: { start: "2027-01-04", end: "2027-01-18" },
  });

  const sundayRun = getReportWindows(new Date("2027-01-10T17:00:00.000Z"));
  assert.equal(sundayRun.reportDate, "2027-01-04");

  const utcSundayButLocalMonday = getReportWindows(
    new Date("2027-01-03T19:00:00.000Z"),
  );
  assert.equal(utcSundayButLocalMonday.reportDate, "2027-01-04");
});

test("milestone RAG uses 14 calendar days and unknown for missing evidence", () => {
  assert.equal(
    assessMilestone({ baselineDate: "2027-01-01", forecastDate: "2027-01-01" }),
    "Green",
  );
  assert.equal(
    assessMilestone({ baselineDate: "2027-01-01", forecastDate: "2027-01-15" }),
    "Amber",
  );
  assert.equal(
    assessMilestone({ baselineDate: "2027-01-01", forecastDate: "2027-01-16" }),
    "Red",
  );
  assert.equal(assessMilestone({ baselineDate: "2027-01-01" }), "Unknown");
});

test("project blockers take precedence and missing milestones do not infer green", () => {
  assert.equal(
    assessProjectRag({
      milestones: ["Green"],
      hasActiveBlocker: true,
      hasStakeholderAttention: false,
    }),
    "Red",
  );
  assert.equal(
    assessProjectRag({
      milestones: [],
      hasActiveBlocker: false,
      hasStakeholderAttention: false,
    }),
    "Unknown",
  );
});

test("template contains the six required sheets and validates as empty input", async () => {
  const buffer = await createWorkbookTemplate();
  const workbook = await loadWorkbook(buffer);

  assert.deepEqual(
    workbook.worksheets.map((sheet) => sheet.name),
    [
      "Milestones",
      "Accomplishments",
      "Plan",
      "Risks and Issues",
      "Blockers and Asks",
      "Decisions",
    ],
  );
  const result = await validateWorkbook(buffer);
  assert.equal(result.valid, true);
  assert.deepEqual(result.errors, []);
});

test("workbook validation identifies missing required row values and formulas", async () => {
  const template = await createWorkbookTemplate();
  const workbook = await loadWorkbook(template);
  workbook.getWorksheet("Plan")!.addRow(["Release prep", null, null, null, null]);
  workbook.getWorksheet("Milestones")!.addRow([
    "Launch",
    "2027-02-01",
    { formula: "TODAY()" },
    "In Progress",
    null,
    null,
  ]);

  const result = await validateWorkbook(
    Buffer.from(await workbook.xlsx.writeBuffer()),
  );

  assert.equal(result.valid, false);
  assert.ok(
    result.errors.some(
      (issue) => issue.sheet === "Plan" && issue.field === "Target Date",
    ),
  );
  assert.ok(
    result.errors.some(
      (issue) =>
        issue.sheet === "Milestones" &&
        issue.field === "Forecast Date" &&
        /formula/i.test(issue.message),
    ),
  );
});
