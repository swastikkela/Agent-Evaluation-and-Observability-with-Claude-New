from datetime import datetime
from typing import List
from schema import DiscrepancyFlag, InsurancePolicyExtraction, SeverityLevel


class PolicyValidator:
    """Business rule validation suite for extracted policy models."""

    def validate(self, extraction: InsurancePolicyExtraction) -> InsurancePolicyExtraction:
        discrepancies: List[DiscrepancyFlag] = list(extraction.discrepancies)

        # Rule 1: ISAOA / ATIMA clause verification
        if not extraction.mortgagee.isaoa_atima:
            discrepancies.append(
                DiscrepancyFlag(
                    field_name="mortgagee.isaoa_atima",
                    expected_value="True",
                    extracted_value=str(extraction.mortgagee.isaoa_atima),
                    severity=SeverityLevel.CRITICAL,
                    reason="Mortgagee clause lacks explicit ISAOA/ATIMA designation.",
                )
            )

        # Rule 2: Expiration must succeed Effective Date
        try:
            eff = datetime.strptime(extraction.policyholder.effective_date, "%Y-%m-%d")
            exp = datetime.strptime(extraction.policyholder.expiration_date, "%Y-%m-%d")
            if exp <= eff:
                discrepancies.append(
                    DiscrepancyFlag(
                        field_name="policyholder.expiration_date",
                        expected_value=f"> {extraction.policyholder.effective_date}",
                        extracted_value=extraction.policyholder.expiration_date,
                        severity=SeverityLevel.CRITICAL,
                        reason="Policy expiration date must occur after the effective start date.",
                    )
                )
        except ValueError:
            discrepancies.append(
                DiscrepancyFlag(
                    field_name="policyholder.dates",
                    expected_value="YYYY-MM-DD",
                    extracted_value=f"eff={extraction.policyholder.effective_date}, exp={extraction.policyholder.expiration_date}",
                    severity=SeverityLevel.WARNING,
                    reason="Dates must strictly match YYYY-MM-DD format.",
                )
            )

        # Rule 3: Dwelling limit sanity check
        if extraction.coverages.dwelling <= 0:
            discrepancies.append(
                DiscrepancyFlag(
                    field_name="coverages.dwelling",
                    expected_value="> 0.0",
                    extracted_value=str(extraction.coverages.dwelling),
                    severity=SeverityLevel.CRITICAL,
                    reason="Dwelling coverage limit must be greater than zero.",
                )
            )

        extraction.discrepancies = discrepancies
        return extraction
