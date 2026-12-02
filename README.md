# Eddie Nazario — Software Engineer

The source for Eddie Nazario's software engineering portfolio. The site is a
React 18 single-page application built with Create React App and JavaScript.

## Requirements

- Node.js 18 LTS and npm
- Network access for the existing hosted AI assistant and EmailJS contact
  integration

## Development

```sh
npm install
npm start
```

The development server runs on `http://localhost:3000`.

## Quality checks

```sh
CI=true npm test -- --watchAll=false
npm run check:architecture
npm run build
```

Jest is configured with `--watchman=false`, so no Watchman installation or
global system setting is required. Tests mock EmailJS and do not send messages.

## Configuration and secrets

The frontend currently requires no application environment variables.
Create-React-App's `PUBLIC_URL` is used only as the router basename. Variables
prefixed with `REACT_APP_` are compiled into browser code and must never contain
server secrets. The old OpenAI key variable is not used by the current app.

## Deployment

For Netlify, use the repository root as the base directory, `npm run build` as
the build command, and `build` as the publish directory. `public/_redirects`
preserves the client-side routes when a visitor opens a URL directly. No domain,
DNS, or production infrastructure configuration is stored here.

The root `deploy` and `predeploy` scripts are legacy GitHub Pages commands, not
Netlify deployment commands; the `gh-pages` package is not installed. Do not
use those scripts for Netlify.

The Firebase Functions package is an empty legacy placeholder and is not part
of the portfolio build. Its deployment configuration is not validated by the
frontend build; do not deploy it as part of this application.

## Architecture

See [docs/architecture.md](docs/architecture.md) for the feature/layer model,
folder responsibilities, dependency rules, and data flow. See
[docs/refactoring-plan.md](docs/refactoring-plan.md) for completed work and
cleanup items retained for approval.
