import os
import time
from typing import Any, Dict, Optional
import anthropic


class ResilientAnthropicClient:
    """Wrapper around Anthropic client supporting environment overrides and retry logic."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        max_retries: int = 3,
        timeout: float = 60.0,
    ) -> None:
        self.api_key = api_key or os.environ.get("ANTHROPIC_API_KEY")
        self.base_url = base_url or os.environ.get("ANTHROPIC_BASE_URL", "https://anthropic.vocareum.com/v1")
        self.max_retries = max_retries
        self.timeout = timeout

        client_kwargs: Dict[str, Any] = {
            "api_key": self.api_key,
            "timeout": self.timeout,
        }
        if self.base_url:
            client_kwargs["base_url"] = self.base_url

        self.client = anthropic.Anthropic(**client_kwargs)

    def create_message_with_retry(self, **kwargs: Any) -> Any:
        """Executes a completion request with exponential backoff retry logic."""
        last_exception: Optional[Exception] = None
        for attempt in range(1, self.max_retries + 1):
            try:
                return self.client.messages.create(**kwargs)
            except (anthropic.APIConnectionError, anthropic.RateLimitError, anthropic.InternalServerError) as e:
                last_exception = e
                if attempt == self.max_retries:
                    raise e
                time.sleep(2 ** attempt)
            except anthropic.APIError as e:
                raise e
        if last_exception:
            raise last_exception
