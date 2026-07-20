"""Token cost helpers.

Default rates approximate OpenAI gpt-4o-mini class pricing used in earlier
modules. Override via env if needed. Cost is recorded as a span attribute
for dashboards; absolute value is not scored in this homework.
"""

import os

# USD per 1M tokens (defaults loosely match gpt-4o-mini / course notes)
INPUT_PRICE_PER_1M = float(os.getenv("INPUT_PRICE_PER_1M", "0.15"))
OUTPUT_PRICE_PER_1M = float(os.getenv("OUTPUT_PRICE_PER_1M", "0.60"))


def compute_cost(input_tokens: int, output_tokens: int) -> float:
    return (
        input_tokens * INPUT_PRICE_PER_1M / 1_000_000
        + output_tokens * OUTPUT_PRICE_PER_1M / 1_000_000
    )
