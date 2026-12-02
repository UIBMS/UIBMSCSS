"""Check actual install ZIP identity and generated-file boundary."""
import hashlib
import pathlib
import sys
import zipfile

archive=pathlib.Path(sys.argv[1])
root=archive.parent/"uibms-reference"
required={"style.css","functions.php","appearance.php","builder.php","appearance.json","colors.php","colors.json",
    "geometry.php","geometry-editor.js","geometry.json","theme.json","LICENSE","sections.php","presets.php","headers.php","footers.php","templates.php","post-cards.php","archives.php","single-posts.php","blocks.php","block-catalogue.json","section-library.php","page-library.php","configuration-transfer.php",
    "assets/patterns/study-arch.svg","assets/patterns/study-orbit.svg","assets/patterns/study-horizon.svg","assets/patterns/study-grid.svg",
    "patterns/single-post-heading.php","patterns/single-post-discussion.php","templates/uibms-post-text.html",
    "patterns/post-card-classic.php","patterns/post-card-compact.php",
    "assets/css/uibms-builder.css","assets/js/uibms-builder.js","assets/css/split-workspace.css","assets/js/split-workspace.mjs",
    "templates/index.html","templates/page.html","templates/single.html","templates/uibms-sections.html","templates/uibms-canvas.html","parts/header.html","parts/footer.html",
    "parts/header-centered.html","parts/header-split.html","parts/header-multilevel.html","parts/header-vertical.html","parts/header-minimal.html","parts/footer-centered.html","parts/footer-columns.html",
    "templates/uibms-full-width.html","templates/uibms-sidebar-start.html","templates/uibms-sidebar-end.html","templates/uibms-sidebar-dual.html",
    "templates/home.html","templates/archive.html","templates/search.html","templates/404.html",
    *{"assets/css/"+x for x in ("uibms.min.css","uibms.wordpress.min.css","uibms.editor.min.css",
       "uibms.wordpress.editor.min.css","uibms.wordpress.layout.min.css","uibms.wordpress.layout.editor.min.css")}}
# WP-14: exact source file inventory, not a wildcard over generated ZIP contents.
pattern_source=pathlib.Path(__file__).resolve().parents[1]/"extensions/wordpress/theme/patterns"
sections=sorted(pattern_source.glob("section-*.php"))
assert len(sections)==49, len(sections)
required.update("patterns/"+p.name for p in sections)
page_patterns=sorted(pattern_source.glob("page-*.php"))
assert len(page_patterns)==12, len(page_patterns)
required.update("patterns/"+p.name for p in page_patterns)
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    names=[n for n in z.namelist() if not n.endswith("/")]
    assert len(names)==len(set(names))
    # WP-19: deterministic archive metadata and no directory/symlink entries.
    assert z.namelist()==names==sorted(names) and not z.comment
    for info in z.infolist():
        assert info.date_time==(1980,1,1,0,0,0) and info.create_system==3
        assert info.external_attr==0o100644<<16 and info.compress_type==zipfile.ZIP_DEFLATED
        assert not info.extra and not info.comment
    assert all(n.startswith("uibms-reference/") and ".." not in pathlib.PurePosixPath(n).parts for n in names)
    actual={n.removeprefix("uibms-reference/") for n in names}
    assert required==actual,(required-actual,actual-required)
    for n in names:
        assert z.read(n)==(archive.parent/n).read_bytes(),n
    assert b"Version: 0.0.4" in z.read("uibms-reference/style.css")
    assert b"Requires at least: 6.9" in z.read("uibms-reference/style.css")
    assert b"Requires PHP: 8.3" in z.read("uibms-reference/style.css")
    assert b".wp-block-" not in z.read("uibms-reference/assets/css/uibms.min.css")
print("Candidate ZIP verified:",archive.name,len(names),"files",hashlib.sha256(archive.read_bytes()).hexdigest())
