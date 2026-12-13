"""Convert a video to .mkv without re-encoding.

Usage:
    python code/convert_to_mkv.py <input> <output.mkv>

Meant to be called by `datalad run`, which records this exact command,
its input and its output in the commit:

    datalad run -i <input> -o <output.mkv> "python code/convert_to_mkv.py {inputs} {outputs}"

- `-c copy`: only the container changes (e.g. avi -> mkv), nothing is
  re-encoded, so it takes seconds.
- `-fflags +bitexact`: without it, ffmpeg writes a random ID into every mkv,
  so two identical runs give different files. With it, the same input always
  gives the same output, byte for byte, and `datalad rerun` can prove it.

Requires ffmpeg on the PATH (`ffmpeg -version` to check).
"""

import shutil
import subprocess
import sys


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    src, dst = sys.argv[1], sys.argv[2]
    if not dst.endswith(".mkv"):
        sys.exit(f"output must be a .mkv file, got '{dst}'")
    if shutil.which("ffmpeg") is None:
        sys.exit("ffmpeg not found: install it and make sure it is on the PATH")

    cmd = ["ffmpeg", "-v", "error", "-y", "-i", src, "-c", "copy", "-fflags", "+bitexact", dst]
    print(" ".join(cmd))
    return subprocess.run(cmd).returncode


if __name__ == "__main__":
    sys.exit(main())
