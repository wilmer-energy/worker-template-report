import json
import re
from pathlib import Path

from openpyxl import Workbook

from excel_mapper.worker_row import map_employer_to_rows
from execute_queries import EmployerReport

OUTPUT_DIR = Path("output")
OUTPUT_EXCEL_DIR = Path("excel_reports")
OUTPUT_EXCEL_DIR.mkdir(exist_ok=True)

HEADERS = [
    "Company Name",
    "First Name",
    "Middle Name or Initial",
    "Last Name",
    "Date of Birth",
    "SSN | EIN",
    "Home Address Line 1",
    "Home Address Line 2 (Apt/Unit #)",
    "City",
    "State",
    "Zip Code",
    "Hire Date",
    "Gender",
    "Filing Status",
    "Multiple Jobs",
    "Line 3 Dependents $Amount",
    "Line 4a Other Income $Amount",
    "Line 4b Deductions $Amount",
    "Line 4c Extra Withholding $Amount",
    "State Filing Status",
    "Line 1a Regular Allowances",
    "Line 1b Additional Allowances",
    "Line 1c Total Allowances",
    "Line 2 Additional Withholding $Amount",
    "Direct Deposit or Paper Check",
    "Routing & Transit # (must be 9 digits)",
    "Account #",
    "Checking or Savings",
    "Pay Type",
    "Hourly Rate",
    "Salary (Amount Per Pay Period)",
    "Salary Period",
    "Pay Frequency",
    "Note"
]


def load_report(path: Path):
    with path.open("r", encoding="utf-8") as f:
        data = json.load(f)

    for employer in data:
        yield EmployerReport.model_validate(employer)


def sanitize_filename(name: str) -> str:
    """Elimina caracteres inválidos para nombres de archivo."""
    return re.sub(r'[<>:"/\\|?*]', "_", name)


def create_workbook():
    workbook = Workbook()
    sheet = workbook.active

    if sheet is None:
        raise RuntimeError("No active worksheet found.")

    sheet.title = "Employees"
    sheet.append(HEADERS)

    return workbook, sheet


def create_excel():
    json_files = sorted(OUTPUT_DIR.glob("report_*.json"))

    if not json_files:
        print("No se encontraron archivos JSON.")
        return

    for json_file in json_files:
        print(f"Procesando {json_file.name}")

        for employer_report in load_report(json_file):
            workbook, sheet = create_workbook()

            rows = map_employer_to_rows(employer_report)

            for row in rows:
                sheet.append(list(row.values()))

            company_name = sanitize_filename(
                employer_report.employer.businessName)
            company_id = sanitize_filename(employer_report.employer.id)
            output_file = OUTPUT_EXCEL_DIR / \
                f"{company_name}-{company_id}.xlsx"

            workbook.save(output_file)

            print(f"Generado: {output_file}")


create_excel()
