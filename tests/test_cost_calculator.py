from decimal import Decimal

from app.services.llm.cost_calculator import calculate_cost


def test_calculate_cost_for_known_model():
    input_cost, output_cost, total_cost = calculate_cost("openai", "gpt-4o-mini", 100, 50)
    assert input_cost == Decimal("0.00001500")
    assert output_cost == Decimal("0.00003000")
    assert total_cost == Decimal("0.00004500")


def test_calculate_cost_for_unknown_model():
    assert calculate_cost("openai", "unknown-model", 100, 50) == (None, None, None)
