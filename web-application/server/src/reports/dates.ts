const REPORT_TIME_ZONE = "Asia/Kolkata";
const DAY_MILLISECONDS = 24 * 60 * 60 * 1_000;

export type ReportWindows = {
  reportDate: string;
  accomplishments: { start: string; end: string };
  plan: { start: string; end: string };
};

function localDateParts(date: Date): { year: number; month: number; day: number } {
  if (!Number.isFinite(date.getTime())) {
    throw new TypeError("The report run date must be valid.");
  }

  const parts = new Intl.DateTimeFormat("en-US", {
    timeZone: REPORT_TIME_ZONE,
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
  }).formatToParts(date);
  const values = Object.fromEntries(parts.map((part) => [part.type, part.value]));

  return {
    year: Number(values.year),
    month: Number(values.month),
    day: Number(values.day),
  };
}

function asIsoDate(date: Date): string {
  return date.toISOString().slice(0, 10);
}

function shiftDate(date: string, dayOffset: number): string {
  if (!isIsoDate(date)) {
    throw new TypeError("A calendar date must use the YYYY-MM-DD format.");
  }

  const match = /^(\d{4})-(\d{2})-(\d{2})$/.exec(date);
  if (!match) {
    throw new TypeError("A calendar date must use the YYYY-MM-DD format.");
  }
  const year = Number(match[1]);
  const month = Number(match[2]);
  const day = Number(match[3]);
  return asIsoDate(new Date(Date.UTC(year, month - 1, day + dayOffset)));
}

function isIsoDate(value: string): boolean {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(value)) {
    return false;
  }

  const date = new Date(`${value}T00:00:00.000Z`);
  return Number.isFinite(date.getTime()) && asIsoDate(date) === value;
}

export function getReportWindows(runDate: Date): ReportWindows {
  const { year, month, day } = localDateParts(runDate);
  const localToday = new Date(Date.UTC(year, month - 1, day));
  const daysSinceMonday = (localToday.getUTCDay() + 6) % 7;
  const reportDate = asIsoDate(
    new Date(localToday.getTime() - daysSinceMonday * DAY_MILLISECONDS),
  );

  return {
    reportDate,
    accomplishments: {
      start: shiftDate(reportDate, -14),
      end: reportDate,
    },
    plan: {
      start: reportDate,
      end: shiftDate(reportDate, 14),
    },
  };
}
