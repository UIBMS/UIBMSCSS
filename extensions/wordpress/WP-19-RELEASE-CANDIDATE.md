# WP-19 — Private evaluation candidate and distribution preparation

Owner-authorized final roadmap batch after [WP-18](WP-18-INTEGRATION.md) and verified [PR #72](https://github.com/UIBMS/UIBMSCSS/pull/72) merge on main `33786ec16b2a2ecc19879bce0d975c8bd90d710d`. [Approved specification](HANDOVER.md), [baseline traceability](WP-00-BASELINE.md), [acceptance](ACCEPTANCE.md), [CI-003](../../docs/CI-003.md). This is an experimental evaluation candidate, not a production release or certification. No theme identity, version, native storage, CSS, frontend behavior, public manifest, release tag, updater, Pages promotion or Animation Studio changes.

## Verified WP-18 baseline

Exact head `32490f39fba261cb05b63dc3205f85548d16f8ef`, tested integration `7f9203400067640733f3db90bf79cc9a80b79f31`. [Core run 46839116022](https://github.com/UIBMS/UIBMSCSS/actions/runs/46839116022) and [WordPress run 46839115938](https://github.com/UIBMS/UIBMSCSS/actions/runs/46839115938) passed all 17 jobs: full core three-engine and site Chromium/WebKit, actual installed three-engine adapter/11 feature suites/section/recursive geometry/native synced overrides and authenticated Site Editor export; full Chromium eight regression suites and ZIP lifecycle. [Package job](https://github.com/UIBMS/UIBMSCSS/actions/runs/46839115938/job/143315151396) verified 124 files, generated-file reproduction and ZIP SHA-256 `ff981f3337835977d8b5f6896fcc0b8cdc17cc5de60771bf029ef6f6e69afd51`. The previous ZIP command retained filesystem timestamps: file-byte reproduction was proven, but independently regenerated archive-byte identity was not. WP-19 closes that packaging gap.

## Candidate identity and build

| Field | Evaluation candidate |
| --- | --- |
| Display name | UIBMS Reference |
| Directory / text domain | uibms-reference |
| Theme metadata version | 0.0.4 (experimental; same version as previous development candidates) |
| Declared minimums | WordPress 6.9, PHP 8.3 |
| License | MIT, bundled LICENSE |
| Tested automated environment | Pinned WordPress 6.9, PHP 8.3, Chromium 159.0.8154.6, Firefox 159.0, Playwright WebKit 27.2; actual CI logs authoritative |
| Scope | Native block theme, optional CSS-only adapter, no mandatory plugin or default remote asset service |

Keep the existing slug, version, native template IDs, supplementary option and translation domain. A production name/version/slug and migration require a separate owner decision and tested migration plan; renaming the directory would change native theme identity and can orphan theme-specific styles/templates. Do not treat 0.0.4 alone as a unique build identifier. Use exact source tree, commit, run/attempt and ZIP SHA-256.

From a clean checkout of the exact approved candidate source, restore the actual successful run's `candidate-package-lock.json` as `tools/package-lock.json` before running `npm ci`. The repository does not currently track a lockfile. Without the preserved lock, use the existing `npm --prefix tools install --no-audit --no-fund` instead, and do not assume identical transitive dependencies or cross-run bytes. A committed dependency-lock policy remains a separate release decision.

```sh
npm --prefix tools ci --no-audit --no-fund
npm --prefix tools run test:wordpress
python tests/wordpress-package.py
python tools/wordpress-package.py extensions/wordpress/generated/uibms-reference extensions/wordpress/generated/uibms-reference.zip
python tests/wordpress-candidate-package.py extensions/wordpress/generated/uibms-reference.zip
```

The existing compiler owns every generated file. The new standard-library ZIP writer sorts files, normalizes timestamps and regular-file modes, excludes directory entries, rejects symlinks/nonregular files and writes the same root directory. No source filesystem metadata is embedded. Deflate level 9; byte reproducibility is tested with the same Python/zlib toolchain, not promised across arbitrary compressor versions. The existing exact 124-file allowlist, CRC, generated-file byte comparison, core isolation, PHP lint and source tests remain mandatory. CI rebuilds the generated theme, compares all file hashes, independently recreates the ZIP and compares its bytes. The same verified archive is installed by the three fresh browser jobs. The review artifact includes the installable ZIP, ZIP SHA-256, source/tree/run/attempt and toolchain identity, the actual generated npm dependency lock, and per-file hashes. Build evidence is not a signature, a test pass or release approval. Verify both full exact-head gates, all actual selected steps, archive identity and merge tree before delivering it for evaluation. WP-19's contract itself always selects full CI.

## Evaluation release notes

- Native Theme Builder and appearance controls, versioned supplementary presets, review/import/export, history, granular reset and derived CSS export; WordPress retains Global Styles, templates, patterns, navigation and content.
- Native fluid/contained/boxed layout, shared typography, semantic palette, source-derived geometry, header/footer/template assignments, native post-card/archive/single compositions and independent block contexts.
- 49 native section patterns, 12 page compositions and six coordinated starter families. Optional insertion; no automatic site import or content overwrite. Replace sample text/links and configure real contact/newsletter integrations separately.
- WP-17 qualification and targeted request-local simplification, WP-18 full integration/native interoperability proof; CI-003 reusable dependency image. No new runtime or feature behavior in WP-19.
- Native editor/frontend parity is verified for selected cases, not every authored CSS/third-party block, every variation, or every browser/device. Curated featured orchestration, optional editorial tools, Liquid Silicone and automatic demo imports retain documented partial/deferred status.

## Installation, update and rollback — disposable staging only

1. Obtain the exact successful-run artifact through an authorized account. The repository is public; its Actions artifacts are review artifacts with finite retention (seven days), **not a private access-control boundary**. Do not upload a public release, tag, CDN asset or website download. For restricted delivery the owner must transfer the verified ZIP and evidence to an owner-controlled private location; do not send credentials, database or production content to CI. Save the evidence and exact previously installed ZIP separately before expiration.
2. Extract the outer Actions artifact, not the inner installable theme ZIP. Verify the inner ZIP against the independently recorded expected SHA-256 from the successful run. On Linux, in the directory containing both files, run `sha256sum -c uibms-reference.zip.sha256`. On Windows PowerShell, run `Get-FileHash .\uibms-reference.zip -Algorithm SHA256` and compare the entire hash with the recorded value. Confirm the build source and exact successful run; a matching checksum alone does not authenticate an untrusted source.
3. Create an isolated WordPress 6.9 / PHP 8.3 staging site with administrator access, HTTPS where available, no mandatory extra plugin. Back up the database, wp-content (including media and the previous theme), and configuration; verify restoration before updating an existing site. Do not test on a production site.
4. In Appearance > Themes > Add New > Upload Theme, select the inner `uibms-reference.zip`, install and activate. On an existing evaluation install use the native replace-current-with-uploaded confirmation after verifying the same slug and correct hash. Same version is intentional for these experimental builds. Never delete the theme or reset styles to force an upgrade. No automatic update channel is configured.
5. Check native Site Editor, UIBMS Theme Builder, page/post editor, frontend, menu, full-width and nested sections, archive and single posts, appearance save/reset/history, native templates/parts, user patterns, navigation and Reading settings. Compare authored records before/after. Verify no unexpected requests, errors, content changes or asset paths. Clear relevant staging caches after replacement.
6. If a regression appears, stop evaluation. Switch to a known working native theme if needed to restore access, then reinstall the exact previous ZIP with the same slug and reactivate. Do not delete saved templates or options. The tested lifecycle includes v0.0.2 to 0.0.4 and rollback/re-upgrade, not every previous development build or a full database transaction. If a schema or data change cannot be reversed safely, restore the verified database/files backup together. Recheck native records and actual frontend. Supplementary JSON and native Site Editor ZIP are not full-site backups.

## Manual acceptance and release gates (not executed)

Record candidate ZIP hash, build commit/tree, WordPress/PHP versions, browser/OS/device, date, tester, scenario, expected/observed result, evidence and issue for each check. Use a disposable staging site; no real user data in diagnostics. Do not mark a check passed from emulation or CI alone.

| Gate | Required human / environment proof | Status |
| --- | --- | --- |
| Actual private installation | Owner-operated staging upload, activation, real admin/editor/frontend and verified rollback | Open |
| Physical devices and Safari | Real macOS Safari and iOS/Android touch, responsive navigation and media, actual browser/OS zoom 200% and 400%, narrow 320 CSS px, RTL | Open |
| Accessibility | Keyboard focus/return, VoiceOver/Safari, NVDA/Firefox or equivalent, landmarks, labels, state announcements, contrast and focus states, reduced motion and forced colors | Open |
| Visual and content acceptance | All 49 sections, 12 pages and six starter families, multiple appearance axes, native editing and meaningful sample content replacement | Open |
| Native portability | Pattern JSON import/export UI, synced override controls, cross-site style-only native transfer/restore, full context fixtures after theme switch | Open |
| Compatibility and security | Additional WP/PHP combinations, actual staging cache/plugins, concurrent writer boundaries, independent accessibility/security review; no blanket third-party support | Open |
| Distribution approval | Owner-approved stable identity/version/migration, controlled delivery, update policy, public promotion decision | Open |

The 245 approved requirements are not 245 individually certified features. Read the prior batch contracts and WP-17/WP-18 gaps; preserve the historical WP-00 register rather than marking it all passed. Automated qualification is required on the new exact head; private installation acceptance and public-release authorization remain separate. No public release is authorized. OPT-WP-001 broad refactor remains outside this batch.


## Initial full qualification repair

The initial [core run 46842680659](https://github.com/UIBMS/UIBMSCSS/actions/runs/46842680659) failed WebKit's existing desktop navigation computed-display assertion at the first layout sample; the other two core engines and both site integration engines passed. The [WordPress run 46842680668](https://github.com/UIBMS/UIBMSCSS/actions/runs/46842680668) passed the package job, including the independent deterministic ZIP reconstruction. Firefox failed before entering the installed candidate tests while waiting for the actual login POST. Its diagnostic screenshot (artifact `15585596994`) showed the disposable password entered into the username field and the password field empty. The pinned WordPress 6.9 [login source](https://github.com/WordPress/WordPress/blob/6.9/wp-login.php) schedules `wp_attempt_focus` after 200 ms; that delayed focus/select can race with the next Playwright fill. Wait for the real native autofocus before filling, verify both field values without logging credentials, and retain the actual POST response, redirect, visible native profile, session cookie and editor checks. For the WebKit failure, initial layout timing is a hypothesis, not a proven product defect: require successful fixture HTTP/stylesheet load and wait for the same exact computed flex layout and original list ownership, with diagnostic state if it still fails. No browser coverage or prior behavioral assertions removed. No product CSS, native login code, credentials, theme source or package boundary changed. Fresh full exact-head validation required.
