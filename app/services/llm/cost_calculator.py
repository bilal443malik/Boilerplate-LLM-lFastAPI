from decimal import Decimal


PRICING: dict[str, dict[str, dict[str, Decimal]]] = {
    "openai": {
        "gpt-4o-mini": {"input": Decimal("0.00000015"), "output": Decimal("0.00000060")},
    },
    "xai": {
        "grok-beta": {"input": Decimal("0.00000500"), "output": Decimal("0.00001500")},
    },
    "gemini": {
        "gemini-2.0-flash": {"input": Decimal("0.00000010"), "output": Decimal("0.00000040")},
    },
    "anthropic": {
        "claude-3-5-sonnet-latest": {
            "input": Decimal("0.00000300"),
            "output": Decimal("0.00001500"),
        },
    },
}


def calculate_cost(
    provider: str,
    model: str,
    input_tokens: int | None,
    output_tokens: int | None,
) -> tuple[Decimal | None, Decimal | None, Decimal | None]:
    pricing = PRICING.get(provider, {}).get(model)
    if not pricing or input_tokens is None or output_tokens is None:
        return None, None, None

    input_cost = Decimal(input_tokens) * pricing["input"]
    output_cost = Decimal(output_tokens) * pricing["output"]
    total_cost = input_cost + output_cost
    return input_cost, output_cost, total_cost
