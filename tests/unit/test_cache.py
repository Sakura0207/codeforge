from codeforge.context.cache import CacheManager, CacheSegment

def test_cache_segment_a_immutable():
    seg_a = CacheSegment(name="A", content="system prompt", cache_control=True)
    assert seg_a.cache_control is True

def test_cache_stats():
    mgr = CacheManager()
    mgr.record_hit("A")
    mgr.record_hit("A")
    mgr.record_miss("B")
    stats = mgr.get_stats()
    assert stats["A"]["hits"] == 2
    assert stats["B"]["misses"] == 1

def test_cache_hit_rate():
    mgr = CacheManager()
    mgr.record_hit("A")
    mgr.record_hit("A")
    mgr.record_miss("B")
    assert mgr.get_hit_rate() == 2.0 / 3.0
