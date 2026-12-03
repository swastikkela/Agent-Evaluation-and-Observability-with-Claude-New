from typing import Any, Dict
from client import ResilientAnthropicClient
from schema import InsurancePolicyExtraction


EXTRACTION_TOOL_SPEC = {
    "name": "extract_policy",
    "description": "Extract structured policy details and mortgagee clauses from insurance documents.",
    "input_schema": InsurancePolicyExtraction.model_json_schema(),
}

SYSTEM_PROMPT = """You are an expert insurance document extraction system.
Analyze the raw document text carefully and extract all relevant policy details, coverage limits,
premium breakdowns, and mortgagee clause details. Output accurate values without inventing missing data.
"""


class ExtractionPipeline:
    def __init__(self, client: ResilientAnthropicClient, model: str = "claude-3-5-sonnet-20241022") -> None:
        self.client = client
        self.model = model

    def extract(self, document_text: str) -> InsurancePolicyExtraction:
        """Executes a structured tool-use extraction request on document text."""
        response = self.client.create_message_with_retry(
            model=self.model,
            max_tokens=2048,
            system=SYSTEM_PROMPT,
            tools=[EXTRACTION_TOOL_SPEC],
            tool_choice={"type": "tool", "name": "extract_policy"},
            messages=[
                {"role": "user", "content": f"Extract policy information from the following text:\n\n{document_text}"}
            ],
        )

        for content_block in response.content:
            if content_block.type == "tool_use" and content_block.name == "extract_policy":
                extracted_data: Dict[str, Any] = content_block.input
                return InsurancePolicyExtraction.model_validate(extracted_data)

        raise ValueError("Extraction failed: Model did not invoke the extraction tool.")
