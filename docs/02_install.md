# 2. Install the dataset

## S3 credentials

The workshop uses a temporary demo account. It is deleted after the workshop.

git-annex reads the keys from environment variables. Set them in the terminal you use for the workshop (you need to do this again in every new terminal).

**Linux / macOS / Git Bash**

```bash
export AWS_ACCESS_KEY_ID="d29ya3Nob3BfdXNlcg=="
export AWS_SECRET_ACCESS_KEY="6d6d2d9ad228f3322f29089e64ef9359"
```

**Windows PowerShell**

```powershell
$env:AWS_ACCESS_KEY_ID = "d29ya3Nob3BfdXNlcg=="
$env:AWS_SECRET_ACCESS_KEY = "6d6d2d9ad228f3322f29089e64ef9359"
```

## Install

```bash
datalad install -s https://github.com/DynoBaLL/datalad-workshop
cd datalad-workshop
```

Only the history and small text files are downloaded. The movies are not: they stay on S3 until you ask for them.

## Look around

```bash
ls
datalad siblings
```

You should see two siblings:

- `origin`: GitHub, stores the history.
- `s3`: the S3 storage, stores the movie content. It was enabled automatically.

`sourcedata/` is empty: it is a subdataset (a dataset inside the dataset), installed only when needed. More on it in [Add a file](03_edit.md).

On Windows you are on a branch called `adjusted/master(unlocked)`. This is normal: Windows has no symlinks, so git-annex works on an "unlocked" copy of `master`.

## Get a file

```bash
datalad get Sintel.2010.1080p.mkv
```

The content is downloaded from S3. To free the space again:

```bash
datalad drop Sintel.2010.1080p.mkv
```

`drop` only removes your local copy. It refuses if no other copy exists.

## Prepare for pushing

So that `datalad push --to origin` also uploads file content to S3 (this setting is local and is not copied by `install`):

```bash
datalad siblings configure -s origin --publish-depends s3
```
