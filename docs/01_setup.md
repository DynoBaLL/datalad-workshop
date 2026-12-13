# 1. Setup (instructor only)

This creates the workshop dataset once. Participants skip this page and start at `02_install.md`.

Set the S3 credentials first (see `02_install.md`): `initremote` needs them.

## Create the dataset

```bash
datalad create -c text2git datalad-workshop
cd datalad-workshop
```

`-c text2git`: text files (code, docs, subtitles) go to git, binary files (movies) go to git-annex.

## Add the S3 storage

```bash
git annex initremote s3 type=S3 encryption=none bucket=public host=datalad.s3.unige.ch port=443 protocol=https autoenable=true
```

- `bucket=public` + `host=datalad.s3.unige.ch`: the bucket `public` on the `datalad` tenant (`https://public.datalad.s3.unige.ch`).
- `autoenable=true`: anyone who clones the dataset gets this remote automatically.

## Add GitHub

```bash
datalad siblings add -s origin --url https://github.com/DynoBaLL/datalad-workshop.git
datalad siblings configure -s origin --publish-depends s3
```

`--publish-depends s3`: every `datalad push --to origin` first uploads the file content to S3, then pushes the history to GitHub.

## Add the conversion script

Copy `convert_to_mkv.py` into a `code/` folder and save it:

```bash
datalad save -m "Add code/convert_to_mkv.py: avi to mkv without re-encoding" code/convert_to_mkv.py
```

It is a text file, so it goes to git (`text2git`). Participants call it with `datalad run` (page 4).

## Add the `sourcedata` subdataset

Create an empty repository `datalad-workshop-sourcedata` on GitHub first (no README, no license), then:

```bash
datalad create -d . sourcedata
datalad siblings add -d sourcedata -s origin --url https://github.com/DynoBaLL/datalad-workshop-sourcedata.git
datalad subdatasets --set-property url https://github.com/DynoBaLL/datalad-workshop-sourcedata.git sourcedata
```

- `create -d .`: creates `sourcedata` as a new dataset and registers it in the main dataset (`.`).
- `siblings add -d sourcedata`: the subdataset gets its own GitHub repository.
- `--set-property url`: the URL in `.gitmodules` is where clones install the subdataset from. The default, `./sourcedata`, only works next to the original. DataLad commits the change itself.

The subdataset needs no S3: its files are added with `datalad download-url`, so their content can always be downloaded again from the web.

## Publish

```bash
datalad push --to origin -r
```

`-r` pushes the subdataset to its own repository, then the main dataset.

On GitHub, set **master** as the default branch of **both** repositories (Settings → General → Default branch). For `datalad-workshop-sourcedata` it is easy to miss: GitHub picks the first branch pushed, which can be `git-annex`.
