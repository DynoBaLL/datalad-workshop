# 3. Add a file by hand

Branch: [`bunny`](https://github.com/DynoBaLL/datalad-workshop/tree/bunny)

We add the Big Buck Bunny movie the way most people would: download it, copy it into the dataset, save.
It works, but the next page shows what this way loses.

## Create a branch

```bash
git checkout -b bunny master
```

Giving `master` explicitly matters on Windows: it starts the branch from `master`, not from the internal `adjusted/master(unlocked)` branch.

## Add the movie

Download `big_buck_bunny_480p_stereo.avi.zip` from https://download.blender.org/peach/bigbuckbunny_movies/, unzip it, and put the `.avi` at the top of the dataset:

```
datalad-workshop/
├── big_buck_bunny_480p_stereo.avi
├── Sintel.2010.1080p.fr.srt
└── Sintel.2010.1080p.mkv
```

## Save

```bash
datalad status
```

```
untracked: big_buck_bunny_480p_stereo.avi (file)
```

```bash
datalad save -m "Add bunny"
datalad status
```

Nothing left to save. The `.avi` is a binary file, so it went to git-annex, not git:

```bash
git annex whereis big_buck_bunny_480p_stereo.avi
```

For now it is only `[here]`: the content is on your computer only.

## Push and open a pull request

```bash
datalad push --to origin
```

`origin` depends on `s3` (see [Install](02_install.md#prepare-for-pushing)), so the `.avi` content is uploaded to S3 first, then the branch goes to GitHub.

Open a pull request from `bunny` to `master`. The **Check file names** action runs on it and fails:

```
FAIL big_buck_bunny_480p_stereo.avi: '.avi' videos are not allowed, use .mkv
```

The dataset only accepts `.mkv` movies named `<Title>.<Year>.<Resolution>.mkv`.

## What is missing

The file is versioned and stored, but the dataset knows nothing else about it:

- **Where does it come from?** `git annex whereis` lists only your copy and S3. Nothing says it was downloaded from blender.org, or which file of the zip it is. If the S3 copy is lost, nobody knows where to get it again.
- **How do we fix the name?** We could convert it with ffmpeg by hand and save the `.mkv`. The dataset would then contain a `.mkv` without any record of how it was made, or from what.
- **Original or derived?** The original `.avi` and the converted `.mkv` would sit side by side, with nothing to tell them apart.

The next page adds the same movie again and answers all three.
