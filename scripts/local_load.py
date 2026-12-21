"""Small, read-only load check against a loopback development API."""
import asyncio
import statistics
import time

import httpx

URL = "http://127.0.0.1:8002/api/content/public"


async def run_stage(concurrency: int, count: int = 60):
    semaphore = asyncio.Semaphore(concurrency)
    timings, errors = [], 0
    async with httpx.AsyncClient(timeout=10) as client:
        async def request():
            nonlocal errors
            async with semaphore:
                start = time.perf_counter()
                try:
                    response = await client.get(URL)
                    response.raise_for_status()
                except httpx.HTTPError:
                    errors += 1
                timings.append((time.perf_counter() - start) * 1000)
        await asyncio.gather(*(request() for _ in range(count)))
    ordered = sorted(timings)
    print(f"concurrency={concurrency} requests={count} errors={errors} "
          f"p50_ms={statistics.median(ordered):.1f} p95_ms={ordered[int((count - 1) * .95)]:.1f}")


async def main():
    for concurrency in (1, 5, 10):
        await run_stage(concurrency)


if __name__ == "__main__":
    asyncio.run(main())
