"""Prove deterministic ZIP metadata and safe input boundaries independently."""
import os
import pathlib
import runpy
import tempfile
import zipfile

build = runpy.run_path(str(pathlib.Path(__file__).resolve().parents[1] /
                           "tools/wordpress-package.py"))["build_zip"]
with tempfile.TemporaryDirectory() as tmp:
    base = pathlib.Path(tmp)
    first, second = [base / name / "uibms-reference" for name in ("first", "second")]
    members = {"style.css": b"/* Theme Name: fixture */\n",
               "assets/a.css": b"body{}\n", "templates/index.html": b"<main></main>\n"}
    for i, root in enumerate((first, second)):
        order = list(members) if i == 0 else list(reversed(members))
        for name in order:
            file = root / name
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_bytes(members[name])
            os.utime(file, (1600000000 + i * 86400, 1600000000 + i * 86400))
            file.chmod(0o600 if i == 0 else 0o755)
    a, b = base / "a.zip", base / "b.zip"
    build(first, a)
    build(second, b)
    assert a.read_bytes() == b.read_bytes(), "filesystem metadata changed ZIP bytes"
    with zipfile.ZipFile(a) as z:
        assert z.namelist() == sorted("uibms-reference/" + n for n in members)
        assert z.testzip() is None
        for info in z.infolist():
            assert info.date_time == (1980, 1, 1, 0, 0, 0)
            assert info.create_system == 3 and info.external_attr == 0o100644 << 16
            assert info.compress_type == zipfile.ZIP_DEFLATED
            assert not info.extra and not info.comment
            assert z.read(info) == members[info.filename.removeprefix("uibms-reference/")]

    def rejected(source, target):
        try:
            build(source, target)
        except ValueError:
            return
        raise AssertionError("Unsafe input accepted")

    rejected(first, first / "nested.zip")
    for target in (second / "style.css", second / "assets"):
        link = first / "linked"
        link.symlink_to(target, target_is_directory=target.is_dir())
        rejected(first, base / "invalid.zip")
        assert not (base / "invalid.zip").exists()
        link.unlink()
    rejected(base / "first", base / "invalid.zip")
print("PASS deterministic WordPress ZIP order, bytes, metadata and symlink rejection")
