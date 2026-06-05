# UF2 Region Extractor

A Python script that extracts binary regions from a `.uf2` firmware file. Each contiguous memory region is written to its own `.bin` file, named after its target flash address.

Originally created to extract the bootloader from a `.uf2` firmware image built for the **HelloRadio V12 MAX**.

---

## Requirements

- Python 3.x (no external dependencies)

---

## Usage

### Auto-detect (place the `.uf2` file in the same directory)

```bash
python extract_regions.py
```

The script will automatically find and use the first `.uf2` file in the current directory.

### Explicit filename

```bash
python extract_regions.py my_firmware.uf2
```

---

## Output

For each detected memory region, a file named `extracted_0x<ADDRESS>.bin` is created in the current directory.

Example output:

```
Parsing my_firmware.uf2...

--- Extraction Results ---
Success -> extracted_0x00000000.bin
           Size: 16384 bytes
           Target Address: 0x00000000

Success -> extracted_0x10000000.bin
           Size: 524288 bytes
           Target Address: 0x10000000
```

Regions are split whenever there is a gap larger than 1 MB between consecutive blocks. Small internal gaps are zero-padded.
