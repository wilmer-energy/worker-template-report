from queries.taxes import TaxesSetupByJurisdiction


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
