from queries.query import make_query
from pydantic import BaseModel


class BankAccount(BaseModel):
    id: str


class TypeClass(BaseModel):
    name: str


class GovernmentIdentifier(BaseModel):
    type: TypeClass
    unmasked: str | None = None


class PersonalInformation(BaseModel):
    governmentIdentifiers: list[GovernmentIdentifier]


class Worker(BaseModel):
    id: str
    personalInformation: PersonalInformation
    bankAccounts: list[BankAccount]


class Data(BaseModel):
    worker: Worker


class WorkerSSNResponse(BaseModel):
    data: Data


QUERY_WORKER_SSN = """
query WorkerSSN($workerId: ID!) {
  worker(id: $workerId) {
    id
    personalInformation {
      governmentIdentifiers {
        type {
          name
        }
        unmasked: value(unmasked: true)
      }
    }
    bankAccounts {
      id
    }
  }
}
"""


def get_worker_ssn(worker_id: str) -> WorkerSSNResponse:
    variables = {"workerId": worker_id}
    return make_query(QUERY_WORKER_SSN, variables, WorkerSSNResponse)
