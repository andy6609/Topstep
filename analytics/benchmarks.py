"""
Performance benchmark framework.
"""

import numpy as np
import time
from typing import Dict, List, Callable
from dataclasses import dataclass


@dataclass
class BenchmarkResult:
    name: str
    iterations: int
    total_seconds: float
    avg_ms: float
    p50_ms: float
    p95_ms: float
    p99_ms: float
    throughput: float


def run_benchmark(
    name: str,
    func: Callable,
    iterations: int = 1000,
    warmup: int = 10
) -> BenchmarkResult:
    """Benchmark a zero-argument callable over N iterations.

    warmup runs first to fill CPU caches. p99 is the key number —
    tail latency determines worst-case behavior in production.
    """
    for _ in range(warmup):
        func()

    times = []
    for _ in range(iterations):
        start = time.perf_counter()
        func()
        times.append((time.perf_counter() - start) * 1000)

    arr = np.array(times)
    total = sum(times) / 1000

    return BenchmarkResult(
        name=name,
        iterations=iterations,
        total_seconds=round(total, 3),
        avg_ms=round(np.mean(arr), 3),
        p50_ms=round(np.percentile(arr, 50), 3),
        p95_ms=round(np.percentile(arr, 95), 3),
        p99_ms=round(np.percentile(arr, 99), 3),
        throughput=round(iterations / total, 1) if total > 0 else 0
    )


def benchmark_volatility_comparison(prices: np.ndarray) -> Dict:
    """NumPy vectorized vs pure Python loop volatility."""
    from analytics.volatility import realized_volatility, realized_volatility_naive

    vec = run_benchmark("Volatility (Vectorized)", lambda: realized_volatility(prices), iterations=100)
    naive = run_benchmark("Volatility (Naive)", lambda: realized_volatility_naive(prices), iterations=100)
    speedup = naive.avg_ms / vec.avg_ms if vec.avg_ms > 0 else 0

    return {
        "vectorized": vec,
        "naive": naive,
        "speedup": round(speedup, 1),
        "summary": f"NumPy vectorized is {speedup:.1f}x faster than naive loop"
    }


def benchmark_pnl_comparison(entry_price: float, prices: np.ndarray) -> Dict:
    """Vectorized vs loop P&L."""
    from analytics.pnl import calculate_pnl_series

    vec = run_benchmark("P&L (Vectorized)", lambda: calculate_pnl_series(entry_price, prices), iterations=1000)

    def naive():
        return [(p - entry_price) * 20 for p in prices]

    naive_r = run_benchmark("P&L (Naive)", naive, iterations=1000)
    speedup = naive_r.avg_ms / vec.avg_ms if vec.avg_ms > 0 else 0

    return {"vectorized": vec, "naive": naive_r, "speedup": round(speedup, 1)}


def format_benchmark_report(results: List[BenchmarkResult]) -> str:
    lines = ["=" * 70, "BENCHMARK REPORT", "=" * 70]
    for r in results:
        lines.append(f"\n{r.name}")
        lines.append(f"  Iterations:  {r.iterations}")
        lines.append(f"  Avg:         {r.avg_ms:.3f} ms")
        lines.append(f"  P50:         {r.p50_ms:.3f} ms")
        lines.append(f"  P95:         {r.p95_ms:.3f} ms")
        lines.append(f"  P99:         {r.p99_ms:.3f} ms")
        lines.append(f"  Throughput:  {r.throughput:.1f} ops/sec")
    lines.append("\n" + "=" * 70)
    return "\n".join(lines)
