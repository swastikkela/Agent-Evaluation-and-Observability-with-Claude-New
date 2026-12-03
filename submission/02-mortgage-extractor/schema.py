from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field, field_validator


class SeverityLevel(str, Enum):
    WARNING = "warning"
    CRITICAL = "critical"


class PolicyholderInfo(BaseModel):
    name: str = Field(..., description="Full legal name of primary policyholder")
    mailing_address: str = Field(..., description="Mailing address on record")
    policy_number: str = Field(..., description="Unique insurance policy number")
    effective_date: str = Field(..., description="Policy effective start date (YYYY-MM-DD)")
    expiration_date: str = Field(..., description="Policy expiration date (YYYY-MM-DD)")


class MortgageeClause(BaseModel):
    lender_name: str = Field(..., description="Name of mortgagee / lending institution")
    isaoa_atima: bool = Field(
        default=False, 
        description="True if ISAOA/ATIMA designation is explicitly present"
    )
    loan_number: Optional[str] = Field(None, description="Mortgage loan or account number")
    loss_payee_address: str = Field(..., description="Loss payee notification address")


class CoverageLimits(BaseModel):
    dwelling: float = Field(..., ge=0, description="Coverage A - Dwelling limit")
    personal_property: Optional[float] = Field(None, ge=0, description="Coverage C - Personal Property limit")
    liability: Optional[float] = Field(None, ge=0, description="Coverage E - Personal Liability limit")
    deductible: float = Field(..., ge=0, description="Policy deductible amount")


class PremiumBreakdown(BaseModel):
    base_premium: float = Field(..., ge=0, description="Base premium charge")
    fees_and_taxes: float = Field(default=0.0, ge=0, description="Total fees and taxes")
    total_annual_premium: float = Field(..., ge=0, description="Final calculated annual premium")

    @field_validator("total_annual_premium")
    @classmethod
    def validate_total(cls, v: float, info) -> float:
        base = info.data.get("base_premium", 0.0)
        fees = info.data.get("fees_and_taxes", 0.0)
        if abs((base + fees) - v) > 0.01:
            raise ValueError(
                f"Total annual premium ({v}) does not equal base ({base}) + fees/taxes ({fees})"
            )
        return v


class DiscrepancyFlag(BaseModel):
    field_name: str = Field(..., description="Name of the mismatched field")
    expected_value: Optional[str] = Field(None, description="Expected business rule value")
    extracted_value: Optional[str] = Field(None, description="Extracted value from document")
    severity: SeverityLevel = Field(..., description="Severity rating of discrepancy")
    reason: str = Field(..., description="Detailed explanation of discrepancy")


class InsurancePolicyExtraction(BaseModel):
    policyholder: PolicyholderInfo
    mortgagee: MortgageeClause
    coverages: CoverageLimits
    premium: PremiumBreakdown
    discrepancies: List[DiscrepancyFlag] = Field(default_factory=list)
