from typing import Any
from taxes import TaxesSetupByJurisdiction
from get_report_data import EmployerReport, WorkerReport
from pay_policies import Contract, PayPolicy, Frequency, WorkerPayGroup, PayGroupFrequency, Typename, Employer
from typing import Literal
from pydantic import BaseModel, Field
from bank_account import AccountType


def map_employer_to_rows(
    employer_report: EmployerReport,
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []

    employer = employer_report.employer
    for worker_report in employer_report.workers:
        rows.append(
            map_worker_to_row(
                employer,
                worker_report
            )
        )

    return rows


def map_pay_group(worker_pay_groups: list[WorkerPayGroup] | None, worker_id: str) -> str | None:
    if not worker_pay_groups:
        return None

    # Buscamos el predeterminado. Si no hay, nos quedamos con None
    selected_group = None
    for group in worker_pay_groups:
        if any(worker.id == worker_id for worker in group.workers):
            selected_group = group
            break

    selected_group = next(
        (group for group in worker_pay_groups if group.isDefaultWorkerPayGroup),
        None
    )

    if selected_group is None:
        selected_group = worker_pay_groups[0]

    if selected_group.paySchedule is None:
        return None

    frequency_value = selected_group.paySchedule.definition.frequency

    frequency_map: dict[PayGroupFrequency, str] = {
        PayGroupFrequency.MONTHLY: "Monthly",
        PayGroupFrequency.SEMIMONTHLY: "Semi-Monthly",
        PayGroupFrequency.BIWEEKLY: "Bi-Weekly",
        PayGroupFrequency.WEEKLY: "Weekly",
    }

    return frequency_map.get(frequency_value)


def map_worker_to_row(
    employer: Employer,
    worker_report: WorkerReport
) -> dict[str, Any]:
    company_name = employer.businessName
    worker = worker_report.worker

    personal_information = worker.personalInformation

    address = (
        personal_information.homeAddress.address
        if personal_information.homeAddress
        else None
    )

    # SSN
    ssn = None

    if worker_report.ssn:
        identifiers = (
            worker_report.ssn
            .data
            .worker
            .personalInformation
            .governmentIdentifiers
        )

        identifier = next(
            (identifier for identifier in identifiers if (identifier.unmasked is not None)), None)
        if identifier:
            ssn = identifier.unmasked

    # Payment method
    payment_method = None

    if worker.defaultPaymentDistributionRules:
        payment_method = (
            worker
            .defaultPaymentDistributionRules[0]
            .paymentMethod
            .method
            .value
        )

    # Bank account
    routing_number = None
    account_number = None
    account_type = None

    if worker_report.bank_account:
        details = (
            worker_report
            .bank_account
            .data
            .bankAccount
            .details
        )

        routing_number = details.routingNumber.number
        account_number = details.accountNumber
        if details.accountType == AccountType.SAVINGS:
            account_type = "Savings"
        if details.accountType == AccountType.CHECKING:
            account_type = "Checking"

    # Pay policy
    compensation = map_worker_compensation(worker.payPolicies)

    pay_type = compensation.pay_type
    hourly_rate = compensation.hourly_rate
    salary_amount = compensation.salary
    pay_frequency = compensation.pay_frequency

    # Taxes
    federal_filing_status = None
    multiple_jobs = None

    line_3_dependents = None
    line_4a_other_income = None
    line_4b_deductions = None
    line_4c_extra_withholding = None

    state_filing_status = None

    line_1a_regular_allowances = None
    line_1b_additional_allowances = None
    line_1c_total_allowances = None
    line_2_additional_withholding = None

    jurisdictions = (
        worker_report
        .taxes
        .data
        .worker
        .taxesSetupByJurisdiction
    )

    federal = get_federal_jurisdiction(jurisdictions)
    state = get_state_jurisdiction(jurisdictions)

    #
    # Federal
    #

    if federal:

        if federal.filingStatus:
            federal_filing_status = federal.filingStatus.value

        if federal.multipleJobsDeclaration:
            multiple_jobs = federal.multipleJobsDeclaration.value

        line_3_dependents = get_tax_allowance(
            federal,
            "Dependents total",
        )

        line_4a_other_income = get_additional_income(
            federal,
            "Other income (not from jobs)",
        )

        line_4b_deductions = get_tax_allowance(
            federal,
            "Deductions",
        )

        line_4c_extra_withholding = get_additional_withholding(
            federal,
            "Extra withholding",
        )

    #
    # State
    #

    if state:

        if state.filingStatus:
            state_filing_status = state.filingStatus.value

        line_1a_regular_allowances = get_tax_allowance(
            state,
            "Regular allowances",
        )

        line_1b_additional_allowances = get_tax_allowance(
            state,
            "Additional allowances",
        )

        if (
            line_1a_regular_allowances is not None
            and line_1b_additional_allowances is not None
        ):
            line_1c_total_allowances = str(
                int(float(line_1a_regular_allowances))
                + int(float(line_1b_additional_allowances))
            )

        line_2_additional_withholding = get_additional_withholding(
            state,
            "Additional withholding",
        )

    return {
        "Company Name": company_name,

        "First Name": worker.firstName,
        "Middle Name or Initial": worker.middleName,
        "Last Name": worker.lastName,

        "Date of Birth": worker.personalInformation.dateOfBirth,

        "SSN | EIN": ssn,

        "Home Address Line 1": (
            address.addressLine1
            if address
            else None
        ),

        "Home Address Line 2 (Apt/Unit #)": (
            address.addressLine2
            if address
            else None
        ),

        "City": (
            address.locality
            if address
            else None
        ),

        "State": (
            address.administrativeArea.upper()
            if address
            else None
        ),

        "Zip Code": (
            address.postalCode
            if address
            else None
        ),

        "Hire Date": get_contract_hire_date(worker.contracts),

        "Gender": worker.personalInformation.gender.name if (worker.personalInformation.gender) else None,

        "Filing Status": map_filling_status(federal_filing_status),

        "Multiple Jobs": map_multiple_jobs(multiple_jobs),

        "Line 3 Dependents $Amount": line_3_dependents,

        "Line 4a Other Income $Amount": line_4a_other_income,

        "Line 4b Deductions $Amount": line_4b_deductions,

        "Line 4c Extra Withholding $Amount": line_4c_extra_withholding,

        "State Filing Status": map_filling_status(state_filing_status),

        "Line 1a Regular Allowances": line_1a_regular_allowances,

        "Line 1b Additional Allowances": line_1b_additional_allowances,

        "Line 1c Total Allowances": line_1c_total_allowances,

        "Line 2 Additional Withholding $Amount": line_2_additional_withholding,

        "Direct Deposit or Paper Check": get_pay_method(payment_method),

        "Routing & Transit # (must be 9 digits)": routing_number,

        "Account #": account_number,

        "Checking or Savings": account_type,

        "Pay Type": pay_type,

        "Hourly Rate": hourly_rate,

        "Salary (Amount Per Pay Period)": salary_amount,

        "Salary Period": pay_frequency,

        "Pay Frequency": map_pay_group(employer.workerPayGroups, worker.id),

        "Note": "The worker has the (Rate-based salary) payment type. Manual review is recommended" if (pay_type == "Salary" and hourly_rate is not None) else None
    }


def map_multiple_jobs(value: str | None):
    if value == "false":
        return "No"
    if value == "true":
        return "Yes"
    return None


def map_filling_status(federal_filing_status: str | None):
    if federal_filing_status == "M":
        return "Married (One Income)"
    if federal_filing_status == "S":
        return "Single or Married (with 2 or more Incomes)"
    if federal_filing_status == "H":
        return "Head of Household"
    return None


class WorkerCompensation(BaseModel):
    pay_type: Literal["Hourly", "Salary"] | None = Field(default=None)
    hourly_rate: float | None = Field(default=None)
    salary: float | None = Field(default=None)
    pay_frequency: str | None = Field(default=None)


def map_worker_compensation(pay_policies: list[PayPolicy]) -> WorkerCompensation:
    if not pay_policies:
        return WorkerCompensation()
    workerCompensation = WorkerCompensation()
    for policy in pay_policies:
        # Acceso seguro por si policy.type llega a ser None
        policy_type = getattr(getattr(policy, "type", None), "name", None)
        strategy = getattr(policy, "amountStrategy", None)

        if not strategy:
            continue

        if policy_type == "Hourly":
            workerCompensation.pay_type = "Hourly"
            workerCompensation.hourly_rate = getattr(strategy, "rate", None)

        pay_frequency = getattr(strategy, "frequency", None)
        if policy_type == "Salary":
            if policy.amountStrategy.typename == Typename.FixedAmountStrategy:
                workerCompensation.salary = getattr(strategy, "amount", None)
            if policy.amountStrategy.typename == Typename.RateBasedStrategy:
                workerCompensation.hourly_rate = getattr(
                    strategy, "rate", None)
            if policy.amountStrategy.typename == Typename.FrequencyBasedStrategy:
                workerCompensation.salary = getattr(
                    strategy, "rate", None)

            frequency = None
            if pay_frequency == Frequency.YEARLY:
                frequency = "Annual"
            if pay_frequency == Frequency.MONTHLY:
                frequency = "Monthly"
            if pay_frequency == Frequency.WEEKLY:
                frequency = "Weekly"
            workerCompensation.pay_type = "Salary"
            workerCompensation.pay_frequency = frequency

    return workerCompensation


def get_pay_method(payment_method: Literal['BANK_TRANSFER', 'CHECK'] | None):
    if payment_method == 'BANK_TRANSFER':
        return "Direct Deposit"
    if payment_method == "CHECK":
        return "Paper Check"
    return None


def get_contract_hire_date(contracts: list[Contract]) -> str | None:
    active_contract = next(
        (contract for contract in contracts if contract.endDate is None),
        None
    )
    return active_contract.hireDate if active_contract else None


def get_federal_jurisdiction(
    jurisdictions: list[TaxesSetupByJurisdiction],
) -> TaxesSetupByJurisdiction | None:
    return next(
        (
            j
            for j in jurisdictions
            if j.jurisdiction.name == "United States"
        ),
        None,
    )


def get_state_jurisdiction(
    jurisdictions: list[TaxesSetupByJurisdiction],
) -> TaxesSetupByJurisdiction | None:
    return next(
        (
            j
            for j in jurisdictions
            if j.jurisdiction.name.startswith("United States - ")
        ),
        None,
    )


def get_tax_allowance(
    jurisdiction: TaxesSetupByJurisdiction | None,
    name: str,
) -> str | None:
    if jurisdiction is None:
        return None

    allowance = next(
        (
            allowance
            for allowance in jurisdiction.taxAllowances
            if allowance.type.name == name
        ),
        None,
    )

    return allowance.value if allowance else None


def get_additional_income(
    jurisdiction: TaxesSetupByJurisdiction | None,
    name: str,
) -> str | None:
    if jurisdiction is None:
        return None

    income = next(
        (
            income
            for income in jurisdiction.additionalIncomes
            if income.type.name == name
        ),
        None,
    )

    return income.value if income else None


def get_additional_withholding(
    jurisdiction: TaxesSetupByJurisdiction | None,
    name: str,
) -> str | None:
    if jurisdiction is None:
        return None

    withholding = next(
        (
            withholding
            for withholding in jurisdiction.additionalTaxWithholdings
            if withholding.type.name == name
        ),
        None,
    )

    return withholding.value if withholding else None
