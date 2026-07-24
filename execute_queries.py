from concurrent.futures import ThreadPoolExecutor, as_completed
from time import sleep

from pydantic import BaseModel

from queries.bank_account import WorkerBankAccountResponse, get_bank_account
from queries.pay_policies import Employer, Worker, get_pay_policies
from queries.ssn import WorkerSSNResponse, get_worker_ssn
from queries.taxes import WorkerTaxesSetupResponse, get_taxes


class WorkerReport(BaseModel):
    worker: Worker
    ssn: WorkerSSNResponse
    bank_account: WorkerBankAccountResponse | None
    taxes: WorkerTaxesSetupResponse


class EmployerReport(BaseModel):
    employer: Employer
    workers: list[WorkerReport]


def process_worker(
    worker: Worker,
    executor: ThreadPoolExecutor,
) -> WorkerReport:
    ssn_future = executor.submit(get_worker_ssn, worker.id)
    taxes_future = executor.submit(get_taxes, worker.id)
    bank_future = None
    if len(worker.defaultPaymentDistributionRules) > 0 and worker.defaultPaymentDistributionRules[0].paymentMethod.paymentMethodBankAccount is not None:
        bank_future = executor.submit(
            get_bank_account, worker.defaultPaymentDistributionRules[0].paymentMethod.paymentMethodBankAccount.id)
    if len(worker.bankAccounts) > 0 and bank_future is None:
        bank_future = executor.submit(
            get_bank_account, worker.bankAccounts[0].id)

    return WorkerReport(
        worker=worker,
        ssn=ssn_future.result(),
        bank_account=bank_future.result() if bank_future else None,
        taxes=taxes_future.result(),
    )


def process_employer(
    employer_id: str,
    executor: ThreadPoolExecutor,
) -> EmployerReport:
    pay_policies = get_pay_policies(employer_id)

    workers: list[WorkerReport] = []

    for worker in pay_policies.data.employer.workers:
        workers.append(process_worker(worker, executor))

    return EmployerReport(
        employer=pay_policies.data.employer,
        workers=workers,
    )


def process_employers(
    employer_ids: list[str],
    batch_size: int = 10,
    wait_seconds: float = 2,
    max_workers: int = 30,
) -> list[EmployerReport]:

    reports: list[EmployerReport] = []

    with ThreadPoolExecutor(max_workers=max_workers) as executor:

        for i in range(0, len(employer_ids), batch_size):

            batch = employer_ids[i:i + batch_size]

            futures = [
                executor.submit(process_employer, employer_id, executor)
                for employer_id in batch
            ]

            for future in as_completed(futures):
                reports.append(future.result())

            if i + batch_size < len(employer_ids):
                sleep(wait_seconds)

    return reports
