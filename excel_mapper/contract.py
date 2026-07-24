from queries.pay_policies import Contract


def get_contract_hire_date(contracts: list[Contract]) -> str | None:
    active_contract = next(
        (contract for contract in contracts if contract.endDate is None),
        None
    )
    return active_contract.hireDate if active_contract else None
