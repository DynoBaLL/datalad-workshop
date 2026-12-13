# 5. Reuse the dataset in another project

Repository: [`datalad-workshop-analysis`](https://github.com/DynoBaLL/datalad-workshop-analysis)

A new project needs the movies as input: here, a table of their durations.
Instead of copying the movies, the project includes the whole movie dataset as a **subdataset**: a DataLad dataset nested in another one.

This is the YODA layout: one dataset per project, with

```
datalad-workshop-analysis/
├── code/              the analysis code
│   └── durations.py
├── inputs/
│   └── movies/        the movie dataset, as a subdataset
└── durations.csv      the result
```

The analysis dataset records *which version* of the movie dataset it used (one commit hash). The movie dataset itself is unchanged and knows nothing about the analysis: any number of projects can reuse it.

Requires [ffmpeg](https://ffmpeg.org/download.html), which comes with `ffprobe` (`ffprobe -version` to check).

## Create the analysis dataset

Outside the movie dataset:

```bash
datalad create -c yoda -c text2git datalad-workshop-analysis
cd datalad-workshop-analysis
```

- `-c yoda`: creates `code/` (always stored in git), a `README.md` and a `CHANGELOG.md`.
- `-c text2git`: text files go to git, so `durations.csv` will be readable directly on GitHub.

## Add the movie dataset as a subdataset

```bash
datalad clone -d . https://github.com/DynoBaLL/datalad-workshop.git inputs/movies
```

`-d .` clones the movie dataset into `inputs/movies` *and* registers it in the analysis dataset (`.`), in one commit:

```bash
cat .gitmodules
```

```
[submodule "inputs/movies"]
	path = inputs/movies
	url = https://github.com/DynoBaLL/datalad-workshop.git
	...
```

The URL is where anyone who clones the analysis installs the subdataset from.
As with any clone, only the history comes: the movies stay on S3 until they are needed.

## Add the analysis script

Copy [`code/durations.py`](https://github.com/DynoBaLL/datalad-workshop-analysis/blob/master/code/durations.py) into `code/` and save it:

```bash
datalad save -m "Add code/durations.py: table of movie durations with ffprobe" code/durations.py
```

For each movie it reads title, year and resolution from the file name (the naming convention of the movie dataset), and the duration with `ffprobe`.

## Run the analysis

```bash
datalad run -m "Compute movie durations" \
  -i "inputs/movies/*.mkv" \
  -o durations.csv \
  "python code/durations.py {outputs} {inputs}"
```

In PowerShell, replace the trailing `\` with a backtick `` ` ``, or put everything on one line.

- `-i "inputs/movies/*.mkv"`: every movie of the subdataset. The quotes matter: DataLad expands the pattern, not your shell. DataLad downloads the movies from S3 before running (Sintel is 1.1 GB).
- `-o durations.csv`: the result.

```bash
cat durations.csv
```

```
title,year,resolution,duration_s,file
Sintel,2010,1080p,888.0,Sintel.2010.1080p.mkv
```

The `[DATALAD RUNCMD]` commit records the pattern as the input:

```
 "cmd": "python code/durations.py {outputs} {inputs}",
 "inputs": ["inputs/movies/*.mkv"],
 "outputs": ["durations.csv"],
```

Together with the subdataset commit recorded in the analysis dataset, this says exactly which movies, in which version, gave this table.

The movies are not needed any more: drop them to free the space. The result stays, and the movies can be downloaded again at any time:

```bash
datalad drop inputs/movies/Sintel.2010.1080p.mkv
```

`drop` first checks that S3 still has a copy, so the S3 keys from [Install](02_install.md#s3-credentials) must be set in this terminal too. Without them it refuses with `No publicurl is configured for this remote`.

## Reproduce with `datalad rerun`

```bash
datalad rerun <hash of the [DATALAD RUNCMD] commit>
```

DataLad downloads the movies again, reruns the script, and finds the same `durations.csv`: nothing to save.

!!! note "Windows"
    If the top commit in `git log` is `git-annex adjusted branch`, use the hash of the `[DATALAD RUNCMD]` commit below it: `datalad rerun HEAD` would report "No run commits found".

## Update the input

When the movie dataset changes, for example once `bunny-run` is merged into its `master`, the analysis still uses the old version until you update it:

```bash
datalad update -d inputs/movies --how merge
datalad save -d . -m "Update movie dataset" inputs/movies
datalad rerun <hash of the [DATALAD RUNCMD] commit>
```

`rerun` expands `inputs/movies/*.mkv` again, so the new movie is included: `durations.csv` gets a row for Big Buck Bunny, in a new commit.

## Publish

Create an empty repository on GitHub (no README, no license), then:

```bash
datalad siblings add -s origin --url https://github.com/DynoBaLL/datalad-workshop-analysis.git
datalad push --to origin
```

No S3 is needed: the analysis dataset itself only contains text (code and `durations.csv`), and the movies stay in the movie dataset, with its own storage.

On GitHub, set **master** as the default branch (Settings → General → Default branch): GitHub picks the first branch pushed, which can be `git-annex`.

## Get someone else's analysis

```bash
datalad clone https://github.com/DynoBaLL/datalad-workshop-analysis.git
cd datalad-workshop-analysis
datalad get -n inputs/movies
datalad rerun <hash of the [DATALAD RUNCMD] commit>
```

- `get -n inputs/movies`: installs the subdataset at the recorded version, without downloading any movie. Without it `inputs/movies/` is empty, and the pattern `inputs/movies/*.mkv` matches nothing.
- `rerun`: downloads the movies and recomputes the table.

You can check the result without asking anyone where the data is.
