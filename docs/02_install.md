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

You should see these siblings:

- `origin`: GitHub, stores the history.
- `s3`: the S3 storage, stores the movie content. It was enabled automatically.
- `datalad-archives` (on some branches): DataLad's own remote for files extracted from a zip, used in step 4. It was also enabled automatically.

On Windows you are on a branch called `adjusted/master(unlocked)`. This is normal: Windows has no symlinks, so git-annex works on an "unlocked" copy of `master`.

## Approve the special remotes

Since version 10.20261026, git-annex refuses to send any file until you approve each special remote that was enabled automatically. Without this step, your first `datalad push` fails with `Write prevented due to an unverified special remote`. Check your version with `git annex version`.

```bash
git annex verifyremote s3
```

It prints the configuration of the remote. Check that it shows `host=datalad.s3.unige.ch` and `bucket=public`, then run the `--safe` command it prints, for example:

```bash
git annex verifyremote s3 --safe 1
```

If `datalad-archives` is listed, approve it the same way. Its configuration only shows `externaltype=datalad-archives`: it reads files from archives inside the dataset and sends nothing to a server.

```bash
git annex verifyremote datalad-archives
```

!!! note "Why this check exists"
    A special remote is configured by whoever created the dataset. The check makes sure your data cannot be sent to a location you did not expect.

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
