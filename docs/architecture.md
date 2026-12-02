# Architecture

## Overview

The application remains a React 18/Create React App single-page application.
`src/app` is the composition root; feature code is isolated under
`src/features`; reusable browser/UI concerns live under `src/shared`.

```mermaid
flowchart TD
  Browser["Browser / CRA entry"] --> App["src/app"]
  App --> Providers["App providers"]
  App --> Router["Routes and layouts"]
  Router --> Presentation["Feature presentation"]
  Presentation --> Application["Feature application"]
  Presentation --> Domain["Feature domain"]
  Application --> Domain
  Presentation --> Shared["Shared UI and utilities"]
  Application --> Port["Injected service contract"]
  App --> Adapters["Infrastructure adapters"]
  Adapters --> Port
  Adapters --> External["EmailJS / Firebase / hosted assistant"]
  App --> ThemeStorage["Theme storage adapter"]
  ThemeStorage --> BrowserStorage["Browser localStorage"]
```

The active contact flow is `ContactPage -> useContactForm ->
submitContactMessage -> validateContactMessage`, with the EmailJS adapter
injected by `src/app/routes.js`. The dormant Firebase chat page receives an
adapter through props and is not registered as a route. The AI page receives
its hosted assistant URL from app composition and renders the existing iframe.

## Folder responsibilities

```text
src/
  app/
    layouts/       Global site header
    providers/     Helmet and theme provider composition
    App.js         Browser router and global shell
    routes.js      Routes and infrastructure wiring
  features/
    about/         About presentation and profile content
    ai/            Hosted assistant presentation/configuration
    chat/          Retained, unrouted Firebase chat feature
    contact/       Contact UI, validation, orchestration, EmailJS adapter
    home/          Home presentation, hero content and assistant button
    portfolio/     Project presentation, project data and images
    resume/        Resume presentation and downloadable assets
  shared/
    application/   Reusable application-level state providers
    components/    Shared social links and theme control
    config/        Site metadata, brand, and social profile data
    hooks/         Shared router hook adapter
    infrastructure/ Browser storage adapter
    styles/        Global styles
```

Feature layers are added only where responsibility requires them. For example,
the about page needs presentation and content, not a domain/service abstraction;
contact has a domain validator and application orchestration because it owns
input rules and an external delivery workflow.

## Dependency rules

1. The app layer composes features and injects infrastructure implementations.
2. A feature may depend on its own layers and `shared`, never on another
   feature or `app`.
3. Presentation may call application/domain code and shared modules. It must
   not import infrastructure or call providers directly.
4. Application may use domain rules and injected service contracts. It must
   not import presentation or infrastructure.
5. Domain code must not import React or external providers.
6. Infrastructure owns provider SDKs, browser storage APIs, and external
   configuration. It must not depend on presentation/application.
7. Shared modules must not import from `app` or `features`.
8. The dependency graph must remain acyclic.

`npm run check:architecture` checks local imports, layer boundaries, and cycles
without requiring additional packages.

## Configuration and external services

- EmailJS is the contact feature's only active external submission integration.
  Its adapter translates the domain message into the existing template fields.
- The AI feature embeds the existing hosted assistant; it does not call OpenAI
  directly.
- The theme provider receives a `localStorage` adapter through app composition.
- Firebase chat code and its client configuration are isolated under
  `features/chat`, but the route remains disabled.
- `REACT_APP_OPENAI_API_KEY` is not used by the current frontend. CRA-prefixed
  values are public at build time and must not be used for secrets.

## SEO, accessibility, and navigation

Global metadata is defined in `public/index.html`; feature pages provide their
own Helmet title/description. The manifest and favicon use portfolio branding.
Existing routes remain `/`, `/about`, `/portfolio`, `/contact`, `/resume`, and
`/ai`. The Netlify `_redirects` file maps deep links back to the CRA entry page.
Navigation/theme controls use semantic buttons and labels; contact fields expose
validation feedback through accessible descriptions.

## Build and deployment

Build from the repository root with `npm run build`; publish the generated
`build/` directory to Netlify. `public/_redirects` is copied into that output.
No domain, DNS, Firebase deployment, or production infrastructure was changed.
The Firebase Functions package is currently empty and its existing
`firebase.json` source entries are inconsistent; it is not part of this
frontend architecture or deployment path.
