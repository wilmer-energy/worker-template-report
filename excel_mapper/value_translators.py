from typing import Literal


def map_multiple_jobs(value: str | None) -> str | None:
    if value == "false":
        return "No"
    if value == "true":
        return "Yes"
    return None


def map_filling_status(federal_filing_status: str | None) -> str | None:
    if federal_filing_status == "M":
        return "Married (One Income)"
    if federal_filing_status == "S":
        return "Single or Married (with 2 or more Incomes)"
    if federal_filing_status == "H":
        return "Head of Household"
    return None


def get_pay_method(payment_method: Literal['BANK_TRANSFER', 'CHECK'] | None) -> str | None:
    if payment_method == 'BANK_TRANSFER':
        return "Direct Deposit"
    if payment_method == "CHECK":
        return "Paper Check"
    return None
