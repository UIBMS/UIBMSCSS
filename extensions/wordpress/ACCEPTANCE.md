# Batch 16 candidate acceptance — experimental only

This document is a test plan and evidence register, not a release approval.
The candidate ZIP is version 0.0.2, retaining the native 6.9+ block theme
and historical PHP 7.4 minimum. The existing 0.0.1 Batch 14 build is the
upgrade/rollback fixture. Nothing is published or added to core distributions.

## Required exact-revision gates

| Gate | Intended proof | Status before CI |
| --- | --- | --- |
| Source and package | Rebuild file hashes, ZIP exact allowlist/contents, core dist unchanged, all 106 block metadata names and coverage rows | Pending |
| Core/adapter | Existing full cross-engine source/geometry and website checks | Pending |
| Installed WordPress 6.9 / PHP 8.3 Chromium | Full previous installed suite plus new candidate checks | Pending |
| Installed Firefox and WebKit / PHP 8.3 | Candidate representative native serialization, geometry, reset, keyboard/targets, reflow, semantics and editor isolation | Pending |
| Installed Chromium / PHP 8.3 | Candidate representative suite against current minimum PHP | Pending |
| Clean install/upgrade/switch/rollback/reupgrade | Real ZIP via native theme upgrader; preserve page, template, native Global Styles and profile | Pending |
| Optional Animation Studio | Separate private workflow pinned to exact final theme source; no public dependency | Pending |
| Screenshot review | Review candidate actual WordPress frontend/editor and narrow/forced colors outputs | Pending |
| Human/accessibility and device acceptance | Manual keyboard/focus order, screen-reader announcements, actual zoom, touch, device review | Not performed |

See [coverage.json](coverage.json) for the per-block style owner, scope,
named suites, coverage level and exceptions. Measured/composition entries
describe planned evidence; verify the exact revision's logs. Metadata-only
entries are not claimed as live-tested. External, legacy and nonvisual
blocks remain intentionally native, not certified. No third-party block
or theme compatibility promise.

## Limitations and owner decisions

- Automated checks and browser emulation cannot establish WCAG AA or AAA
  conformance. The framework's AAA target remains aspirational until a
  qualified manual accessibility audit. Custom authored colors, all
  focus/hover combinations, real screen readers, actual OS/browser zoom,
  touch and mobile hardware remain outside the automated evidence.
- Unsupported native corners, custom CSS, arbitrary plugin blocks and
  independent media settings remain their original owners. Broader
  per-component and nested/variation override-reset combinations remain
  open. Native semantic root-role and UIBMS profile changes require
  save/reload; native revision Apply is tested through the data API.
- Installed cross-engine suite is representative; full installed history,
  native media codec tests, typography and all palette tests run in
  Chromium only. WordPress versions beyond the pinned installed 6.9
  and PHP combinations not in the matrix are unverified.
- Merge, experimental ZIP delivery, and public release are separate.
  Do not promote the package or documentation without explicit approval.

## Manual test checklist (not yet executed)

Use only a disposable test site and a human-operated browser:
- Keyboard: navigate site and mobile menu, open/close submenu and native
  disclosure; focus returns correctly, no trap, no clipped indicator.
- NVDA/Firefox or equivalent and VoiceOver/Safari: headings/landmarks,
  search label, table header associations, image alt, link names, current
  page, accordion expanded states, and editor controls announced.
- Real 200% zoom and narrow 320 CSS px reflow, RTL, long labels, native
  font sizing, nested surfaces; inspect actual tangent and inset edges.
- Light/dark, forced colors and reduced motion in OS preferences; measure
  contrast including authored palette pairs and non-text focus indicators.
- Touch and physical-device navigation, native media controls, Studio
  animation pause/reduced motion, save/reset/history, fresh install and
  rollback from the delivered ZIP. Record device/browser/build, result,
  screenshot and issue rather than infer from emulation.

Batch 18 candidate: PHP 8.3 is the minimum tested and declared version. The legacy 7.4 CI job is removed. Recursive native layout geometry must pass the installed editor/frontend test on Chromium, Firefox and WebKit, including explicit-zero/reset, decoration independence, Cover and Media & Text. No release or merge acceptance is implied by candidate metadata.
