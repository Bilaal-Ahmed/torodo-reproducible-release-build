
#!/usr/bin/env python3
"""Create a reproducible kathavan-api release artefact."""

import compileall
import gzip
import hashlib
import json
import os
import shutil
import sys
import tarfile

ROOT = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(ROOT, "dist")
STAGING = os.path.join(ROOT, "build", "staging")

SKIP_DIRS = {
    ".git", "dist", "build", "__pycache__",
    ".repro-tmp", ".venv", "venv", "node_modules"
}

SKIP_FILES = {".pyc", ".pyo"}

TIDY_EXTENSIONS = {".html", ".css", ".js"}

BUILT_AT = "2026-12-10T00:00:00+05:30"


def read_version():
    with open(os.path.join(ROOT, "VERSION"), encoding="utf-8") as f:
        return f.read().strip()


def syntax_check():
    """Check Python syntax without generating machine-specific pyc files."""
    for directory, dirnames, filenames in os.walk(
        os.path.join(ROOT, "src")
    ):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)

        for name in sorted(filenames):
            if name.endswith(".py"):
                path = os.path.join(directory, name)
                with open(path, encoding="utf-8") as f:
                    compile(f.read(), path, "exec")


def collect_files():
    found = []

    for directory, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = sorted(
            d for d in dirnames if d not in SKIP_DIRS
        )

        for name in sorted(filenames):
            if os.path.splitext(name)[1] in SKIP_FILES:
                continue

            path = os.path.join(directory, name)
            rel = os.path.relpath(path, ROOT).replace(os.sep, "/")

            # Exclude local-only configuration.
            if rel == "config/local-overrides.json":
                continue

            found.append(rel)

    return sorted(found)


def stage(files):
    if os.path.exists(STAGING):
        shutil.rmtree(STAGING)

    os.makedirs(STAGING, exist_ok=True)

    for rel in files:
        src = os.path.join(ROOT, *rel.split("/"))
        dst = os.path.join(STAGING, *rel.split("/"))

        os.makedirs(os.path.dirname(dst), exist_ok=True)

        if os.path.splitext(rel)[1] in TIDY_EXTENSIONS:
            with open(src, encoding="utf-8", newline=None) as fin:
                content = fin.read()

            content = "\n".join(
                line.rstrip() for line in content.splitlines()
            ) + "\n"

            with open(dst, "w", encoding="utf-8", newline="\n") as fout:
                fout.write(content)
        else:
            shutil.copyfile(src, dst)


def sha256_of(path):
    h = hashlib.sha256()

    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)

    return h.hexdigest()


def write_json(path, data):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, indent=2, sort_keys=True)
        f.write("\n")


def write_metadata(version, files):
    manifest_files = {
        rel: sha256_of(os.path.join(STAGING, *rel.split("/")))
        for rel in files
    }

    manifest = {"files": manifest_files}
    manifest_bytes = json.dumps(
        manifest, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")

    build_id = hashlib.sha256(
        version.encode("utf-8") + manifest_bytes
    ).hexdigest()

    info = {
        "name": "kathavan-api",
        "version": version,
        "built_at": BUILT_AT,
        "build_id": build_id,
        "builder": "reproducible-build",
        "python": "3.9+",
    }

    write_json(os.path.join(STAGING, "BUILD-INFO.json"), info)
    write_json(os.path.join(STAGING, "MANIFEST.json"), manifest)


def make_tarball(version, files):
    os.makedirs(DIST, exist_ok=True)

    prefix = f"kathavan-api-{version}"
    out = os.path.join(DIST, prefix + ".tar.gz")

    members = sorted(files + ["BUILD-INFO.json", "MANIFEST.json"])

    # Fix gzip metadata and compression level.
    with open(out, "wb") as raw:
        with gzip.GzipFile(
            filename="",
            mode="wb",
            fileobj=raw,
            mtime=0,
            compresslevel=9,
        ) as gz:
            with tarfile.open(
                fileobj=gz,
                mode="w",
                format=tarfile.USTAR_FORMAT,
            ) as tar:

                for rel in members:
                    src = os.path.join(STAGING, *rel.split("/"))
                    arcname = f"{prefix}/{rel}"

                    info = tarfile.TarInfo(name=arcname)
                    info.size = os.path.getsize(src)
                    info.mtime = 0
                    info.uid = 0
                    info.gid = 0
                    info.uname = ""
                    info.gname = ""
                    info.mode = 0o644

                    with open(src, "rb") as f:
                        tar.addfile(info, f)

    return out


def main():
    version = read_version()
    syntax_check()

    files = collect_files()
    stage(files)
    write_metadata(version, files)

    out = make_tarball(version, files)

    print(f"built {os.path.relpath(out, ROOT)}")
    print(f"sha256 {sha256_of(out)}")


if __name__ == "__main__":
    main()
