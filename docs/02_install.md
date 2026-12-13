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

On Windows you are on a branch called `adjusted/master(unlocked)`. This is normal: Windows has no symlinks, so git-annex works on an "unlocked" copy of `master`.

## Get a file

```bash
datalad get Sintel.2010.1080p.mkv
```

The content is downloaded from S3. `whereis` now lists your copy too:

```bash
git annex whereis Sintel.2010.1080p.mkv
```

```
whereis Sintel.2010.1080p.mkv (2 copies)
    ... -- <you>@<your computer>:... [here]
    ... -- [s3]
```

## Drop a file

Once you do not need the content any more, free the space:

```bash
datalad drop Sintel.2010.1080p.mkv
git annex whereis Sintel.2010.1080p.mkv
```

```
whereis Sintel.2010.1080p.mkv (1 copy)
    ... -- [s3]
```

`drop` only removes your local copy: the file stays in the dataset (`ls` still shows it), its history is untouched, and `datalad get` brings it back at any time.

Before dropping, DataLad checks that another copy really exists. It refuses:

- if your copy is the only one, for example a file you saved but did not push yet;
- if it cannot reach S3 to check, for example because the S3 keys are not set in this terminal (`No publicurl is configured for this remote`).

## Prepare for pushing

So that `datalad push --to origin` also uploads file content to S3 (this setting is local and is not copied by `install`):

```bash
datalad siblings configure -s origin --publish-depends s3
```
