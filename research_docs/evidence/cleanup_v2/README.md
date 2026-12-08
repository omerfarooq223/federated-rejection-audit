# Storage cleanup and archive recovery

The retired ZIPs were generated review packages. Each original entry is
recoverable from its verified base and the corresponding small ZIP of
unique files. The registry lists the path, source, uncompressed size and
SHA-256 of every original payload, plus the original ZIP checksum.
Reconstructed ZIPs preserve payload bytes. Container bytes may differ.

| Retired copy | Retained base | Unique files |
| --- | --- | ---: |
| RC1 | RC6 | 29 |
| RC2 | RC6 | 25 |
| RC3 | RC6 | 22 |
| RC4 | RC6 | 27 |
| RC5 | RC6 | 22 |
| Proxy v1 | Proxy v2 | 6 |

Run from the workspace root to verify the retained evidence or rebuild an
older package at a fresh destination.

```sh
python3 -B research_docs/evidence/cleanup_v2/restore_archives.py all
python3 -B research_docs/evidence/cleanup_v2/restore_archives.py rc4 --out /tmp/research_artifact_rc4.restored.zip
```

Use the restored RC4 ZIP with the earlier failed-package delta if
reconstructing the incomplete RC4 package. That delta and its earlier
recovery record remain in their original locations.

Five incomplete UCI-HAR downloads were exact byte prefixes of the complete
retained archives. Their byte counts, SHA-256 digests and source paths are
in `partial_prefixes.json`. To restore a partial, write the listed number
of bytes from its listed source to a fresh path using `head -c BYTE_COUNT`,
then compare its SHA-256. The original retrieval logs and status files
preserve the failed attempts.

`verification.log` records the archive payload audit. `cleanup_receipt.json`
records files removed and their logical sizes.
