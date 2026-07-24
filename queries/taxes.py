from datetime import datetime
from typing import Any

from pydantic import BaseModel

from queries.query import make_query


class Jurisdiction(BaseModel):
    name: str


class AdditionalIncome(BaseModel):
    type: Jurisdiction
    value: str | None


class Value(BaseModel):
    value: bool
    effectiveDate: datetime
    endDate: None | str = None


class TaxExemption(BaseModel):
    type: Jurisdiction
    values: list[Value]


class TaxesSetupByJurisdiction(BaseModel):
    jurisdiction: Jurisdiction
    taxRates: list[Any]
    taxAllowances: list[AdditionalIncome]
    taxExemptions: list[TaxExemption]
    taxMiscellaneousParameters: list[Any]
    additionalIncomes: list[AdditionalIncome]
    additionalTaxWithholdings: list[AdditionalIncome]
    reciprocityAgreementDeclarations: list[Any]
    filingStatus: AdditionalIncome | None = None
    multipleJobsDeclaration: AdditionalIncome | None = None


class Worker(BaseModel):
    id: str
    displayName: str
    taxesSetupByJurisdiction: list[TaxesSetupByJurisdiction]


class Data(BaseModel):
    worker: Worker


class WorkerTaxesSetupResponse(BaseModel):
    data: Data


QUERY_WORKER_TAXES_SETUP = """
query WorkerTaxesSetup($workerId: ID!) {
  worker(id: $workerId) {
    id
    displayName
    taxesSetupByJurisdiction {
      jurisdiction {
        name
      }
      filingStatus {
        type {
          name
        }
        value
      }
      taxRates {
        type {
          name
        }
        values {
          value
          effectiveDate
          endDate
        }
      }
      taxAllowances {
        type {
          name
        }
        value
      }
      taxExemptions {
        type {
          name
        }
        values {
          value
          effectiveDate
          endDate
        }
      }
      taxMiscellaneousParameters {
        type {
          name
        }
        values {
          __typename
          ... on TaxesSetupEffectiveBooleanValue {
            booleanValue: value
            effectiveDate
            endDate
          }
          ... on TaxesSetupEffectiveIntValue {
            intValue: value
            effectiveDate
            endDate
          }
          ... on TaxesSetupEffectiveStringValue {
            stringValue: value
            effectiveDate
            endDate
          }
        }
      }
      multipleJobsDeclaration {
        type {
          name
        }
        value
      }
      additionalIncomes {
        type {
          name
        }
        value
      }
      additionalTaxWithholdings {
        type {
          name
        }
        value
      }
      reciprocityAgreementDeclarations {
        type {
          name
        }
        values {
          value
          effectiveDate
          endDate
        }
      }
    }
  }
}
"""


def get_taxes(worker_id: str) -> WorkerTaxesSetupResponse:
    variables = {"workerId": worker_id}
    return make_query(QUERY_WORKER_TAXES_SETUP, variables, WorkerTaxesSetupResponse)
