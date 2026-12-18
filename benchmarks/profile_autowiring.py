"""Profile cached constructor autowiring with the standard-library cProfile tool.

The output describes this workload only. It is not a general performance claim.
Run with ``PROFILE_NUMBER=10000 python benchmarks/profile_autowiring.py``.
"""

from __future__ import annotations

import cProfile
import os
import pstats
import timeit
from io import StringIO

from get_it import Container

NUMBER = int(os.getenv("PROFILE_NUMBER", "10_000"))


class Repository:
    pass


class Service:
    def __init__(self, repository: Repository) -> None:
        self.repository = repository


def build_container() -> Container:
    container = Container()
    container.register_singleton(Repository(), owned=False)
    container.register_auto(Service, owned=False)
    container.validate_graph()
    return container


def main() -> None:
    container = build_container()
    profile = cProfile.Profile()
    profile.enable()
    for _ in range(NUMBER):
        container.get(Service)
    profile.disable()

    stream = StringIO()
    pstats.Stats(profile, stream=stream).strip_dirs().sort_stats("cumulative").print_stats(15)
    print(f"number={NUMBER}")
    print(stream.getvalue())

    elapsed = min(
        timeit.repeat(lambda: container.get(Service), number=NUMBER, repeat=5)
    )
    direct = Service(Repository())
    direct_elapsed = min(timeit.repeat(lambda: direct, number=NUMBER, repeat=5))
    print(f"cached_autowire_ns_per_call={elapsed * 1_000_000_000 / NUMBER:.2f}")
    print(f"direct_baseline_ns_per_call={direct_elapsed * 1_000_000_000 / NUMBER:.2f}")


if __name__ == "__main__":
    main()
