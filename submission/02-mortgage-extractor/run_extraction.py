import sys
from client import ResilientAnthropicClient
from pipeline import ExtractionPipeline
from validator import PolicyValidator


SAMPLE_POLICY_DOC = """
EVIDENCE OF PROPERTY INSURANCE
POLICY NUMBER: POL-9948210
POLICYHOLDER: Jane Doe
MAILING ADDRESS: 742 Evergreen Terrace, Springfield, IL 62704
EFFECTIVE DATE: 2026-01-01
EXPIRATION DATE: 2027-01-01

COVERAGE LIMITS:
- Dwelling (Coverage A): $450,000
- Personal Property (Coverage C): $225,000
- Personal Liability (Coverage E): $300,000
- Deductible: $2,500

PREMIUM BREAKDOWN:
- Base Premium: $1,200.00
- Fees & Taxes: $150.00
- Total Annual Premium: $1,350.00

MORTGAGEE / ADDITIONAL INSURED:
Lender Name: First National Bank
Clause: Loss Payee as Their Interest May Appear
Address: 100 Financial Way, Suite 400, New York, NY 10005
Loan Number: LN-8830192
ISAOA/ATIMA: Yes
"""


def main() -> None:
    print("Initializing Resilient Anthropic Client...")
    client = ResilientAnthropicClient()
    pipeline = ExtractionPipeline(client=client)
    validator = PolicyValidator()

    print("Running Extraction Pipeline...")
    try:
        extraction = pipeline.extract(SAMPLE_POLICY_DOC)
        extraction = validator.validate(extraction)
        
        output_json = extraction.model_dump_json(indent=2)
        print("\n--- Extracted Policy Data & Validation ---")
        print(output_json)

        with open("pipeline_output.txt", "w") as f:
            f.write(output_json)
        print("\nSaved output to pipeline_output.txt")

    except Exception as e:
        print(f"Pipeline execution failed: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
