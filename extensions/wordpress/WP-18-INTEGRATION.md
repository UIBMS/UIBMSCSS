# WP-18 — Comprehensive integration verification

Owner-authorized after verified [WP-17 merge](https://github.com/UIBMS/UIBMSCSS/pull/71), main `47d33891c570f4165bfb4124d535c75bb73a3a99`. [Approved specification](HANDOVER.md), [baseline traceability matrix](WP-00-BASELINE.md), [WP-17 audit and proof](WP-17-QUALIFICATION.md), [acceptance](ACCEPTANCE.md). Current product candidate remains UIBMS Reference 0.0.4, WordPress 6.9 minimum and PHP 8.3 minimum. No theme product source, version, slug, distribution manifest, independent CSS design tokens, geometry, runtime or public release changes authorized in this integration batch.

## Exact-candidate automation

The milestone contract selects full CI even when only documentation changes; CI-003 ordinary leaf selection remains unchanged. [Classifier](../../.github/scripts/ci-scope.mjs), [gate fixtures](../../.github/scripts/ci-scope.test.mjs), [core workflow](../../.github/workflows/validate.yml), [WordPress workflow](../../.github/workflows/wordpress-draft.yml). Verify both gates on the same exact PR head and integration, every selected job, fresh immutable image, reproducible ZIP and actual installed lifecycle. Do not reuse a previous result to certify the current candidate. Full runs execute the eight standalone installed regressions and lifecycle on Chromium, all 11 native feature proofs, adapter, section and hierarchy proofs on Chromium, Firefox and WebKit, core three-engine and website Chromium/WebKit. The additional WP-18 proof runs in all three installed engines for the full tier. Its output is preserved with the existing diagnostics.

| Domain | Expected automated evidence and boundary |
| --- | --- |
| Foundation, P1/P2 | Native WordPress owner, layout modes, profile persistence, typography, color and real computed geometry; existing core/source/package parity. |
| Builder, P10 | Draft/live preview, capability/nonce, presets, transfer/history, stale guard, reset, WP-17 shared catalogue and route checks. Native data and local attributes remain independent. |
| Website structure, P3/P4/P5 | Actual reusable header/footer, native navigation, assignment and Reading/hierarchy, narrow reflow, native content integrity. |
| Blog, P6/P7 | Actual native query/card/archive/single post, editor preview, missing media, related, pagination, comments and print; previously recorded deferred curated features remain partial. |
| Blocks, P8 | Native registered catalogue, native controls, local context, shared math, recursive layout, zero/reset, rendered parity; inventory is not exhaustive visual proof. |
| Patterns and starters, P9 | 49 sections, 12 pages, six starter families, native saved patterns and independent copies, actual local media and default external request checks. Additional WP-18 checks below. |
| Security and lifecycle | WP-16 authorization/bounded transfer, WP-17 source audit, actual ZIP identity, upgrade/theme switch/rollback/reupgrade and retained native/supplementary records. |
| Accessibility | Keyboard traversal, focus, selected targets and rendered resting contrast, reduced motion and forced-colors emulation, narrow/RTL/large-root-font reflow. Not WCAG certification. |

## Additional native interoperability proof

[Installed test](../../tests/wordpress-integration.py) creates actual WordPress native synced pattern and two instances through the native REST and block APIs, using the documented core pattern override binding and instance content keys. Verify one instance has independent text, the other inherits its default, both share an updated native local appearance context and shared text, page bytes are unchanged when editing the source, no default remote frontend requests or builder/editor frontend assets, and narrow reflow. This is native API/render proof, not a human-operated override-control or JSON import/export UI test.

Create real isolated native template and header part records and save an authored Global Styles value. Call the actual authenticated WordPress Site Editor ZIP endpoint, deny unauthenticated access, inspect the archive and confirm it contains the authored template/part, local context, native Global Styles and shipped theme assets. Confirm export does not mutate native records or Reading. Restore original styles and remove disposable records. Do not install the export as a whole-site backup, write a custom importer, or assume it contains synced user pattern/database records. [Native binding API](https://developer.wordpress.org/block-editor/reference-guides/block-api/block-bindings/#core-pattern-overrides), [native Site Editor export controller](https://developer.wordpress.org/reference/classes/wp_rest_edit_site_export_controller/), [native ZIP generation](https://developer.wordpress.org/reference/functions/wp_generate_block_templates_export_file/).

## Explicit release-blocking gaps and deferred decisions

The 245 design requirements are approved but not individually certified. Preserve all WP-00 through WP-17 evidence, and reconcile these gaps instead of silently waiving them:

- Actual Safari (not Playwright WebKit), physical iOS/Android/touch, keyboard and screen-reader testing (VoiceOver, NVDA or equivalent), OS/browser zoom at 200% and 400%, manual visual review of all compositions and independent WCAG contrast/operability audit. Custom authored colors, all states and assistive-technology paths are not certified.
- Native pattern JSON file import/export UI, cross-site style-only native transfer and restore, native UI editing of all supported override attributes, complete theme-switch preservation of every native context fixture, arbitrary third-party blocks/plugins and concurrent settings writers remain unqualified. The new export and override proof narrows, but does not erase, these gaps.
- Curated featured orchestration and optional editorial tools remain documented partial/deferred; no automatic demo import, new proprietary data model or mandatory plugin.
- WP-19 owns reproducible private installable release candidate, compatibility and update/rollback instructions, production identity and non-destructive migration, secure delivery and actual private acceptance. Separate explicit authorization is required for public promotion.

Manual evidence cannot be created or certified by this connector. Automated qualification remains pending until every selected exact-head job succeeds.

## First qualification repair

[Core run 46837234847](https://github.com/UIBMS/UIBMSCSS/actions/runs/46837234847) passed all eight jobs. The [WordPress run 46837234839](https://github.com/UIBMS/UIBMSCSS/actions/runs/46837234839) passed package integrity and WebKit, including the actual new native pattern override and authenticated ZIP export proof. Firefox completed all eleven installed feature suites and native section verification, but the existing recursive geometry script failed before geometry execution: `tests/wordpress-geometry-hierarchy.py:37` timed out after 45 seconds waiting for the administrator redirect's full load event. The exact delayed resource or login state is not proven by the traceback alone. Consolidate ordinary installed-test login through the actual native form with an explicit same-site profile redirect, check the login POST response, authenticated profile form and session cookie, and wait for DOM readiness rather than unrelated dashboard load. Existing callers retain their actual editor readiness, browser/geometry/feature/security assertions, negative authorization checks and lifecycle. No retries, test removals, theme source changes, or sandbox relaxation. New full qualification required on the repaired exact head.

## Verified candidate evidence

Merged in [PR #72](https://github.com/UIBMS/UIBMSCSS/pull/72), main `33786ec16b2a2ecc19879bce0d975c8bd90d710d`. Exact head `32490f39fba261cb05b63dc3205f85548d16f8ef`, integration `7f9203400067640733f3db90bf79cc9a80b79f31`. [Core run 46839116022](https://github.com/UIBMS/UIBMSCSS/actions/runs/46839116022) and [WordPress run 46839115938](https://github.com/UIBMS/UIBMSCSS/actions/runs/46839115938) passed all 17 jobs, including actual full three-engine installed feature/adapter/section/hierarchy/override/export checks and Chromium full regression/lifecycle. Generated file bytes reproduced and the 124-file ZIP was verified (SHA-256 `ff981f3337835977d8b5f6896fcc0b8cdc17cc5de60771bf029ef6f6e69afd51`); archive-byte reproducibility is addressed in WP-19. Manual and native portability gaps remain open. [WP-19](WP-19-RELEASE-CANDIDATE.md) is authorized next.
