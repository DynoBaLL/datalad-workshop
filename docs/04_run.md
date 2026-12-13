# 4. Add it the DataLad way

Branch: [`bunny-run`](https://github.com/DynoBaLL/datalad-workshop/tree/bunny-run)

We add Big Buck Bunny again, and this time the dataset records everything: where the movie comes from, and how the `.mkv` was made from it.
Each section below is one commit of the branch:

| Section | Commit |
|---|---|
| [Create the `sourcedata` subdataset](#create-the-sourcedata-subdataset) | `Add sourcedata subdataset for original material` |
| [Add the conversion script](#add-the-conversion-script) | `Add code/convert_to_mkv.py: avi to mkv without re-encoding` |
| [Download the movie](#download-the-movie) | `Add Big Buck Bunny avi to sourcedata (download-url from blender.org)` |
| [Convert with `datalad run`](#convert-with-datalad-run) | `[DATALAD RUNCMD] Convert Big Buck Bunny to mkv with the naming convention` |
| [Publish](#publish) | `[DATALAD] modified subdataset properties` |

Requires [ffmpeg](https://ffmpeg.org/download.html) (`ffmpeg -version` to check).

## Create a branch

```bash
git checkout -b bunny-run master
```

## Create the `sourcedata` subdataset

Original material goes into its own dataset, nested in the main one: a **subdataset**.

```bash
datalad create -d . -m "Add sourcedata subdataset for original material" sourcedata
```

`-d .` creates `sourcedata` as a new dataset *and* registers it in the main dataset (`.`), in one commit.

A subdataset has its own history and, once published, its own repository. The main dataset only records *which version* of it it uses (one commit hash).
This keeps the original material separate from what is derived from it: the raw input can be reused in other projects, and every result points to the exact version of the input it was made from.

## Add the conversion script

The conversion is done by a script that is part of the dataset: copy [`code/convert_to_mkv.py`](https://github.com/DynoBaLL/datalad-workshop/blob/bunny-run/code/convert_to_mkv.py) into a `code/` folder and save it:

```bash
datalad save -m "Add code/convert_to_mkv.py: avi to mkv without re-encoding" code/convert_to_mkv.py
```

It is a text file, so it goes to git. It runs:

```
ffmpeg -v error -y -i <input> -c copy -fflags +bitexact <output.mkv>
```

- `-c copy`: only the container changes (avi → mkv). Nothing is re-encoded, so it takes seconds.
- `-fflags +bitexact`: without it, ffmpeg writes a random ID into every mkv, so two identical runs give different files. With it, the same input always gives the same output, byte for byte.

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

Instead of downloading the movie by hand, let DataLad download it into the subdataset:

```bash
cd sourcedata
datalad download-url --archive -m "Download Big Buck Bunny 480p avi from blender.org" \
  https://download.blender.org/peach/bigbuckbunny_movies/big_buck_bunny_480p_stereo.avi.zip
```

In PowerShell, replace the trailing `\` with a backtick `` ` ``, or put everything on one line.

`download-url` downloads the zip, saves it, and records its URL. `--archive` then unpacks it, saves the `.avi`, and deletes the zip:

```bash
git log --oneline -3
```

```
... [DATALAD] Added content extracted from archive big_buck_bunny_480p_stereo.avi.zip
... Download Big Buck Bunny 480p avi from blender.org
... [DATALAD] new dataset
```

!!! note "Why `cd sourcedata` and no `-O`"
    Without `-O`, the file is saved in the current folder under its name from the URL. `-O sourcedata/` from the main dataset looks equivalent but, on Windows, DataLad reads it as a file name and saves `sourcedata.avi.zip` next to the folder.

Where does the content come from now?

```bash
git annex whereis big_buck_bunny_480p_stereo.avi
```

```
whereis big_buck_bunny_480p_stereo.avi (2 copies)
    ... -- [datalad-archives]
    ... -- <you>@<your computer>:.../sourcedata [here]

  datalad-archives: dl+archive:MD5E-s156506238--....avi.zip#path=big_buck_bunny_480p_stereo.avi&size=156506028
```

Two copies: yours (`[here]`), and "inside the zip" (`datalad-archives`), which DataLad knows how to download from blender.org.
The `.avi` never has to be uploaded anywhere: anyone can `datalad get` it, and DataLad downloads and unpacks the zip for them.

### Record the new version in the main dataset

!!! note "Windows: update `master` in the subdataset first"
    On Windows the new subdataset works on `adjusted/master(unlocked)`, and its `master` does not have the new commits yet. Copy them over first, from inside `sourcedata/`:

    ```bash
    git annex sync --no-push --no-pull --no-content
    ```

    Otherwise the next `datalad save` reports nothing to save.

Go back to the main dataset:

```bash
cd ..
datalad status
```

```
modified: sourcedata (dataset)
```

The subdataset has new commits, but the main dataset still points to the old one:

```bash
datalad save -d . -m "Add Big Buck Bunny avi to sourcedata (download-url from blender.org)" sourcedata
```

`-d .` says: save in the main dataset (`.`) that `sourcedata` changed.

## Convert with `datalad run`

The dataset follows a naming convention, checked automatically on GitHub:

```
<Title>.<Year>.<Resolution>.mkv           Sintel.2010.1080p.mkv
<Title>.<Year>.<Resolution>.<lang>.srt    Sintel.2010.1080p.fr.srt
```

`datalad run` runs a command and saves the result, recording in the commit the exact command, its inputs and its outputs.
From the main dataset (not from `sourcedata/`):

```bash
datalad run -m "Convert Big Buck Bunny to mkv with the naming convention" \
  -i sourcedata/big_buck_bunny_480p_stereo.avi \
  -o Big.Buck.Bunny.2008.480p.mkv \
  "python code/convert_to_mkv.py {inputs} {outputs}"
```

- `-i`: input. DataLad downloads it first (`datalad get`) if it is not present, even inside a subdataset.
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
  get (notneeded: 3)
  run (ok: 1)
  save (notneeded: 2)
```

`save (notneeded)` is the proof: the same input and command produced exactly the same file.

!!! note "Windows"
    If the top commit in `git log` is `git-annex adjusted branch`, use the hash of the `[DATALAD RUNCMD]` commit below it: `datalad rerun HEAD` would report "No run commits found".

## Publish

The subdataset needs its own repository. Create an empty one on GitHub (no README, no license); here it is [`datalad-workshop-sourcedata`](https://github.com/DynoBaLL/datalad-workshop-sourcedata). Doing this on your own data, use your own repository.

```bash
datalad siblings add -d sourcedata -s origin --url https://github.com/DynoBaLL/datalad-workshop-sourcedata.git
datalad subdatasets --set-property url https://github.com/DynoBaLL/datalad-workshop-sourcedata.git sourcedata
```

- `siblings add -d sourcedata`: the subdataset gets GitHub as its `origin`.
- `--set-property url`: the URL in `.gitmodules` is where clones install the subdataset from. The default, `./sourcedata`, only works next to the original. DataLad commits the change itself.

The subdataset needs no S3: its content can always be downloaded again from blender.org.

```bash
datalad push --to origin -r
```

`-r` (recursive) pushes the subdataset first, then the main dataset:

1. `sourcedata` goes to its own repository. The `.avi` is not uploaded.
2. The main dataset: `origin` depends on `s3` (see [Install](02_install.md#prepare-for-pushing)), so the `.mkv` is uploaded to S3 first, then the branch goes to GitHub.

On GitHub, set **master** as the default branch of the new repository (Settings → General → Default branch): GitHub picks the first branch pushed, which can be `git-annex`.

Open a pull request from `bunny-run` to `master`. This time **Check file names** passes: the new movie is `Big.Buck.Bunny.2008.480p.mkv`, and files inside `sourcedata/` are not checked.

## Compared to `bunny`

| | `bunny` | `bunny-run` |
|---|---|---|
| Where the movie comes from | Not recorded | blender.org URL, file inside the zip |
| How the `.mkv` was made | — | Command, script, input and output in the commit |
| Original vs derived | Mixed at the top level | Original in `sourcedata/`, derived at the top level |
| Can it be rebuilt? | Only from the S3 copy | `datalad get` from the web, `datalad rerun` for the `.mkv` |
| Name check | Fails | Passes |
