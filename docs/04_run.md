# 4. Convert with `datalad run`

The dataset follows a naming convention, checked automatically on GitHub:

```
<Title>.<Year>.<Resolution>.mkv           Sintel.2010.1080p.mkv
<Title>.<Year>.<Resolution>.<lang>.srt    Sintel.2010.1080p.fr.srt
```

We convert `sourcedata/big_buck_bunny_480p_stereo.avi` to `Big.Buck.Bunny.2008.480p.mkv`.
`datalad run` runs the command and saves the result, recording in the commit the exact command, its inputs and its outputs.

Requires [ffmpeg](https://ffmpeg.org/download.html) (`ffmpeg -version` to check).

## The conversion script

The conversion is done by a script that is part of the dataset, [`code/convert_to_mkv.py`](https://github.com/DynoBaLL/datalad-workshop/blob/master/code/convert_to_mkv.py). It runs:

```
ffmpeg -v error -y -i <input> -c copy -fflags +bitexact <output.mkv>
```

- `-c copy`: only the container changes (avi → mkv). Nothing is re-encoded, so it takes seconds.
- `-fflags +bitexact`: without it, ffmpeg writes a random ID into every mkv, so two identical runs give different files. With it, the same input always gives the same output, byte for byte.

Keeping the code in the dataset means the provenance record points to code that is versioned with the data: the commit says *which* version of the script made the file.

## Convert

From the main dataset (not from `sourcedata/`):

```bash
datalad run -m "Convert Big Buck Bunny to mkv with the naming convention" \
  -i sourcedata/big_buck_bunny_480p_stereo.avi \
  -o Big.Buck.Bunny.2008.480p.mkv \
  "python code/convert_to_mkv.py {inputs} {outputs}"
```

In PowerShell, replace the trailing `\` with a backtick `` ` ``, or put everything on one line.

- `-i`: input. DataLad downloads it first (`datalad get`) if it is not present, even inside a subdataset.
- `-o`: output. DataLad unlocks it, so it can be overwritten, and saves it afterwards.
- `{inputs}` / `{outputs}`: replaced by the paths given with `-i` / `-o`.

`datalad run` refuses to start if the dataset has unsaved changes: `datalad status` must be clean.

## Look at the provenance

```bash
git log -2
```

The `[DATALAD RUNCMD]` commit contains the command as JSON:

```
[DATALAD RUNCMD] Convert Big Buck Bunny to mkv with the naming convention
=== Do not change lines below ===
{
 "cmd": "python code/convert_to_mkv.py {inputs} {outputs}",
 "exit": 0,
 "inputs": ["sourcedata/big_buck_bunny_480p_stereo.avi"],
 "outputs": ["Big.Buck.Bunny.2008.480p.mkv"],
 ...
}
```

The full chain is now recorded: the `.mkv` was made by `code/convert_to_mkv.py` from the `.avi`, which was extracted from a zip, which was downloaded from blender.org.

## Reproduce with `datalad rerun`

`datalad rerun` reads that record, gets the inputs, and runs the same command again.
Use it to check that a result is reproducible, or to regenerate the output after the input or the script changed.

```bash
datalad rerun <hash of the [DATALAD RUNCMD] commit>
```

If the output is identical, there is nothing to save and no new commit is made:

```
action summary:
  get (notneeded: 3)
  run (ok: 1)
  save (notneeded: 2)
```

`save (notneeded)` is the proof: the same input and command produced exactly the same file.

!!! note "Windows"
    If the top commit in `git log` is `git-annex adjusted branch`, use the hash of the `[DATALAD RUNCMD]` commit below it: `datalad rerun HEAD` would report "No run commits found".

## Publish and open a pull request

```bash
datalad push --to origin -r
```

`-r` (recursive) pushes the subdataset first, then the main dataset:

1. `sourcedata`: your branch goes to the `datalad-workshop-sourcedata` repository. Its `.avi` is not uploaded: it can always be downloaded again from blender.org.
2. The main dataset: `origin` depends on `s3` (see [Install](02_install.md#prepare-for-pushing)), so the `.mkv` content is uploaded to S3 first, then your branch goes to GitHub.

The subdataset branch must be pushed: the main dataset only records its commit hash, and without that commit on GitHub nobody else could install your version of `sourcedata`.

Check:

```bash
git annex whereis Big.Buck.Bunny.2008.480p.mkv
```

It should now list `[s3]` too.

Open the pull request on GitHub: https://github.com/DynoBaLL/datalad-workshop/compare/master...<yourname>-bunny

It shows your commits: `Add Big Buck Bunny avi to sourcedata` (the subdataset now points to a new commit) and `[DATALAD RUNCMD] Convert ...`.
The **Check file names** action runs on it and should pass. Try renaming the mkv to something like `big_buck_bunny.mkv`, save, push, and watch it fail.
