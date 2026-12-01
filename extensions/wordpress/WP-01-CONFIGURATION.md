# WP-01 — Global configuration foundation

**Scope:** existing native block theme and supplementary appearance option. No framework CSS, geometry formulas, public classes, default layout widths, templates, serialization, theme version, dependencies or release changes. WP-02 and unified builder remain separate.

## Authoritative property owners

The [handover](HANDOVER.md), [baseline ownership matrix](WP-00-BASELINE.md#4-property-ownership-and-wp-01-entry-contract), [architecture](../../docs/ARCHITECTURE.md) and [contributor instructions](../../AGENTS.md) govern every change. Native Global Styles, Font Library, templates, template parts, navigation, content and block attributes remain the sole owners of their supported authored settings. Existing PHP/JS input bridges read native values and project supported inputs at their owning component. No new geometry runtime, second Global Styles store, global CSS parser, derived-dimension persistence or public selectors.

The existing `uibms_reference_appearance` Settings API option is the sole supplementary site profile record. It contains IDs from the existing generated catalogue, never authored native color/spacing/typography settings, CSS strings, formulas or duplicated effective values. The generated catalogue and maintained CSS own preset definitions. Theme Auto is a real environment-mode preset, distinct from Automatic configuration mode.

## Version 1 record and mode semantics

| Stored state | Mode | Effective profile |
| --- | --- | --- |
| Axis absent | Inherit | Current site factory baseline; future nested scopes inherit owning parent |
| Axis value automatic | Automatic | Current factory preset, intentionally selected |
| Supported preset ID, even equal to factory | Custom (explicit preset) | That profile, independent of later default changes |

A new empty record is `{"_version":1}`. Example: `{"_version":1,"density":"automatic","shape":"soft"}`. No material, arbitrary custom CSS or native style values are added to the existing compiled enum catalogue. Actual user-defined preset definitions, additional native controls and arbitrary validated mathematical values remain WP-03/WP-05/WP-12. At the root Inherit and Automatic currently render the same factory profile; they are different editing intentions, not two CSS rules. Native property absence/reset and explicit custom values (including length-valued zero) remain native; derived geometry is automatic where the existing owning CSS and adapter allow it.

## Migration and editing

- Historical flat enum options read without a write, including legacy choices equal to factory values. Legacy records cannot reveal whether saved defaults were intentional; treat valid stored choices as explicit. Invalid historical fields are ignored on read.
- Only a successful explicit save migrates to v1 in the same option. Canonical writes are idempotent, including Settings API double sanitation. Previous theme versions read flat valid keys and fall back for absent/automatic axes. Test read-only rollback/reupgrade. Saving using an old version can lose newer mode intent because its sanitizer rewrites the flat record; do not promise backward editing fidelity.
- Existing administrator page retains the eight preset selectors and Settings API capabilities/nonces. Minimal per-axis mode intent uses native selects: keep/change preset, inherit, automatic, explicitly pin. Unchanged form values do not materialize defaults; resets remove only chosen supplementary overrides. No new builder runtime.
- Reject invalid enum/mode/version/unknown property, stale form revision or malformed requests; retain stored data and use a native settings error. Revision compares last-read state; it is not a cross-request database transaction or the future comprehensive concurrency/history system. Unknown future versions are not interpreted or overwritten; render safe factory fallbacks and disable the older form. Existing WordPress capabilities and nonce verification remain essential.
- Native Global Styles, templates, content and authored native zero/reset/unsupported values are not migrated or rewritten. Existing native geometry/color and editor parity suites continue to test their actual ownership.

## Evidence and acceptance

`tests/wordpress-configuration.php` runs pure version/mode/migration/validation cases against the generated catalogue as part of installed appearance test. The existing appearance test additionally checks actual Settings API writes, sparse records, automatic/explicit factory mode distinction, inherited removal, malformed and stale form requests, reset, front/editor and local context. Existing native capability/nonce, color, typography and explicit zero geometry checks remain unchanged. The ZIP lifecycle test additionally verifies legacy raw-option preservation before save, explicit migration, native record byte identity, versioned read-only rollback/reupgrade and independent reset. This retains v0.0.4 experimental package and current WP 6.9/PHP 8.3 coverage.

CI-001 must select the WordPress package, adapter and installed suites; no core/website browser validation is required for isolated WordPress changes. Both exact-head gates must pass. Historical results cannot establish WP-01 acceptance. Keep the approved 245-row baseline intact as historical evidence; this batch addresses P1-16 and P10-06/07/08/09/10 only in the present supported owner scope. Complete template/pattern/builders and custom properties remain future closure work. No AAA certification or public distribution claim.

## WP-05 follow-up

[WP-05](WP-05-CONTROLS.md) extends the same option with a v2 named preset library only when definitions exist; ordinary v1 records and all existing native owners remain. The original v1 contract above is historical. New reset semantics preserve definitions while removing active selections.
