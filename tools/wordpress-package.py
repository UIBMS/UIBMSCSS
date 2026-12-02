"""Deterministic experimental WordPress theme ZIP; no publication side effects."""
import argparse
import pathlib
import stat
import zipfile

STAMP = (1980, 1, 1, 0, 0, 0)
MODE = (stat.S_IFREG | 0o644) << 16


def build_zip(root, archive):
    root, archive = pathlib.Path(root), pathlib.Path(archive)
    if root.name != "uibms-reference" or root.is_symlink() or not root.is_dir():
        raise ValueError("Expected the generated uibms-reference theme directory")
    if archive.is_symlink() or archive.resolve().is_relative_to(root.resolve()):
        raise ValueError("ZIP must be a regular output outside the theme directory")
    members = []
    for file in root.rglob("*"):
        if file.is_symlink():
            raise ValueError("Symlinks are not permitted: " + str(file))
        if file.is_dir():
            continue
        if not file.is_file():
            raise ValueError("Nonregular theme member: " + str(file))
        name = root.name + "/" + file.relative_to(root).as_posix()
        if "\\" in name or any(ord(char) < 32 for char in name):
            raise ValueError("Unsafe ZIP member name: " + repr(name))
        members.append((name, file))
    if not members or not (root / "style.css").is_file():
        raise ValueError("Generated theme is incomplete")
    # Sort member names and normalize all metadata; do not copy source
    # filesystem timestamps, permissions, uid/gid, or directory entries.
    with zipfile.ZipFile(archive, "w") as z:
        for name, file in sorted(members):
            info = zipfile.ZipInfo(name, date_time=STAMP)
            info.create_system = 3
            info.external_attr = MODE
            z.writestr(info, file.read_bytes(), compress_type=zipfile.ZIP_DEFLATED,
                       compresslevel=9)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=pathlib.Path)
    parser.add_argument("archive", type=pathlib.Path)
    args = parser.parse_args()
    build_zip(args.source, args.archive)
