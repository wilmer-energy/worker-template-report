from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field

from queries.query import make_query


class BankAccount(BaseModel):
    id: str


class Method(Enum):
    BANKTRANSFER = "BANK_TRANSFER"
    CHECK = "CHECK"


class WorkerBankAccountReference(BaseModel):
    id: str


class PaymentMethodBankAccount(BaseModel):
    displayName: str
    id: str


class PaymentMethod(BaseModel):
    method: Method
    paymentMethodBankAccount: PaymentMethodBankAccount | None = None


class DefaultPaymentDistributionRule(BaseModel):
    typename: str = Field(alias="__typename")
    paymentMethod: PaymentMethod
    amount: str | None = None
    percentage: float | None = None


class Typename(Enum):
    FixedAmountStrategy = "FixedAmountStrategy"
    RateBasedStrategy = "RateBasedStrategy"
    FrequencyBasedStrategy = "FrequencyBasedStrategy"


class Frequency(Enum):
    YEARLY = "YEARLY"
    WEEKLY = "WEEKLY"
    MONTHLY = "MONTHLY"


class AmountStrategy(BaseModel):
    typename: Typename = Field(alias="__typename")
    rate: str | None = None
    multiplier: str | None = None
    rateUnit: str | None = None
    rateUnitAmount: str | None = None
    amount: str | None = None
    frequency: Frequency | None = None


class TypeClass(BaseModel):
    name: str


class PayPolicy(BaseModel):
    effectiveDate: datetime
    type: TypeClass
    amountStrategy: AmountStrategy
    endDate: None = None


class Email(BaseModel):
    email: str


class Address(BaseModel):
    addressLine1: str
    addressLine2: str
    administrativeArea: str
    country: str
    locality: str
    postalCode: int | str


class HomeAddress(BaseModel):
    address: Address


class PhoneNumber(BaseModel):
    number: str


class Gender(BaseModel):
    name: str


class PersonalInformation(BaseModel):
    gender: Gender | None
    dateOfBirth: str | None
    homeAddress: HomeAddress | None
    email: Email | None = None
    phoneNumber: PhoneNumber | None = None


class Contract(BaseModel):
    endDate: str | None
    hireDate: str | None


class Worker(BaseModel):
    id: str
    firstName: str
    lastName: str
    displayName: str
    contracts: list[Contract]
    defaultPaymentDistributionRules: list[DefaultPaymentDistributionRule]
    personalInformation: PersonalInformation
    payPolicies: list[PayPolicy]
    bankAccounts: list[BankAccount]
    middleName: str | None = None


class PayGroupFrequency(Enum):
    MONTHLY = "MONTHLY"
    SEMIMONTHLY = "SEMI_MONTHLY"
    BIWEEKLY = "BIWEEKLY"
    WEEKLY = "WEEKLY"


class PayScheduleDefinition(BaseModel):
    frequency: PayGroupFrequency


class PaySchedule(BaseModel):
    definition: PayScheduleDefinition
    
class PayGroupWorker(BaseModel):
  id: str

class WorkerPayGroup(BaseModel):
    isDefaultWorkerPayGroup: bool
    workers: list[PayGroupWorker]
    paySchedule: PaySchedule | None


class Employer(BaseModel):
    id: str
    businessName: str
    workers: list[Worker]
    workerPayGroups: list[WorkerPayGroup] | None


class Data(BaseModel):
    employer: Employer


class EmployerResponse(BaseModel):
    data: Data


QUERY_WORKER_PAY_POLICIES = """
query WorkerPayPolicies($employerId: ID!) {
  employer(id: $employerId) {
    id
    businessName
    workerPayGroups {
      isDefaultWorkerPayGroup
      workers {
        id
      }
      paySchedule {
        definition {
          frequency
        }
      }
    }
    workers {
      id
      firstName
      middleName
      lastName
      displayName
      contracts {
        endDate
        hireDate
      }
      defaultPaymentDistributionRules {
        __typename

        ... on FixedAmountWorkerPaymentDistributionRule {
          amount
          paymentMethod {
            method

            ... on BankTransferWorkerPaymentMethod {
              paymentMethodBankAccount {
                displayName

                ... on WorkerBankAccount {
                  id
                }
              }
            }
          }
        }

        ... on PercentageWorkerPaymentDistributionRule {
          percentage
          paymentMethod {
            method

            ... on BankTransferWorkerPaymentMethod {
              paymentMethodBankAccount {
                displayName

                ... on WorkerBankAccount {
                  id
                }
              }
            }
          }
        }

        ... on WorkerPaymentDistributionRule {
          paymentMethod {
            method

            ... on BankTransferWorkerPaymentMethod {
              paymentMethodBankAccount {
                displayName

                ... on WorkerBankAccount {
                  id
                }
              }
            }

            ... on CheckWorkerPaymentMethod {
              method
            }
          }
        }
      }
      personalInformation {
        gender {
          name
        }
        dateOfBirth
        email {
          email
        }
        homeAddress {
          address {
            addressLine1
            addressLine2
            administrativeArea
            country
            locality
            postalCode
          }
        }
        phoneNumber {
          number
        }
      }
      payPolicies {
        effectiveDate
        endDate
        type {
          name
        }
        amountStrategy {
          __typename
          ... on FixedAmountStrategy {
            amount
          }
          ... on RateBasedStrategy {
            rate
            multiplier
            rateUnit
            rateUnitAmount
          }
          ... on FrequencyBasedStrategy {
            frequency
            rate
          }
        }
      }
      bankAccounts {
        id
      }
    }
  }
}
"""


def get_pay_policies(employer_id: str) -> EmployerResponse:
    variables = {"employerId": employer_id}
    return make_query(QUERY_WORKER_PAY_POLICIES, variables, EmployerResponse)
