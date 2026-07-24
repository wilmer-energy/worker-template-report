from queries.query import make_query
from pydantic import BaseModel, Field
from enum import Enum


class RoutingNumber(BaseModel):
    bankName: str
    number: int

class AccountType(Enum):
    CHECKING = "CHECKING"
    SAVINGS = "SAVINGS"

class Details(BaseModel):
    typename: str = Field(alias="__typename")
    accountType: AccountType
    accountNumber: int
    routingNumber: RoutingNumber


class BankAccount(BaseModel):
    details: Details


class Data(BaseModel):
    bankAccount: BankAccount


class WorkerBankAccountResponse(BaseModel):
    data: Data


QUERY_WORKER_BANK_ACCOUNT = """
query WorkerBankAccount($bankAccountId: ID!) {
  bankAccount(id: $bankAccountId, unmasked: true) {
    details {
      ... on StandardBankAccount {
        __typename
        accountNumber
        accountType
        routingNumber {
          bankName
          number
        }
      }
      ... on PlaidBankAccount {
        __typename
        accountNumber
        accountType
        routingNumber {
          bankName
          number
        }
      }
    }
  }
}
"""


def get_bank_account(bank_account_id: str) -> WorkerBankAccountResponse:
    variables = {"bankAccountId": bank_account_id}
    return make_query(QUERY_WORKER_BANK_ACCOUNT, variables, WorkerBankAccountResponse)
