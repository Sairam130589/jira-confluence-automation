export type Rag = "Green" | "Amber" | "Red" | "Unknown";

export type MilestoneEvidence = {
  baselineDate?: string;
  forecastDate?: string;
};

export type ProjectRagEvidence = {
  milestones: Rag[];
  hasActiveBlocker: boolean;
  hasStakeholderAttention: boolean;
};

function parseDate(value: string | undefined): number | undefined {
  if (!value || !/^\d{4}-\d{2}-\d{2}$/.test(value)) {
    return undefined;
  }

  const parsed = Date.parse(`${value}T00:00:00.000Z`);
  if (!Number.isFinite(parsed) || new Date(parsed).toISOString().slice(0, 10) !== value) {
    return undefined;
  }
  return parsed;
}

export function assessMilestone(evidence: MilestoneEvidence): Rag {
  const baseline = parseDate(evidence.baselineDate);
  const forecast = parseDate(evidence.forecastDate);
  if (baseline === undefined || forecast === undefined) {
    return "Unknown";
  }

  const slipDays = Math.floor((forecast - baseline) / 86_400_000);
  if (slipDays <= 0) {
    return "Green";
  }
  if (slipDays <= 14) {
    return "Amber";
  }
  return "Red";
}

export function assessProjectRag(evidence: ProjectRagEvidence): Rag {
  if (evidence.hasActiveBlocker) {
    return "Red";
  }
  if (evidence.milestones.includes("Red")) {
    return "Red";
  }
  if (evidence.hasStakeholderAttention || evidence.milestones.includes("Amber")) {
    return "Amber";
  }
  if (
    evidence.milestones.length === 0 ||
    evidence.milestones.includes("Unknown")
  ) {
    return "Unknown";
  }
  return "Green";
}
