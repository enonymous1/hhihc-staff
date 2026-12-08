# Changelog

## 0.1.1 - 2026-12-08

- Live-site logo in the sidebar brand area (house mark when the
  sidebar is collapsed) and on the sign-in card; favicon /
  apple-touch-icon from the same mark, matching hhihc-redesign.

## 0.1.0 — 2026-12-08

Initial public concept demo, adapted from workspace-monitor v3.7.19.

- Rebranded to High Hopes In-Home Care teal/blue, "Changing Lives
  Together", Light/Dark/Auto theme dropdown (Auto default).
- Roles relabeled Admin / Supervisor / Direct Support; View-as kept.
- Kept: dashboard, attendance (explicitly not EVV), schedule
  Week/Month/List + .ics/print, mileage, directory, Users, HR/hiring.
- Classroom renamed to Training with fictional courses/records and
  due dates. Dropped Collateral, Voice log, distance calculator.
- Fictional seed mimicking a Virginia DD in-home agency: 12 staff,
  generic town-level shifts, relative dates, example.org / 555 contacts.
  No client or health information anywhere.
- Unofficial/noindex demo banner; per-role static freeze for GitHub
  Pages with simulated writes and reload-restores-seed behavior.
- CI (ruff + pytest) and Pages workflows split validate/build/deploy.
- Next-available-port local serve (default 5001, probes upward).
