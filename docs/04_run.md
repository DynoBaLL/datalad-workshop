# 4. Add it the DataLad way

Branch: [`bunny-run`](https://github.com/DynoBaLL/datalad-workshop/tree/bunny-run)

We add Big Buck Bunny again, and this time the dataset records everything: where the movie comes from, and how the `.mkv` was made from it.
Each section below is one or two commits of the branch:

| Section | Commits |
|---|---|
| [Add the conversion script](#add-the-conversion-script) | `Add code/convert_to_mkv.py: avi to mkv without re-encoding` |
| [Download the movie](#download-the-movie) | `Download Big Buck Bunny 480p avi from blender.org`, `[DATALAD] Added content extracted from archive ...` |
| [Convert with `datalad run`](#convert-with-datalad-run) | `[DATALAD RUNCMD] Convert Big Buck Bunny to mkv with the naming convention` |

Requires [ffmpeg](https://ffmpeg.org/download.html) (`ffmpeg -version` to check).

## Create a branch

```bash
git checkout -b bunny-run master
```

On Windows, then run `git annex adjust --unlock`, as in [Add a file by hand](03_edit.md#create-a-branch).

## Add the conversion script

The conversion is done by a script that is part of the dataset: copy [`code/convert_to_mkv.py`](https://github.com/DynoBaLL/datalad-workshop/blob/bunny-run/code/convert_to_mkv.py) into a `code/` folder and save it:

```bash
datalad save -m "Add code/convert_to_mkv.py: avi to mkv without re-encoding" code/convert_to_mkv.py
```

It is a text file, so it goes to git. It runs:

```
ffmpeg -v error -y -i <input> -c copy -fflags +bitexact <output.mkv>
```

Keeping the code in the dataset means the provenance record (below) points to code that is versioned with the data.

## Download the movie

!!! note "Windows: install 7-Zip first"
    DataLad unpacks archives with 7-Zip. Without it, `datalad download-url --archive` (below) and getting a file extracted from an archive (`datalad get`, `datalad run`, `datalad rerun`) fail on Windows with `a bytes-like object is required, not 'str'`.

    ```powershell
    winget install 7zip.7zip
    ```

    Then put it on the PATH of your terminal (again in every new terminal, or add `C:\Program Files\7-Zip` to your PATH in the Windows settings):

    **PowerShell**

    ```powershell
    $env:Path = "C:\Program Files\7-Zip;$env:Path"
    ```

    **Git Bash**

    ```bash
    export PATH="/c/Program Files/7-Zip:$PATH"
    ```

    `7z` should now print its version.

Original material goes into `sourcedata/`, separate from what is derived from it. Instead of downloading the movie by hand, let DataLad download it there:

```bash
mkdir sourcedata
cd sourcedata
datalad download-url --archive -m "Download Big Buck Bunny 480p avi from blender.org" \
  https://download.blender.org/peach/bigbuckbunny_movies/big_buck_bunny_480p_stereo.avi.zip
cd ..
```

In PowerShell, replace the trailing `\` with a backtick `` ` ``, or put everything on one line.

`download-url` downloads the zip, saves it, and records its URL. `--archive` then unpacks it, saves the `.avi`, and deletes the zip:

```bash
git log --oneline -2
```

```
... [DATALAD] Added content extracted from archive sourcedata/big_buck_bunny_480p_stereo.avi.zip
... Download Big Buck Bunny 480p avi from blender.org
```

!!! note "Why `cd sourcedata` and no `-O`"
    Without `-O`, the file is saved in the current folder under its name from the URL. `-O sourcedata/` from the top of the dataset looks equivalent but, on Windows, DataLad reads it as a file name and saves `sourcedata.avi.zip` next to the folder.

Where does the content come from now?

```bash
git annex whereis sourcedata/big_buck_bunny_480p_stereo.avi
```

```
whereis sourcedata/big_buck_bunny_480p_stereo.avi (2 copies)
    ... -- [datalad-archives]
    ... -- <you>@<your computer>:... [here]

  datalad-archives: dl+archive:MD5E-s156506238--....avi.zip#path=big_buck_bunny_480p_stereo.avi&size=156506028
```

Two copies: yours (`[here]`), and "inside the zip" (`datalad-archives`), which DataLad knows how to download from blender.org.
Anyone can `datalad get` it, even if no copy is uploaded anywhere: DataLad downloads and unpacks the zip for them.

The zip itself is annexed content too, with its own key: the `MD5E-...avi.zip` part of the `dl+archive:` line. Its URL is recorded on that key, so ask `whereis` about the key instead of a file:

```bash
git annex whereis --key MD5E-s156506238--a7f9aa813d65e77b3f8993b439892f27.avi.zip
```

```
whereis MD5E-s156506238--a7f9aa813d65e77b3f8993b439892f27.avi.zip (1 copy)
    00000000-0000-0000-0000-000000000001 -- web

  web: https://download.blender.org/peach/bigbuckbunny_movies/big_buck_bunny_480p_stereo.avi.zip
```

The zip has no local copy (`--archive` deleted it), only the `web` location: the blender.org URL given to `download-url`.

## Convert with `datalad run`

The dataset follows a naming convention, checked automatically on GitHub:

```
<Title>.<Year>.<Resolution>.mkv           Sintel.2010.1080p.mkv
<Title>.<Year>.<Resolution>.<lang>.srt    Sintel.2010.1080p.fr.srt
```

`datalad run` runs a command and saves the result, recording in the commit the exact command, its inputs and its outputs:

```bash
datalad run -m "Convert Big Buck Bunny to mkv with the naming convention" \
  -i sourcedata/big_buck_bunny_480p_stereo.avi \
  -o Big.Buck.Bunny.2008.480p.mkv \
  "python code/convert_to_mkv.py {inputs} {outputs}"
```

- `-i`: input. DataLad downloads it first (`datalad get`) if it is not present.
- `-o`: output. DataLad unlocks it, so it can be overwritten, and saves it afterwards.
- `{inputs}` / `{outputs}`: replaced by the paths given with `-i` / `-o`.

`datalad run` refuses to start if the dataset has unsaved changes: `datalad status` must be clean.

### Look at the provenance

```bash
git log -1
```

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

### Reproduce with `datalad rerun`

`datalad rerun` reads that record, gets the inputs, and runs the same command again.
Use it to check that a result is reproducible, or to regenerate the output after the input or the script changed.

```bash
datalad rerun <hash of the [DATALAD RUNCMD] commit>
```

If the output is identical, there is nothing to save and no new commit is made:

```
action summary:
  get (notneeded: 1)
  run (ok: 1)
  save (notneeded: 1)
```

`save (notneeded)` is the proof: the same input and command produced exactly the same file.

!!! note "Windows"
    If the top commit in `git log` is `git-annex adjusted branch`, use the hash of the `[DATALAD RUNCMD]` commit below it: `datalad rerun HEAD` would report "No run commits found".

## Publish

```bash
datalad push --to origin
```

`origin` depends on `s3` (see [Setup](01_setup.md#add-github)), so the content of the `.avi` and the `.mkv` is uploaded to S3 first, then the branch goes to GitHub.

The `.avi` now has three locations:

```bash
git annex whereis sourcedata/big_buck_bunny_480p_stereo.avi
```

```
whereis sourcedata/big_buck_bunny_480p_stereo.avi (3 copies)
    ... -- <you>@<your computer>:... [here]
    ... -- [datalad-archives]
    ... -- [s3]

  datalad-archives: dl+archive:MD5E-s156506238--....avi.zip#path=big_buck_bunny_480p_stereo.avi&size=156506028
```

- `[here]`: your copy.
- `[datalad-archives]`: inside the zip on blender.org.
- `[s3]`: the copy you just uploaded.

`datalad get` tries them one after the other: if blender.org is down, or the file is removed from it one day, the `.avi` still comes from S3.

Open a pull request from `bunny-run` to `master`. This time **Check file names** passes: the new movie is `Big.Buck.Bunny.2008.480p.mkv`, and files inside `sourcedata/` are not checked.

## Compared to `bunny`

| | `bunny` | `bunny-run` |
|---|---|---|
| Where the movie comes from | Not recorded | blender.org URL, file inside the zip |
| How the `.mkv` was made | — | Command, script, input and output in the commit |
| Original vs derived | Mixed at the top level | Original in `sourcedata/`, derived at the top level |
| Can it be rebuilt? | Only from the S3 copy | `datalad get` from the web, `datalad rerun` for the `.mkv` |
| Name check | Fails | Passes |
