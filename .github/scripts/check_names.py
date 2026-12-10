"""Check that movie and subtitle files follow the naming convention.

    <Title>.<Year>.<Resolution>.mkv          e.g. Sintel.2010.1080p.mkv
    <Title>.<Year>.<Resolution>.<lang>.srt   e.g. Sintel.2010.1080p.fr.srt

- Title: one or more dot-separated words, each starting with a capital or a digit
- Year: 4 digits, between 1888 (first film) and next year
- Resolution: 480p, 576p, 720p, 1080p or 2160p
- lang: ISO 639-1 two-letter code, lowercase (en, fr, de, ...)
- every .srt must have a matching .mkv

Files under sourcedata/ (original, unconverted material) are not checked.

Only file names are checked (via `git ls-files`), so annexed content does not
need to be downloaded.
"""

import datetime
import re
import subprocess
import sys
from pathlib import PurePosixPath

RESOLUTIONS = {"480p", "576p", "720p", "1080p", "2160p"}
LANGUAGES = {
    "ar", "cs", "da", "de", "el", "en", "es", "fi", "fr", "he", "hi", "hu",
    "id", "it", "ja", "ko", "nl", "no", "pl", "pt", "ro", "ru", "sv", "th",
    "tr", "uk", "vi", "zh",
}
MIN_YEAR, MAX_YEAR = 1888, datetime.date.today().year + 1

TITLE = r"(?P<title>[A-Z0-9][A-Za-z0-9]*(?:\.[A-Z0-9][A-Za-z0-9]*)*)"
BASE = TITLE + r"\.(?P<year>\d{4})\.(?P<res>\d{3,4}p)"
MOVIE_RE = re.compile(BASE + r"\.mkv")
SUB_RE = re.compile(BASE + r"\.(?P<lang>[a-z]{2})\.srt")

# Other formats we reject, to steer people towards .mkv / .srt
OTHER_VIDEO = {".mp4", ".avi", ".mov", ".wmv", ".mk"}
OTHER_SUBS = {".sub", ".ass", ".ssa", ".vtt"}


def check_common(m):
    errors = []
    year = int(m["year"])
    if not MIN_YEAR <= year <= MAX_YEAR:
        errors.append(f"year {year} outside {MIN_YEAR}-{MAX_YEAR}")
    if m["res"] not in RESOLUTIONS:
        errors.append(f"resolution '{m['res']}' not in {sorted(RESOLUTIONS)}")
    return errors


def main():
    files = subprocess.run(
        ["git", "ls-files"], capture_output=True, text=True, check=True
    ).stdout.splitlines()

    errors, movies, subs = {}, set(), []
    for path in files:
        if path.startswith("sourcedata/"):
            continue
        name = PurePosixPath(path).name
        suffix = PurePosixPath(name).suffix.lower()

        if suffix == ".mkv":
            m = MOVIE_RE.fullmatch(name)
            if not m:
                errors[path] = ["does not match <Title>.<Year>.<Resolution>.mkv"]
                continue
            problems = check_common(m)
            if problems:
                errors[path] = problems
            movies.add(str(PurePosixPath(path).parent / f"{m['title']}.{m['year']}.{m['res']}.mkv"))
        elif suffix == ".srt":
            m = SUB_RE.fullmatch(name)
            if not m:
                errors[path] = ["does not match <Title>.<Year>.<Resolution>.<lang>.srt"]
                continue
            problems = check_common(m)
            if m["lang"] not in LANGUAGES:
                problems.append(f"language '{m['lang']}' is not a known ISO 639-1 code")
            if problems:
                errors[path] = problems
            subs.append((path, str(PurePosixPath(path).parent / f"{m['title']}.{m['year']}.{m['res']}.mkv")))
        elif suffix in OTHER_VIDEO:
            errors[path] = [f"'{suffix}' videos are not allowed, use .mkv"]
        elif suffix in OTHER_SUBS:
            errors[path] = [f"'{suffix}' subtitles are not allowed, use .srt"]

    for path, movie in subs:
        if movie not in movies:
            errors.setdefault(path, []).append(f"no matching movie '{PurePosixPath(movie).name}'")

    checked = len(movies) + len(subs)
    if errors:
        for path, problems in sorted(errors.items()):
            for p in problems:
                # GitHub annotation: shows up on the file in the PR / run summary
                print(f"::error file={path}::{p}")
                print(f"  FAIL {path}: {p}")
        print(f"\n{len(errors)} file(s) with naming problems.")
        return 1
    print(f"OK: {checked} file(s) follow the naming convention.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
