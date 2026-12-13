# DataLad Workshop

Hands-on introduction to DataLad on a small movie dataset.

The workshop repository has three branches, and a second repository reuses it. Each page explains how one of them was built, so you can repeat the process on your own data:

| Branch | Content | Page |
|---|---|---|
| [`master`](https://github.com/DynoBaLL/datalad-workshop/tree/master) | The dataset: Sintel and its subtitles, stored on S3 | [1. Setup](01_setup.md) |
| [`bunny`](https://github.com/DynoBaLL/datalad-workshop/tree/bunny) | Big Buck Bunny added by hand | [3. Add a file by hand](03_edit.md) |
| [`bunny-run`](https://github.com/DynoBaLL/datalad-workshop/tree/bunny-run) | Big Buck Bunny added the DataLad way: downloaded with `datalad download-url`, converted with `datalad run` | [4. Add it the DataLad way](04_run.md) |
| [`datalad-workshop-analysis`](https://github.com/DynoBaLL/datalad-workshop-analysis) | A separate project that uses the movie dataset as a subdataset | [5. Reuse the dataset](05_reuse.md) |

Start with [2. Install the dataset](02_install.md) to get a copy to work on.

1. [Setup](01_setup.md)
2. [Install the dataset](02_install.md)
3. [Add a file by hand](03_edit.md)
4. [Add it the DataLad way](04_run.md)
5. [Reuse the dataset in another project](05_reuse.md)
