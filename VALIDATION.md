# Validation (2026-11-28)

The header and chunk table in [SPEC.md](SPEC.md) were checked against 57 retail
Xbox `.ttpf` packs and against the running title. No game files are included;
the check used only file headers and field values.

## Method

- Read the first `0x40` bytes. The chunk count is `u32` at `+0x04`, the
  unpacked size is `size_low` at `+0x08` plus the low byte of `+0x0C` as bits
  32..39. The chunk table is `chunk_count` 8-byte entries at `+0x10`.
- Decode each entry as `file_end` (bits 0..25, times `0x100`), `next_codec`
  (bits 26..29), `unpacked_end` (bits 30..51, times `0x1000`) and the unknown
  high 12 bits.
- Require `file_end` and `unpacked_end` to be non-decreasing, the last
  `file_end` to equal the file size, the last `unpacked_end` to equal the
  declared unpacked size, and `ETPF` to start at chunk 0's `file_end`.
- On the running title, a read-only Frida hook on the RDS5 reader confirmed
  that it copies `chunk_count * 8` bytes from `+0x10`; the sampled table
  matched the file byte for byte.

## Result

57 of 57 packs pass. The first chunk is the RDS5 header/table; the ETPF block
starts at its `file_end`; the last chunk ends at the file and unpacked sizes.
Example `pack/core_restofworld/data/ttdb/peds/ttdb_peds.ttpf`:

- 24,529,408 bytes on disk, 59,908,096 unpacked, 549 chunks
- chunk 0 ends at `0x1200`, where `ETPF` starts
- last chunk ends at `24,529,408` / `59,908,096`
- codecs: 482 zlib, 63 BCPack BC1, 3 BCPack BC7, 1 raw

The observed codec values are 0, 1, 7 and 8. The ETPF texture-record fields,
the high bits of `0x0C`/the entries and the u2 start width were not part of
this check; they remain as described in `SPEC.md`.
