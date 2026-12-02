# WordPress candidate acceptance — experimental only

## Current baseline and new implementation roadmap (2026-12-01)

Maintained source metadata declares UIBMS Reference **0.0.4**, WordPress **6.9** minimum and PHP **8.3** minimum. The v0.0.2/PHP 7.4 statements below describe legacy Batch 16, not the current candidate. Legacy Batch 18 [PR #47](https://github.com/UIBMS/UIBMSCSS/pull/47) head `2c2ea8969ed63464f307cffd66bb9fd8ff1493cc` had six successful [core jobs](https://github.com/UIBMS/UIBMSCSS/actions/runs/46492405418) and six successful [WordPress jobs](https://github.com/UIBMS/UIBMSCSS/actions/runs/46492405370); full installed regression/lifecycle steps are Chromium-only, skipped on Firefox/WebKit. [WP-00 baseline register](WP-00-BASELINE.md) records current source, exact historical evidence, 245 requirements and unresolved proof. Active approved specification and WP-00–WP-19 in [HANDOVER.md](HANDOVER.md). Preserve historical table below; Pending entries are a historic test plan, not current CI status. For each new candidate, re-query exact-head run/job/step results, inspect actual artifact and record limitations; do not infer acceptance from version metadata or prior CI. Human accessibility/real-device gates remain open. No public release or manifest promotion authorized.

## WP-17 entry evidence — 2026-12-02

CI-003 [PR #70](https://github.com/UIBMS/UIBMSCSS/pull/70) completed comprehensive automated core/site/installed WordPress qualification at exact head `f7a48118397fa3293b587e90030a9a3c1d1b5212`, merged main `cf2376e8585be373d38e7bf7981f705a2c5f3b8b`. The earlier WP-15 independent comprehensive automated rerun gap is therefore covered at the WP-16 feature baseline, not a waiver of final WP-18 exact-candidate validation. [WP-17 audit and remaining evidence](WP-17-QUALIFICATION.md). Real Safari/device, actual zoom, manual assistive technology and product visual review still open. No production release.

## WP-18 integration candidate — 2026-12-02

[WP-17 merged evidence](WP-17-QUALIFICATION.md) and [WP-18 integration contract](WP-18-INTEGRATION.md). WP-18 requires full core, website, adapter and installed WordPress validation on the same exact candidate integration commit, with all selected actual jobs, fresh reproducible ZIP, native portability/override evidence and lifecycle. Manual acceptance remains explicitly open; a green automated gate is not an AAA certification or release authorization.

## WP-19 private evaluation candidate — 2026-12-02

[WP-19 contract, release notes, build/verification, installation/update/rollback and manual acceptance](WP-19-RELEASE-CANDIDATE.md). WP-18 merged on `33786ec16b2a2ecc19879bce0d975c8bd90d710d`; exact-head full automated integration passed, including native pattern overrides and authenticated Site Editor export. WP-19 requires fresh comprehensive CI and independently reproduced ZIP bytes, with source and checksum evidence. Real private installation and all explicit manual gates remain open. No public release.

## Historical Batch 16 candidate acceptance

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
