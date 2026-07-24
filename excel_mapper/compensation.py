from typing import Literal

from pydantic import BaseModel, Field

from queries.pay_policies import Frequency, PayPolicy, Typename


class WorkerCompensation(BaseModel):
    pay_type: Literal["Hourly", "Salary"] | None = Field(default=None)
    hourly_rate: float | None = Field(default=None)
    salary: float | None = Field(default=None)
    pay_frequency: str | None = Field(default=None)


def map_worker_compensation(pay_policies: list[PayPolicy]) -> WorkerCompensation:
    if not pay_policies:
        return WorkerCompensation()

    worker_compensation = WorkerCompensation()

    for policy in pay_policies:
        # Acceso seguro por si policy.type llega a ser None
        policy_type = getattr(getattr(policy, "type", None), "name", None)
        strategy = getattr(policy, "amountStrategy", None)

        if not strategy:
            continue

        if policy_type == "Hourly":
            worker_compensation.pay_type = "Hourly"
            worker_compensation.hourly_rate = getattr(strategy, "rate", None)

        pay_frequency = getattr(strategy, "frequency", None)
        if policy_type == "Salary":
            if policy.amountStrategy.typename == Typename.FixedAmountStrategy:
                worker_compensation.salary = getattr(strategy, "amount", None)
            if policy.amountStrategy.typename == Typename.RateBasedStrategy:
                worker_compensation.hourly_rate = getattr(
                    strategy, "rate", None)
            if policy.amountStrategy.typename == Typename.FrequencyBasedStrategy:
                worker_compensation.salary = getattr(strategy, "rate", None)

            frequency = None
            if pay_frequency == Frequency.YEARLY:
                frequency = "Annual"
            if pay_frequency == Frequency.MONTHLY:
                frequency = "Monthly"
            if pay_frequency == Frequency.WEEKLY:
                frequency = "Weekly"
            worker_compensation.pay_type = "Salary"
            worker_compensation.pay_frequency = frequency

    return worker_compensation
