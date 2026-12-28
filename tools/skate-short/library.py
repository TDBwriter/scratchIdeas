"""Where the clip tools read and write: the user's video library (decided December 3, 2026).

Steam saves its clips into the user's Videos folder, and the originals stay there. The library
is a folder beside them (545R-LoChrome) that holds a _Templates folder:

  545R-LoChrome/                       the canon: the uploaded versions, put here by the user
  545R-LoChrome/_Finals/               finished renders, ready to upload
  545R-LoChrome/_Templates/            the template, the approved loading screens, the chosen
                                       voice line, the LUT
  545R-LoChrome/_Versions and tests/   everything else the tools make: checks, cuts, kits, drafts

Finished Shorts and Videos are named in sequence (decided December 8, 2026): the library's prefix
(545R, the part of its name before the first dash), the series, then a three-digit number counting
up within the series: 545R-Gangers-001, 545R-StreetVignette-001, 545R-StreetVignette-002.
next_final() gives the next free name, counting what's in _Finals and at the top level.

A tool finds the library from the clip it's given: a folder above the clip that holds _Templates
(the clip is in the library), else one beside the clip that does (the clip is in Videos). With
no library, everything goes beside the clip, as before.
"""
import re
import sys
from pathlib import Path

TEMPLATES, FINALS, WORK = "_Templates", "_Finals", "_Versions and tests"


def find(video):
    """The library for this clip, or None."""
    p = Path(str(video).rstrip("/\\")).resolve()
    folder = p.parent
    for d in [folder, *folder.parents]:
        if (d / TEMPLATES).is_dir():
            return d
    try:
        found = sorted(c for c in folder.iterdir() if c.is_dir() and (c / TEMPLATES).is_dir())
    except OSError:
        return None
    if len(found) > 1:
        raise SystemExit(f"more than one library beside {p.name}: {', '.join(c.name for c in found)}. "
                         "Move the clip into the one it belongs to.")
    return found[0] if found else None


def _inside(path, folder):
    try:
        path.relative_to(folder)
        return True
    except ValueError:
        return False


def work_dir(video):
    """Where a tool puts what it makes from this clip on the way: beside the clip if it's already
    among the versions and tests, else in the library's versions and tests, else beside the clip."""
    p = Path(str(video).rstrip("/\\")).resolve()
    lib = find(p)
    if lib is None or _inside(p.parent, lib / WORK):
        return p.parent
    d = lib / WORK
    d.mkdir(exist_ok=True)
    return d


def finals_dir(video):
    """Where a tool puts a finished render: the library's _Finals, else beside the clip."""
    p = Path(str(video).rstrip("/\\")).resolve()
    lib = find(p)
    if lib is None:
        return p.parent
    d = lib / FINALS
    d.mkdir(exist_ok=True)
    return d


def template(video, name):
    """The template file in the library's _Templates, or None."""
    lib = find(video)
    if lib is not None and (lib / TEMPLATES / name).exists():
        return lib / TEMPLATES / name
    return None


def sources(video):
    """Folders to look in for the user's original clips: the clip's own, then the folder Steam
    saves to (the one holding the library)."""
    p = Path(str(video).rstrip("/\\")).resolve()
    out = [p.parent]
    lib = find(p)
    if lib is not None and lib.parent not in out:
        out.append(lib.parent)
    return out


def prefix(lib):
    """The library's prefix for finished files: 545R for 545R-LoChrome."""
    return Path(lib).name.split("-", 1)[0]


def next_final(video, series, number=None):
    """The next name in a series, in the library's _Finals: <prefix>-<series>-<NNN>.mp4, one past the
    highest number in _Finals and at the library's top level (the canon). None with no library.
    With number, that number instead (a redo replacing its own file)."""
    if not re.fullmatch(r"[A-Za-z0-9]+", series or ""):
        raise SystemExit(f"a series is letters and digits only, like Gangers or StreetVignette; got '{series}'")
    lib = find(video)
    if lib is None:
        return None
    pre = prefix(lib)
    if number is not None:
        return finals_dir(video) / f"{pre}-{series}-{int(number):03d}.mp4"
    pat = re.compile(rf"{re.escape(pre)}-{re.escape(series)}-(\d+)", re.IGNORECASE)
    nums = [int(m.group(1)) for d in (lib, lib / FINALS) if d.is_dir()
            for f in d.iterdir() if f.is_file() and (m := pat.match(f.name))]
    return finals_dir(video) / f"{pre}-{series}-{max(nums, default=0) + 1:03d}.mp4"


if __name__ == "__main__":
    # python library.py next "<clip>" <series>  ->  the path the next finished file in that series takes
    if len(sys.argv) == 4 and sys.argv[1] == "next":
        out = next_final(sys.argv[2], sys.argv[3])
        print(out if out else "no library found for that clip")
    else:
        print('usage: python library.py next "<clip>" <series>')
