import ExcelJS from "exceljs";

export const MAX_WORKBOOK_BYTES = 10 * 1024 * 1024;

export const workbookSchema = {
  Milestones: [
    "Name",
    "Baseline Date",
    "Forecast Date",
    "Status",
    "Commentary",
    "Owner",
  ],
  Accomplishments: [
    "Description",
    "Completed Date",
    "Related Jira Key",
    "Outcome",
  ],
  Plan: ["Description", "Target Date", "Owner", "Related Jira Key", "Dependency"],
  "Risks and Issues": [
    "Type",
    "Description",
    "Impact",
    "Owner",
    "Mitigation or Next Action",
    "Status",
    "Stakeholder Attention",
    "Needed By",
  ],
  "Blockers and Asks": [
    "Blocker",
    "Impact",
    "Help or Decision Needed",
    "Requested From",
    "Needed By",
    "Status",
  ],
  Decisions: [
    "Decision Needed or Made",
    "Context",
    "Owner",
    "Needed By",
    "Status",
  ],
} as const;

export type WorkbookSheetName = keyof typeof workbookSchema;
export type WorkbookRow = Record<string, string | undefined>;
export type ReportWorkbookData = Record<WorkbookSheetName, WorkbookRow[]>;

export type WorkbookIssue = {
  sheet?: string;
  row?: number;
  field?: string;
  message: string;
};

export type WorkbookValidation = {
  valid: boolean;
  data?: ReportWorkbookData;
  errors: WorkbookIssue[];
  warnings: WorkbookIssue[];
};

const requiredFields: Record<WorkbookSheetName, string[]> = {
  Milestones: ["Name"],
  Accomplishments: ["Description"],
  Plan: ["Description", "Target Date"],
  "Risks and Issues": ["Type", "Description", "Status"],
  "Blockers and Asks": ["Blocker", "Status"],
  Decisions: ["Decision Needed or Made", "Status"],
};

const dateFields: Partial<Record<WorkbookSheetName, string[]>> = {
  Milestones: ["Baseline Date", "Forecast Date"],
  Accomplishments: ["Completed Date"],
  Plan: ["Target Date"],
  "Risks and Issues": ["Needed By"],
  "Blockers and Asks": ["Needed By"],
  Decisions: ["Needed By"],
};

function asText(value: ExcelJS.CellValue): string | undefined {
  if (value === null || value === undefined) {
    return undefined;
  }
  if (typeof value === "object" && "formula" in value) {
    return undefined;
  }
  if (typeof value === "object" && "richText" in value) {
    const text = value.richText.map((part) => part.text).join("").trim();
    return text || undefined;
  }
  if (typeof value === "object" && "text" in value) {
    return value.text.trim() || undefined;
  }
  if (value instanceof Date) {
    return Number.isFinite(value.getTime())
      ? value.toISOString().slice(0, 10)
      : undefined;
  }

  const text = String(value).trim();
  return text || undefined;
}

function parseDateValue(value: ExcelJS.CellValue): string | undefined {
  if (value instanceof Date) {
    return Number.isFinite(value.getTime())
      ? value.toISOString().slice(0, 10)
      : undefined;
  }
  if (typeof value === "number" && value >= 1 && value < 2_958_466) {
    const excelEpoch = Date.UTC(1899, 11, 30);
    return new Date(excelEpoch + Math.round(value) * 86_400_000)
      .toISOString()
      .slice(0, 10);
  }
  if (typeof value === "string") {
    const text = value.trim();
    if (!/^\d{4}-\d{2}-\d{2}$/.test(text)) {
      return undefined;
    }
    const date = new Date(`${text}T00:00:00.000Z`);
    return Number.isFinite(date.getTime()) &&
      date.toISOString().slice(0, 10) === text
      ? text
      : undefined;
  }
  return undefined;
}

function isFormula(value: ExcelJS.CellValue): boolean {
  return (
    typeof value === "object" &&
    value !== null &&
    ("formula" in value || "sharedFormula" in value)
  );
}

function isBlankRow(row: ExcelJS.Row): boolean {
  for (let index = 1; index <= row.cellCount; index += 1) {
    const value = row.getCell(index).value;
    if (value === null || value === undefined) {
      continue;
    }
    if (typeof value === "string" && value.trim() === "") {
      continue;
    }
    if (
      typeof value === "object" &&
      "richText" in value &&
      value.richText.every((part) => part.text.trim() === "")
    ) {
      continue;
    }
    return false;
  }
  return true;
}

export async function createWorkbookTemplate(): Promise<Buffer> {
  const workbook = new ExcelJS.Workbook();
  workbook.creator = "Jira Delivery Insights";
  workbook.subject = "Stakeholder report inputs";

  for (const [sheetName, headers] of Object.entries(workbookSchema)) {
    const sheet = workbook.addWorksheet(sheetName);
    sheet.addRow([...headers]);
    sheet.getRow(1).font = { bold: true };
    sheet.views = [{ state: "frozen", ySplit: 1 }];
    sheet.columns = headers.map((header) => ({
      header,
      key: header,
      width: Math.max(18, Math.min(34, header.length + 4)),
    }));
  }

  return Buffer.from(await workbook.xlsx.writeBuffer());
}

export async function loadWorkbook(buffer: Uint8Array): Promise<ExcelJS.Workbook> {
  const workbook = new ExcelJS.Workbook();
  // ExcelJS 4.4 accepts Node buffers at runtime but its declaration models them as ArrayBuffer.
  const excelBuffer = Buffer.from(buffer) as unknown as Parameters<
    typeof workbook.xlsx.load
  >[0];
  await workbook.xlsx.load(excelBuffer);
  return workbook;
}

export async function validateWorkbook(
  buffer: Uint8Array,
): Promise<WorkbookValidation> {
  const errors: WorkbookIssue[] = [];
  const warnings: WorkbookIssue[] = [];

  if (buffer.length === 0) {
    return {
      valid: false,
      errors: [{ message: "The uploaded workbook is empty." }],
      warnings,
    };
  }
  if (buffer.length > MAX_WORKBOOK_BYTES) {
    return {
      valid: false,
      errors: [{ message: "The workbook exceeds the 10 MB upload limit." }],
      warnings,
    };
  }
  if (buffer[0] !== 0x50 || buffer[1] !== 0x4b) {
    return {
      valid: false,
      errors: [{ message: "The upload is not a valid .xlsx workbook." }],
      warnings,
    };
  }

  const archiveNames = Buffer.from(buffer).toString("latin1").toLowerCase();
  if (
    archiveNames.includes("xl/externallinks/") ||
    archiveNames.includes("vbaproject.bin")
  ) {
    return {
      valid: false,
      errors: [
        {
          message:
            "Workbooks containing external links or embedded macros are not supported.",
        },
      ],
      warnings,
    };
  }

  let workbook: ExcelJS.Workbook;
  try {
    workbook = await loadWorkbook(buffer);
  } catch {
    return {
      valid: false,
      errors: [{ message: "The workbook is unreadable or malformed." }],
      warnings,
    };
  }

  const data = {} as ReportWorkbookData;
  const expectedSheets = Object.keys(workbookSchema);
  for (const worksheet of workbook.worksheets) {
    if (!expectedSheets.includes(worksheet.name)) {
      warnings.push({
        sheet: worksheet.name,
        message: "This extra worksheet will not be imported.",
      });
    }
  }

  for (const sheetName of expectedSheets as WorkbookSheetName[]) {
    const headers = workbookSchema[sheetName];
    const worksheet = workbook.getWorksheet(sheetName);
    if (!worksheet) {
      errors.push({
        sheet: sheetName,
        message: "Required worksheet is missing.",
      });
      data[sheetName] = [];
      continue;
    }

    const headerRow = worksheet.getRow(1);
    const headerIndexes = new Map<string, number>();
    for (let column = 1; column <= headerRow.cellCount; column += 1) {
      const cell = headerRow.getCell(column);
      if (isFormula(cell.value)) {
        errors.push({
          sheet: sheetName,
          row: 1,
          message: "Formula headers are not supported.",
        });
        continue;
      }
      const header = asText(cell.value);
      if (!header) {
        continue;
      }
      if (headerIndexes.has(header)) {
        errors.push({
          sheet: sheetName,
          row: 1,
          field: header,
          message: "Duplicate column header.",
        });
        continue;
      }
      headerIndexes.set(header, column);
      if (!(headers as readonly string[]).includes(header)) {
        warnings.push({
          sheet: sheetName,
          row: 1,
          field: header,
          message: "This extra column will not be imported.",
        });
      }
    }

    for (const header of headers) {
      if (!headerIndexes.has(header)) {
        errors.push({
          sheet: sheetName,
          row: 1,
          field: header,
          message: "Required column is missing.",
        });
      }
    }

    const rows: WorkbookRow[] = [];
    for (let rowNumber = 2; rowNumber <= worksheet.rowCount; rowNumber += 1) {
      const row = worksheet.getRow(rowNumber);
      if (isBlankRow(row)) {
        continue;
      }

      const normalized: WorkbookRow = {};
      for (const header of headers) {
        const column = headerIndexes.get(header);
        if (column === undefined) {
          continue;
        }

        const cell = row.getCell(column);
        if (isFormula(cell.value)) {
          errors.push({
            sheet: sheetName,
            row: rowNumber,
            field: header,
            message: "Formula values are not supported.",
          });
          continue;
        }

        const value = (dateFields[sheetName] ?? []).includes(header)
          ? parseDateValue(cell.value)
          : asText(cell.value);
        normalized[header] = value;

        if (
          value === undefined &&
          requiredFields[sheetName].includes(header)
        ) {
          errors.push({
            sheet: sheetName,
            row: rowNumber,
            field: header,
            message: "A value is required.",
          });
        } else if (
          cell.value !== null &&
          cell.value !== undefined &&
          value === undefined &&
          (dateFields[sheetName] ?? []).includes(header)
        ) {
          errors.push({
            sheet: sheetName,
            row: rowNumber,
            field: header,
            message: "A valid calendar date is required.",
          });
        }

        if (
          value &&
          sheetName === "Risks and Issues" &&
          header === "Type" &&
          !["risk", "issue"].includes(value.toLowerCase())
        ) {
          errors.push({
            sheet: sheetName,
            row: rowNumber,
            field: header,
            message: "Value must be Risk or Issue.",
          });
        }
        if (
          value &&
          sheetName === "Risks and Issues" &&
          header === "Stakeholder Attention" &&
          !["yes", "no"].includes(value.toLowerCase())
        ) {
          errors.push({
            sheet: sheetName,
            row: rowNumber,
            field: header,
            message: "Value must be Yes or No.",
          });
        }
      }
      rows.push(normalized);
    }
    data[sheetName] = rows;
  }

  if (errors.length > 0) {
    return { valid: false, errors, warnings };
  }
  return { valid: true, data, errors, warnings };
}
