# 3. Add a file

We add the original Big Buck Bunny movie to `sourcedata/`, on our own branch.
Instead of downloading it by hand, we let DataLad download it, so the dataset remembers where the file comes from.

## The `sourcedata` subdataset

`sourcedata/` is not an ordinary folder: it is a **subdataset**, a DataLad dataset of its own, nested in `datalad-workshop`.
It has its own history and its own GitHub repository ([datalad-workshop-sourcedata](https://github.com/DynoBaLL/datalad-workshop-sourcedata)).
The main dataset only records *which version* of `sourcedata` it uses (one commit hash).

This keeps original material separate from what is derived from it: the raw input can be reused in other projects without the results, and the results always point to the exact version of the input they were made from.

After `datalad install`, `sourcedata/` is an empty folder: subdatasets are only installed when needed. Install it now (only its history, no file content):

```bash
datalad get -n sourcedata
```

## Create a branch, in both datasets

Use a name nobody else uses, for example your first name. The main dataset and the subdataset each need the branch:

```bash
git checkout -b <yourname>-bunny master
git -C sourcedata checkout -b <yourname>-bunny master
```

Giving `master` explicitly matters on Windows: it starts the branch from `master`, not from the internal `adjusted/master(unlocked)` branch.

## Download the movie

!!! note "Windows: install 7-Zip first"
    DataLad unpacks archives with 7-Zip. Without it, `datalad download-url --archive` (below) and getting a file extracted from an archive (`datalad get`, `datalad run`, `datalad rerun` on page 4) fail on Windows with `a bytes-like object is required, not 'str'`.

    ```powershell
    winget install 7zip.7zip
    ```

    Then put it on the PATH of your workshop terminal (again in every new terminal, or add `C:\Program Files\7-Zip` to your PATH in the Windows settings):

    **PowerShell**

    ```powershell
    $env:Path = "C:\Program Files\7-Zip;$env:Path"
    ```

    **Git Bash**

    ```bash
    export PATH="/c/Program Files/7-Zip:$PATH"
    ```

    `7z` should now print its version.

Go into the subdataset and download the archive:

```bash
cd sourcedata
datalad download-url --archive -m "Download Big Buck Bunny 480p avi from blender.org" \
  https://download.blender.org/peach/bigbuckbunny_movies/big_buck_bunny_480p_stereo.avi.zip
```

In PowerShell, replace the trailing `\` with a backtick `` ` ``, or put everything on one line.

`download-url` downloads the zip, saves it, and records its URL. `--archive` then unpacks it, saves the `.avi`, and deletes the zip:

```bash
ls
git log --oneline -3
```

```
big_buck_bunny_480p_stereo.avi
... [DATALAD] Added content extracted from archive big_buck_bunny_480p_stereo.avi.zip
... Download Big Buck Bunny 480p avi from blender.org
```

!!! note "Why `cd sourcedata` and no `-O`"
    Without `-O`, the file is saved in the current folder under its name from the URL. `-O sourcedata/` from the main dataset looks equivalent but, on Windows, DataLad reads it as a file name and saves `sourcedata.avi.zip` next to the folder.

## Where does the content come from?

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
So the `.avi` never has to be uploaded anywhere: anyone can `datalad get` it, and DataLad downloads and unpacks the zip for them.

## Record the new version in the main dataset

Go back to the main dataset:

```bash
cd ..
datalad status
```

```
modified: sourcedata (dataset)
```

The subdataset has new commits, but the main dataset still points to the old one. Save the new version:

```bash
datalad save -d . -m "Add Big Buck Bunny avi to sourcedata" sourcedata
datalad status
```

Nothing left to save. `-d .` says: save in the main dataset (`.`) that `sourcedata` changed.
