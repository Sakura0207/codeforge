from codeforge.context.budget import TokenBudget

def test_budget_allocates_within_limit():
    budget = TokenBudget(max_context=100_000, reserve_output=10_000)
    alloc = budget.allocate(a_size=40_000, b_size=20_000, c_size=15_000)
    assert alloc.a_allowed == 40_000
    assert alloc.b_allowed == 20_000
    assert alloc.c_allowed == 15_000
    assert alloc.total_used <= 100_000

def test_budget_exceeds_limit():
    budget = TokenBudget(max_context=50_000, reserve_output=10_000)
    alloc = budget.allocate(a_size=30_000, b_size=20_000, c_size=20_000)
    assert alloc.a_allowed == 30_000
    assert alloc.b_allowed == 10_000
    assert alloc.c_allowed == 0
