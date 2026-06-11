from __future__ import annotations

from dataclasses import dataclass, field
from codeforge.core.logger import get_logger


@dataclass
class BudgetAllocation:
    a_allowed: int = 0
    b_allowed: int = 0
    c_allowed: int = 0
    d_allowed: int = 0
    total_used: int = 0
    remaining: int = 0


class TokenBudget:
    def __init__(self, max_context: int = 200_000, reserve_output: int = 16_000) -> None:
        self._max_context = max_context
        self._reserve_output = reserve_output
        self.logger = get_logger("codeforge.context.budget")

    def allocate(
        self,
        a_size: int = 0,
        b_size: int = 0,
        c_size: int = 0,
        d_priorities: list[int] | None = None,
    ) -> BudgetAllocation:
        available = self._max_context - self._reserve_output
        _d_priorities = d_priorities or []

        a_allowed = min(a_size, available)
        remaining = available - a_allowed

        b_allowed = min(b_size, remaining)
        remaining -= b_allowed

        c_allowed = min(c_size, remaining)
        remaining -= c_allowed

        d_allowed = min(sum(_d_priorities), remaining)

        total = a_allowed + b_allowed + c_allowed + d_allowed

        self.logger.info(
            "Budget: A=%d B=%d C=%d D=%d total=%d/%d",
            a_allowed, b_allowed, c_allowed, d_allowed,
            total, self._max_context,
        )

        return BudgetAllocation(
            a_allowed=a_allowed,
            b_allowed=b_allowed,
            c_allowed=c_allowed,
            d_allowed=d_allowed,
            total_used=total,
            remaining=self._max_context - total,
        )
