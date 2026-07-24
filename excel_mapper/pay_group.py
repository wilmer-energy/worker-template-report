from queries.pay_policies import PayGroupFrequency, WorkerPayGroup

FREQUENCY_MAP: dict[PayGroupFrequency, str] = {
    PayGroupFrequency.MONTHLY: "Monthly",
    PayGroupFrequency.SEMIMONTHLY: "Semi-Monthly",
    PayGroupFrequency.BIWEEKLY: "Bi-Weekly",
    PayGroupFrequency.WEEKLY: "Weekly",
}


def map_pay_group(worker_pay_groups: list[WorkerPayGroup] | None, worker_id: str) -> str | None:
    if not worker_pay_groups:
        return None

    selected_group = next(
        (group for group in worker_pay_groups
         if any(worker.id == worker_id for worker in group.workers)),
        None
    )

    if selected_group is None:
        selected_group = next(
            (group for group in worker_pay_groups if group.isDefaultWorkerPayGroup),
            None
        )

    if selected_group is None:
        selected_group = worker_pay_groups[0]

    if selected_group.paySchedule is None:
        return None

    frequency_value = selected_group.paySchedule.definition.frequency
    return FREQUENCY_MAP.get(frequency_value)