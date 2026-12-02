# Refactoring plan and status

## Approved scope

- Preserve the React 18, JavaScript, Create React App stack and existing routes,
  content, and visual behavior.
- Establish feature-first frontend ownership with closed dependency direction.
- Isolate contact validation/orchestration from EmailJS infrastructure.
- Keep the existing hosted AI assistant and Netlify-compatible static output.
- Do not create a backend, remove legacy items, deploy, push, or change
  production infrastructure.

## Completed

1. Created and switched to `refactor/feature-layered-architecture` from `main`.
2. Added baseline and regression coverage before the structural migration.
3. Moved active pages, styles, and used assets into `src/features`; moved app
   shell, providers, and shared UI/config into their corresponding folders.
4. Split homepage, profile, portfolio, social, contact, and site metadata from
   `content_option.js`.
5. Added contact domain validation, an application form hook/use case, and an
   injected EmailJS adapter. Validation and provider failures are visible in
   the form without exposing provider details.
6. Isolated theme storage, assistant URL configuration, and the retained
   Firebase chat adapter behind infrastructure boundaries.
7. Added a project-level architecture checker and disabled Jest Watchman use
   through the package test command (no global configuration changes).
8. Replaced starter metadata, added a portfolio favicon, and added a Netlify
   SPA fallback while retaining the existing build command/output.
9. Added setup, testing, architecture, and deployment documentation.

## Retained cleanup candidates — approval required

No candidate below was deleted.

| Candidate | Evidence | Possible follow-up |
|---|---|---|
| Firebase chat (`src/features/chat/**`), Firebase and `react-firebase-hooks` dependencies | The chat route is disabled; the code has no active application entry point. | Confirm whether chat should be removed, retained, or re-enabled before removing Firebase client code/dependencies. |
| Firebase Functions package (`my-functions/**`) and Firebase entries in `firebase.json` | `my-functions/index.js` is empty; one configured `functions` source directory does not exist. | Confirm whether Firebase Functions deployment is still intended before deleting package/configuration. No backend was created or deployed. |
| `src/features/chat/presentation/FloatingChatButton.js` | No application references; former stylesheet import pointed to a missing file. | Remove if the standalone legacy chat button is not needed. |
| `src/reportWebVitals.js` and `web-vitals` | The report function is not imported by the application entry point. | Remove the unused reporting file/dependency if metrics are not required. |
| `openai` and `nodemailer` root dependencies | No current source imports use these packages; the AI UI embeds a hosted assistant. | Remove after confirming no external script/tool relies on them. |
| `response.txt` | No application source or configuration references this tracked root file. | Confirm its purpose before removing it. |
| Unreferenced assets under `src/assets/` | Current application imports use only feature-owned active images/resume files. | Confirm these files are obsolete before deletion: `documents/Eddie_Resume_Updated.pdf`, `documents/resume.pdf`, `images/eddieanime3.jpg`, `gameHub.png`, `logo.svg`, `newlogo.png`, `newlogo2.png`, `newlogo3.png`, `page.gif`, `pelukita.png`, `portfolio.png`, `portfolio2.png`, `reservation .png`, `todoList.png`, `updateResume.png`, and `vacation.png`. |

The existing GitHub Pages scripts remain unchanged. `gh-pages` is not installed,
so those scripts are not a supported deployment path; Netlify deployment uses
the documented build/publish settings instead.

## Environment/history review

The current app has no OpenAI environment-variable reference; it uses only
Create-React-App's `PUBLIC_URL` for the router basename. The ignored local
`.env` was not modified; only variable names were checked, never their values.
Git history contains earlier frontend
references to `process.env.REACT_APP_OPENAI_API_KEY`; historical tracked `.env`
content contained only non-secret build flags, not that API key. A frontend
environment reference could have exposed a configured value in a published
bundle at that time. No Git history was rewritten. Verify/rotate any key that
was actually configured in past deployments if exposure is suspected.

## Verification and remaining limitations

- Regression tests cover existing routes, portfolio links, contact validation,
  EmailJS mapping/failure handling, and responsive AI iframe sizing.
- `npm run check:architecture` validates local imports, dependency direction,
  and circular dependencies.
- `npm run build` validates the production CRA output, including Netlify
  redirects.
- No browser automation or installed browser is available in this environment.
  Responsive behavior is covered by component tests, but visual desktop/mobile
  review remains a manual follow-up.
- Existing CRA/Browserslist deprecation/outdated-database warnings remain
  unrelated to the refactor.
