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
