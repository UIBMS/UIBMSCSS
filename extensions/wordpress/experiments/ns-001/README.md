# NS-001 — PHP namespace migration (dev.8)

**Experimental, not approved for production or merge.** This branch does not replace the existing WordPress block-theme implementation in `extensions/wordpress/theme`.

## Baseline and reproduction

The current classic, Kadence-based UIBMS development theme was distributed separately as `uibms-0.1.0-dev.7.zip`. Its SHA-256 is `d7b089af58f978f7bc60362a381f2054a17fa825934159a4132db782c1b9da35`. The migration script refuses other inputs.

```sh
python3 extensions/wordpress/experiments/ns-001/migrate_php_namespace.py uibms-0.1.0-dev.7.zip uibms-0.1.0-dev.8.zip
unzip -t uibms-0.1.0-dev.8.zip
unzip -q uibms-0.1.0-dev.8.zip -d /tmp/uibms-ns001
find /tmp/uibms-ns001/uibms -name '*.php' -print0 | xargs -0 -n 1 php -l
```

The generated installation ZIP is distributed separately; the branch contains the reproducible transformation, not a second copy of the complete theme.

## Scope

- Theme-owned PHP namespaces, autoloading, Composer maps for theme classes, and the canonical `UIBMS\\uibms()` entry point.
- Restricted legacy class aliases and function forwarding; preserve existing hook callback identity where needed. Bind both old and new container IDs to the same instance.
- Leave global PHP control classes, existing function leaf names, bundled vendor namespaces, WordPress hooks, translation domain, database keys, CSS/JS and all assets unchanged.
- Preserve upstream GPL licensing and attribution, third-party integration symbols, Google Fonts, and featured image motion.
- No CSS caching, presentation prefix migration or database migration in this stage.

## Local validation

Development package comparison: 278 existing files modified (275 PHP files and three release/version files), one compatibility file added, 336 unchanged; no files removed. All assets byte-identical. PHP 8.4 syntax validation: 361 PHP files. Stubbed WordPress API bootstrap: 681 candidate assertions, 25 components and 157 registered hooks; normalized hook/component snapshot matched the baseline. Existing featured-image fixture: 275 assertions. External-communication cleanup fixture: 17 checks. ZIP integrity passed.

These are local fixture checks, not installed WordPress, production, or exact-head GitHub Actions validation. Full third-party compatibility is not established.

## Release gate

Before merging or promoting, install on an isolated WordPress instance; test both clean install and upgrade from dev.7, including admin, Customizer, Gutenberg, saved settings, frontend, Google Fonts, featured image motion and installed third-party integrations. Inspect PHP logs. Rollback by reinstalling the verified dev.7 ZIP; take a backup first. No namespace migration of stored settings is performed.
