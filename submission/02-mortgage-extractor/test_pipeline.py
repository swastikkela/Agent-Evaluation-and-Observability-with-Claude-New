import pytest
from pydantic import ValidationError
from schema import (
    CoverageLimits,
    InsurancePolicyExtraction,
    MortgageeClause,
    PolicyholderInfo,
    PremiumBreakdown,
)
from validator import PolicyValidator


def test_premium_breakdown_math_validation():
    """Verify that total premium must equal base + fees/taxes."""
    with pytest.raises(ValidationError):
        PremiumBreakdown(
            base_premium=1000.0,
            fees_and_taxes=100.0,
            total_annual_premium=1500.0,  # Invalid sum
        )


def test_validator_detects_missing_isaoa():
    """Verify validator flags missing ISAOA/ATIMA clause."""
    extraction = InsurancePolicyExtraction(
        policyholder=PolicyholderInfo(
            name="John Doe",
            mailing_address="123 Main St",
            policy_number="POL-123",
            effective_date="2026-01-01",
            expiration_date="2027-01-01",
        ),
        mortgagee=MortgageeClause(
            lender_name="Acme Mortgage",
            isaoa_atima=False,  # Trigger rule flag
            loss_payee_address="456 Bank Rd",
        ),
        coverages=CoverageLimits(
            dwelling=300000.0,
            deductible=1000.0,
        ),
        premium=PremiumBreakdown(
            base_premium=800.0,
            fees_and_taxes=50.0,
            total_annual_premium=850.0,
        ),
    )

    validator = PolicyValidator()
    validated = validator.validate(extraction)
    
    assert len(validated.discrepancies) > 0
    assert any(d.field_name == "mortgagee.isaoa_atima" for d in validated.discrepancies)
