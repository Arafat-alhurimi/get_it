# Autowiring profile for v1.3.0

This note records one local `cProfile` run for the cached constructor-autowiring path. It is a regression reference, not a cross-machine performance claim.

## Workload

The run used CPython 3.12.3 on the project sandbox with:

- one registered `Repository` singleton;
- one `Service` registered with `Container.register_auto()`;
- `container.validate_graph()` called before measurement;
- `10,000` repeated `container.get(Service)` calls;
- the standard-library `cProfile` module.

Run it again with:

```bash
PROFILE_NUMBER=10000 python benchmarks/profile_autowiring.py
```

## Result

The run completed `250,009` function calls, including `240,007` primitive calls, in `0.096` seconds under the profiler.

The largest cumulative sections were:

| Function | Cumulative time | Calls |
| --- | ---: | ---: |
| `Container.get` | 0.096 s | 10,000 |
| `Container._get` | 0.089 s | 10,000 effective resolutions |
| cached autowire provider | 0.039 s | 10,000 |
| `isinstance` checks | 0.020 s | 80,000 |
| `inspect.isawaitable` | 0.019 s | 10,000 |
| registration lookup | 0.015 s | 20,000 |
| `_resolve_dependency_key` | 0.004 s | 10,000 |

The accompanying `timeit` measurement was approximately:

- cached autowiring: `2,309.53 ns/call`;
- direct object reference baseline: `49.04 ns/call`.

The direct baseline is intentionally much smaller than a dependency resolution and is not an alternative implementation benchmark. It shows the cost of the container path, including registration lookup, scope lookup, awaitable detection, and object construction.

## Interpretation

The registration-time cache removed repeated `inspect.signature()` and `get_type_hints()` work from the resolve path. The remaining cost is concentrated in normal container resolution, the cached provider, `inspect.isawaitable()`, and registration checks. The next optimization should not remove safety checks without a separate benchmark and regression test; in particular, the container still needs to reject accidental synchronous use of async providers.

The profile does not cover async providers, concurrent resolution, scoped cleanup, FastAPI middleware, or different Python interpreters. Use the script with the same workload and interpreter when comparing future changes.
