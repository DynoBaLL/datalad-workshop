# 3. Add a file

We add the original Big Buck Bunny movie to `sourcedata/`, on our own branch.

## Create a branch

Use a name nobody else uses, for example your first name:

```bash
git checkout -b <yourname>-bunny master
```

Giving `master` explicitly matters on Windows: it starts the branch from `master`, not from the internal `adjusted/master(unlocked)` branch.

## Add the movie

Download `big_buck_bunny_480p_stereo.avi.zip` from https://download.blender.org/peach/bigbuckbunny_movies/, unzip it, and put the `.avi` in a `sourcedata/` folder of the dataset:

```
datalad-workshop/
└── sourcedata/
    └── big_buck_bunny_480p_stereo.avi
```

`sourcedata/` holds original material. Its file names are not checked (see the next page).

## Save

```bash
datalad status
```

The new folder shows as `untracked: sourcedata (directory)`.

```bash
datalad save -m "Add bunny avi"
datalad status
```

Nothing left to save. The `.avi` is a binary file, so it went to git-annex, not git:

```bash
git annex whereis sourcedata/big_buck_bunny_480p_stereo.avi
```

For now it is only `[here]`: the content is on your computer only. It is uploaded when you push (next page).
