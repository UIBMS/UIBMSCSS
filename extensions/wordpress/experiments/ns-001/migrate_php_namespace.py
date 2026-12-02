#!/usr/bin/env python3
"""NS-001 phase 1: transform the exact dev.7 ZIP, preserving persistent/UI identifiers."""
import hashlib, pathlib, re, sys, zipfile

BASE_SHA = 'd7b089af58f978f7bc60362a381f2054a17fa825934159a4132db782c1b9da35'
OLD, NEW = '0.1.0-dev.7', '0.1.0-dev.8'
VENDOR = ('lucatume', 'StellarWP', 'Psr', 'Composer')
NS = re.compile(r'^namespace (Kadence(?:\\\w+)*);', re.M)
CLASS = re.compile(r'^\s*(?:(?:abstract|final)\s+)?(?:class|interface|trait)\s+([A-Za-z_]\w*)\b', re.M)
FUNC = re.compile(r'^\s*function\s+(\w+)\s*(\([^\n]*?\))\s*(:\s*[\w\\]+)?\s*\{', re.M)
REF = re.compile(r'(?<![\w])Kadence(\\+)(?!' + '|'.join(x + r'\b' for x in VENDOR) + r')(?=\w)')
HOOK = re.compile(r'\b(?:add|remove|has)_(?:action|filter)\s*\(')

def migrate(files):
    classes, funcs = {}, {}
    for path, data in sorted(files.items()):
        if not path.endswith('.php') or path.startswith('vendor/'):
            continue
        s = data.decode('utf-8'); n = NS.search(s)
        if not n:
            continue
        for name in CLASS.findall(s):
            key = n[1] + '\\' + name
            assert key not in classes, key
            classes[key] = path
        if path in ('inc/functions.php', 'inc/template-hooks.php', 'inc/class-local-gfonts.php', 'inc/uibms-layout.php', 'inc/uibms-featured-image.php') or path.startswith('inc/template-functions/'):
            for name, sig, ret in FUNC.findall(s):
                assert not any(x in sig for x in ('&', '...', '\\')), (path, name, sig)
                key = n[1] + '\\' + name
                assert key not in funcs, key
                funcs[key] = (name, sig, ret)
    assert len(classes) == 88 and len(funcs) == 85, (len(classes),len(funcs))
    for path, data in sorted(files.items()):
        if not path.endswith('.php') or path.startswith('vendor/'):
            continue
        s = data.decode('utf-8'); old = s
        s = NS.sub(lambda m: 'namespace ' + m[1].replace('Kadence','UIBMS',1) + ';', s)
        lines = []
        for line in s.splitlines(keepends=True):
            # Keep established WordPress string callback identities, including remove_action.
            if HOOK.search(line):
                def replace(m):
                    tail = re.match(r'\w+', line[m.end():])
                    return m[0] if tail and ('Kadence\\' + tail[0]) in funcs else 'UIBMS' + m[1]
                line = REF.sub(replace, line)
            else:
                line = REF.sub(lambda m: 'UIBMS' + m[1], line)
            lines.append(line)
        s = ''.join(lines)
        if path == 'inc/class-theme.php':
            assert s.count("$namespace = 'Kadence';") == 1
            s = s.replace("$namespace = 'Kadence';", "$namespace = 'UIBMS';")
        if path == 'src/Container.php':
            anchor = '\t\t$this->container->singleton( self::class, $this );'
            assert s.count(anchor) == 1
            s = s.replace(anchor, anchor + "\n\t\t$this->container->singleton( 'Kadence\\\\Container', $this );", 1)
        if path == 'inc/functions.php':
            assert s.count('function kadence(): Template_Tags {') == 1
            s = s.replace('function kadence(): Template_Tags {', 'function uibms(): Template_Tags {', 1)
            anchor = '\treturn $theme->template_tags();\n}\n'
            assert s.count(anchor) == 1
            s = s.replace(anchor, anchor + '\n/** Legacy leaf name; use uibms() for new code. */\nfunction kadence(): Template_Tags {\n\treturn uibms();\n}\n', 1)
        if path == 'functions.php':
            assert s.count("call_user_func( 'UIBMS\\kadence' );") == 1
            s = s.replace("call_user_func( 'UIBMS\\kadence' );", "require get_template_directory() . '/inc/uibms-php-compat.php';\ncall_user_func( 'UIBMS\\uibms' );\n\\UIBMS\\register_loaded_legacy_php_aliases();")
            s = s.replace(OLD,NEW)
        if s != old:
            files[path] = s.encode('utf-8')
    # Composer is authoritative. Rename only theme-owned src entries, not scoped vendor libraries.
    for name in ('autoload_classmap.php', 'autoload_static.php', 'autoload_psr4.php'):
        path = 'vendor/vendor-prefixed/composer/' + name
        s = files[path].decode('utf-8'); lines = []
        for line in s.splitlines(keepends=True):
            if '/src/' in line and ('/../../..' in line or '$baseDir' in line):
                line = line.replace("'Kadence\\\\", "'UIBMS\\\\", 1)
            if line.strip().startswith("'Kadence\\\\' =>"):
                if '=> 8,' in line:
                    line = '' # moved to the U prefix bucket below
                else:
                    line = line.replace("'Kadence\\\\'", "'UIBMS\\\\'", 1)
            lines.append(line)
        s = ''.join(lines)
        if name == 'autoload_static.php':
            anchor = '    );\n\n    public static $prefixDirsPsr4'
            assert s.count(anchor) == 1
            s = s.replace(anchor, "        'U' =>\n        array (\n            'UIBMS\\\\' => 6,\n        ),\n" + anchor,1)
        files[path] = s.encode('utf-8')
    # Explicit, restricted class aliases and signature-preserving function forwarders.
    compat = ["<?php\n/** NS-001 transitional PHP compatibility. GPL-3.0-or-later. */\nnamespace UIBMS;\n\nfunction legacy_php_class_map(): array {\n\treturn [\n"]
    for key in sorted(classes):
        compat.append("\t\t'%s' => '%s',\n" % (key.lower().replace('\\','\\\\'),key.replace('Kadence','UIBMS',1).replace('\\','\\\\')))
    compat.append("\t];\n}\n\nfunction legacy_php_symbol_loaded( string $name ): bool {\n\treturn class_exists( $name, false ) || interface_exists( $name, false ) || trait_exists( $name, false );\n}\n\nfunction register_legacy_php_alias( string $name ): void {\n\t$target = legacy_php_class_map()[ strtolower( $name ) ] ?? null;\n\tif ( $target && ! legacy_php_symbol_loaded( $name ) && ( class_exists( $target ) || interface_exists( $target ) || trait_exists( $target ) ) && ! legacy_php_symbol_loaded( $name ) ) {\n\t\tclass_alias( $target, $name, false );\n\t}\n}\n\nspl_autoload_register( __NAMESPACE__ . '\\\\register_legacy_php_alias', true, true );\n\nfunction register_loaded_legacy_php_aliases(): void {\n\tforeach ( legacy_php_class_map() as $old => $new ) {\n\t\tif ( legacy_php_symbol_loaded( $new ) && ! legacy_php_symbol_loaded( $old ) ) {\n\t\t\tclass_alias( $new, $old, false );\n\t\t}\n\t}\n}\n\nnamespace Kadence;\n\n// Legacy function strings are retained for registered WordPress callback identity.\n")
    for key,(name,sig,ret) in sorted(funcs.items()):
        ret = ret.replace('Template_Tags', '\\UIBMS\\Template_Tags')
        compat.append("if ( ! function_exists( __NAMESPACE__ . '\\\\%s' ) && function_exists( 'UIBMS\\\\%s' ) ) {\n\tfunction %s%s%s { return \\UIBMS\\%s( ...func_get_args() ); }\n}\n" % (name,name,name,sig,ret,name))
    files['inc/uibms-php-compat.php'] = ''.join(compat).encode('utf-8')
    for path in ('style.css','readme.txt'):
        s = files[path].decode('utf-8'); assert OLD in s
        files[path] = s.replace(OLD,NEW,1).encode('utf-8')
    files['UIBMS-CHANGES.md'] += b'\n# 0.1.0-dev.8 - NS-001 phase 1\n\nTheme-owned PHP declarations and references now use UIBMS. New UIBMS\\uibms() bootstrap; legacy leaf names, hook callback identities and explicit compatibility aliases retained. Authoritative Composer maps updated for theme-owned src classes only. Bundled vendor namespace, global control classes, database keys, translation domain, assets, styling, third-party integration symbols, and licensing stay unchanged. No database migration or CSS engine changes. Installed WordPress validation required before release.\n'
    return classes, funcs

def main():
    source, output = map(pathlib.Path, sys.argv[1:3])
    assert hashlib.sha256(source.read_bytes()).hexdigest() == BASE_SHA, 'Expected exact dev.7 baseline'
    with zipfile.ZipFile(source) as z:
        files = {i.filename[len('uibms/'):]: z.read(i) for i in z.infolist() if not i.is_dir() and i.filename.startswith('uibms/')}
    original = files.copy(); classes, funcs = migrate(files)
    with zipfile.ZipFile(output, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for path, data in sorted(files.items()):
            z.writestr('uibms/' + path, data)
    print('Classes:',len(classes),'Function forwarders:',len(funcs),'Changed:',sum(original[k]!=files[k] for k in original),'Added:',len(files)-len(original),'Unchanged:',sum(original[k]==files[k] for k in original))

if __name__ == '__main__':
    main()
