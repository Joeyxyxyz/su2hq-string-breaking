"""extract_zip.py -- unpack a zip received from outside, refusing anything that is not a plain file tree.

Usage: python -I checks/extract_zip.py <zip> <dest_dir> <out_json>

<dest_dir> must not exist yet. Refused (nothing is written): an absolute member name, one with a '..'
part, a backslash or a NUL; two members that name the same path once normalised ('p/a', 'p/./a',
'p//a', a file 'p/x' and a folder 'p/x/'); a file that another member uses as a folder; a symlink or
any member that is neither a regular file nor a folder; an encrypted member. Files are written 0644
and folders, implicit ones included, 0755; zipfile checks every CRC32 while reading. <out_json> lists
each member's name, size, CRC32 and sha256.
"""

import hashlib
import json
import stat
import sys
import zipfile
from pathlib import Path, PurePosixPath


def main():
    if len(sys.argv) != 4:
        raise SystemExit(__doc__)
    src, dest, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    if dest.exists():
        raise SystemExit(f"REFUSED: {dest} exists; extract into a new folder")
    with zipfile.ZipFile(src) as z:
        infos = z.infolist()
        seen, files, bad = set(), set(), []
        for i in infos:
            p = PurePosixPath(i.filename)
            mode = i.external_attr >> 16
            raw = i.orig_filename                         # zipfile cuts i.filename at a NUL; the stored name
            if (p.is_absolute() or ".." in p.parts or "\\" in raw or "\0" in raw
                    or not p.parts or p.parts in seen):
                bad.append(f"{raw!r}: unsafe or duplicate name")
            elif mode and not (stat.S_ISREG(mode) or stat.S_ISDIR(mode)):
                bad.append(f"{i.filename!r}: not a regular file or folder (mode {oct(mode)})")
            elif i.flag_bits & 0x1:
                bad.append(f"{i.filename!r}: encrypted")
            seen.add(p.parts)
            if not i.is_dir():
                files.add(p.parts)
        for i in infos:                                   # a file another member puts something inside
            parts = PurePosixPath(i.filename).parts
            for k in range(1, len(parts)):
                if parts[:k] in files:
                    bad.append(f"{i.filename!r}: inside {'/'.join(parts[:k])!r}, which is a file")
        if bad:
            raise SystemExit("REFUSED: " + "; ".join(bad))
        dest.mkdir(parents=True)
        members = []
        for i in infos:
            target = dest.joinpath(*PurePosixPath(i.filename).parts)
            if i.is_dir():
                target.mkdir(parents=True, exist_ok=True)
                target.chmod(0o755)
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            data = z.read(i)                      # raises BadZipFile on a CRC mismatch
            with open(target, "xb") as f:
                f.write(data)
            target.chmod(0o644)
            members.append(dict(name=i.filename, size=i.file_size, crc32=f"{i.CRC:08x}",
                                sha256=hashlib.sha256(data).hexdigest()))
    for d in [dest, *dest.rglob("*")]:                    # folders made implicitly as parents too
        if d.is_dir():
            d.chmod(0o755)
    out.write_text(json.dumps(dict(zip=src.name, zip_sha256=hashlib.sha256(src.read_bytes()).hexdigest(),
                                   n_members=len(infos), n_files=len(members), files=members), indent=1))
    print(f"extracted {src.name}: {len(members)} files ({len(infos)} members), no unsafe member")


if __name__ == "__main__":
    main()
