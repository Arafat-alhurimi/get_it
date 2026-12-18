# Changelog

All notable changes are documented here. The project follows Semantic Versioning.

## [Unreleased]

### Added

- Added `GraphValidationReport` and `validate_graph(raise_on_error=False)` to collect all known missing bindings and cycles in one result.
- Added `Container.describe_graph()` for CI and diagnostic output.
- Added FastAPI request-scope tests for route exceptions, cancellation, and concurrent requests.

## [1.3.0] - 2026-12-18

### Added

- Added `Container.validate_graph()` (and `validate()`) for missing bindings and circular dependencies declared by `register_auto()`.
- Added `add_request_scope_middleware()` for one task-local `Container` scope per FastAPI HTTP request.
- Added regression coverage for deep cycles, long acyclic chains, and missing bindings at the end of a dependency chain.
- Added `benchmarks/profile_autowiring.py` for repeatable standard-library `cProfile` runs.
- Added the profiling notes in `docs/PROFILE_V1.3.0.md`.

### Changed

- `register_auto()` now compiles and caches constructor bindings at registration time instead of inspecting the constructor during every resolution.
- Documented that graph validation cannot infer dependencies hidden inside arbitrary provider callables.
- Added support for resolving forward-reference names against registered container keys when local type hints cannot be evaluated immediately.

### Testing and release

- Verified with 55 tests, Ruff, and mypy.
- Built and validated wheel and source distributions with `python -m build` and `twine check`.
- CI tested Python 3.8 through 3.13.
- FastAPI request-scope behavior was verified with two dependencies in one request and with cleanup between requests.
- The local cached-autowiring profile measured approximately 2,310 ns per lookup on CPython 3.12.3 for the documented workload. This is a local comparison, not a general performance guarantee.

## [1.2.0] - 2026-12-18

### Added

- Added named registrations through `Container.register_named()`.
- Added `Container.get_named()` and `Container.async_get_named()`.
- Added `Container.register_auto()` for synchronous constructor autowiring based on type annotations.
- Added a documented scope and limitations guide in `docs/LIMITATIONS.md`.
- Expanded the local resolution benchmark to compare legacy `GetIt` lookups with `Container` singleton, scoped, transient, named, and autowired lookups.

### Changed

- Clarified the boundaries of `GetIt`, `Container`, and the FastAPI helpers in the README and documentation.
- Kept the legacy `GetIt` API unchanged; the new registrations are application-owned `Container` APIs.

### Testing and release

- Added regression coverage for named resolution and constructor autowiring, including missing dependencies and unsupported constructor shapes.
- Verified the package with 48 tests, Ruff, mypy, wheel and source builds, and `twine check`.
- Published the wheel and source distribution as `v1.2.0` through the GitHub Actions PyPI Trusted Publishing/OIDC workflow.
- Python 3.8 through 3.13 remained the tested support matrix.

`register_auto()` only wires synchronous constructors from annotations. It does not construct asynchronous dependencies, inspect arbitrary factory signatures, or compile a dependency graph ahead of resolution. See `docs/LIMITATIONS.md` for the remaining boundaries.

## [1.1.0] - 2026-12-18

### Added

- Added `Container.register_scoped()` for one value per active scope.
- Added `Container.register_transient()` as an explicit name for per-resolution providers.
- Added application-owned async providers and task-local `ContextVar` scopes.
- Added explicit ownership-aware sync/async cleanup and `DisposalError` reporting.
- Added optional FastAPI lifespan and dependency helpers.
- Added migration guidance, FastAPI examples, and a reproducible resolution benchmark.

### Changed

- Synchronous legacy resolution rejects async providers with `AsyncDependencyError`.
- Standardized the tested support matrix at Python 3.8–3.13.

### Fixed

- Fixed concurrent lazy-singleton publication and retry behavior after factory failures.
- Run lazy and factory callables outside the global registry lock while preserving one lazy result for concurrent waiters.
- Prevent stale lazy results from overwriting a reset or re-registration.
- Protect dot-notation and available-type diagnostics with registry snapshots.
- Detect cross-thread lazy dependency cycles before they deadlock.
- Propagate factory failures to current waiters and cancel lazy waiters on reset.
- Added `CircularDependencyError` with a detected resolution path.
- Made registration overrides emit `DependencyOverrideWarning`.

## [1.0.0] - 2026-06-18

Initial public release of the synchronous `getit-python` service locator.

Supported public behavior in this release:

- `singleton`, `lazy_singleton`, and `factory` decorators, including their aliases.
- `GetIt.register_singleton(instance)`.
- `GetIt.register_lazy_singleton(Type, factory)`.
- `GetIt.register_factory(Type, factory)`.
- Type-based resolution through `GetIt.get(Type)`, `GetIt(Type)`, and `GetIt()(Type)`.
- Name-based dot notation such as `GetIt().Service`, matching registered Python class names.
- `GetIt.reset()` and `_get_registry_snapshot()`.
- Custom exceptions and `py.typed` package metadata.

This release did not provide string-name resolution, async factories, scopes, named registrations, constructor autowiring, disposal hooks, or official framework adapters.
