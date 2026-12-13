# 1. Setup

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
datalad configuration --scope branch set remote.origin.datalad-publish-depends=s3
```

`origin` now depends on `s3`: every `datalad push --to origin` first uploads the file content to S3, then pushes the history to GitHub.

`--scope branch` stores the setting in `.datalad/config`, a file of the dataset, and DataLad commits it. Everyone who clones the dataset gets it, so nobody has to configure it again. Without `--scope branch` (or with `datalad siblings configure -s origin --publish-depends s3`), it would only be in your own `.git/config`, which is never copied by `clone`.

## Publish

```bash
datalad push --to origin
```

On GitHub, set **master** as the default branch (Settings → General → Default branch).
