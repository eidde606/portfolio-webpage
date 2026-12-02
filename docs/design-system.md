# Design system

The interface uses a small set of CSS variables in
`src/shared/styles/global.css`, not a component framework. The default theme is
dark; the theme toggle switches to a restrained light theme and persists the
preference in local storage.

## Tokens

| Purpose          | Dark theme | Light theme |
| ---------------- | ---------- | ----------- |
| Background       | `#080C14`  | `#F5F8FC`   |
| Surface          | `#111827`  | `#FFFFFF`   |
| Raised surface   | `#151F30`  | `#EEF3F8`   |
| Primary accent   | `#22D3EE`  | `#087F9B`   |
| Secondary accent | `#818CF8`  | `#5B61C9`   |
| Primary text     | `#F1F5F9`  | `#111827`   |
| Muted text       | `#94A3B8`  | `#475569`   |
| Border           | `#263448`  | `#D7E0EB`   |

Spacing uses a small shared scale for page gutters, card gaps, and section
spacing. Border radii, card shadows, content width, and the monospace
engineering accent are centralized in the same CSS token block. Responsive
breakpoints are 980px, 700px, and 390px.

## Components and states

Shared CSS classes define primary, secondary, and quiet buttons; cards; badges
and technology tags; navigation; form fields; status indicators; source links;
focus states; and loading and error messages. Components retain normal HTML
semantics rather than hiding behavior in a general-purpose design framework.

The content uses an Inter-first system font stack and a system monospace stack
for technical labels. No external font or animation service is required.
Project images are optimized copies of existing screenshots; their originals
remain unchanged.

## Interaction and accessibility

- Hover and focus transitions are short and subtle.
- Every keyboard-focusable control has a visible `:focus-visible` outline.
- `prefers-reduced-motion` disables nonessential animation and smooth scrolling.
- Navigation exposes its expanded state on mobile.
- Form errors, chat loading, and assistant failures use accessible status
  announcements.
- Playwright runs axe against the main public pages for WCAG 2.2 A/AA rules.

Review additions against the token block and existing responsive patterns
before adding a new color, radius, or interaction library.
