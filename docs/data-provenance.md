# Data provenance policy

## Source

The initial inputs are downloaded only from the official ZFIN downloads host:

`https://zfin.org/downloads/`

The exact endpoints are versioned in `config/zfin_reports.json`. ZFIN describes these reports as tab-delimited files and states that its reports are updated daily. The local downloader records the source URL, UTC retrieval time, byte count, and SHA-256 checksum for every report.

## Snapshot rule

The first successful download is treated as an immutable local snapshot. Re-running the downloader does not overwrite an existing report unless `--force` is supplied. When forced, the new manifest records a new retrieval timestamp and checksums.

Downloads are sequential and use an atomic `.part` file. A failed transfer cannot replace an existing completed report.

## Copyright and redistribution

Raw ZFIN files are excluded from Git because they are large and their terms remain controlled by ZFIN. ZFIN's download page notes that image data are not provided through the report because of copyright restrictions. This project stores identifiers and source links, not redistributed ZFIN image files.

Any visual extension must document the license or permission for each image source before copying, embedding, or redistributing the material.

## Derived data

Future derived tables must include:

- input manifest path;
- input report checksums;
- code version or Git commit;
- transformation name;
- software environment;
- generation timestamp;
- row-count and validation summary.

No candidate-gene claim is considered reproducible without a citation-complete evidence record and the snapshot manifest that produced it.
