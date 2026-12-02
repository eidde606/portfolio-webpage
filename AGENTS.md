# Repository guidance

## Stack and scope

- Keep React 18, JavaScript, and Create React App. Do not migrate build tools or
  languages without explicit approval.
- Preserve the portfolio's routes, content, design, transitions, responsive
  behavior, and Netlify build output.
- Do not deploy, push, merge, or modify DNS, domains, or production
  infrastructure without explicit approval.
- Do not print, commit, or alter user-local environment values. CRA
  `REACT_APP_*` variables are public browser data, not secrets.

## Architecture rules

- `src/app` owns application composition, providers, routing, and layouts.
- `src/features/<feature>` owns that feature's content, presentation, and
  justified application/domain/infrastructure modules.
- `src/shared` contains genuinely reusable UI, hooks, configuration, styles,
  and browser adapters. Shared modules must not import app or feature code.
- Presentation may depend on its feature's application/domain code and shared
  modules, but must not import infrastructure.
- Application may depend on domain code and injected ports, not presentation or
  infrastructure.
- Domain code must remain framework- and provider-independent.
- Infrastructure adapts external services to injected application contracts.
- The app composition layer wires implementations to features. Do not create
  empty layers or cross-feature dependencies.
- Keep the dependency graph acyclic. `scripts/check-architecture.js` enforces
  these boundaries and resolves local imports.

## Verification

Run the applicable checks before committing:

```sh
CI=true npm test -- --watchAll=false
npm run check:architecture
npm run build
```

Jest disables Watchman through the project test script; do not change global
Watchman settings. Tests must exercise behavior and mock external providers.

## Retained legacy items

The disabled Firebase chat, empty Firebase Functions package, and unreferenced
assets/dependencies are intentionally retained pending explicit cleanup
approval. See `docs/refactoring-plan.md`; do not remove them as incidental
refactoring.
