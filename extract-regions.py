import struct
import sys
import glob
from collections import defaultdict

# Accept filename as argument, otherwise auto-detect the first .uf2 in the current directory
if len(sys.argv) > 1:
    uf2_file = sys.argv[1]
else:
    uf2_files = glob.glob("*.uf2")
    if not uf2_files:
        print("Error: No .uf2 file found. Pass a filename as an argument or place a .uf2 file in the current directory.")
        sys.exit(1)
    uf2_file = uf2_files[0]

print(f"Parsing {uf2_file}...")

with open(uf2_file, "rb") as f:
    content = f.read()

num_blocks = len(content) // 512
blocks = []

for i in range(num_blocks):
    block = content[i*512:(i+1)*512]
    hd = struct.unpack("<IIIIIIII", block[0:32])
    
    # Verify UF2 magic numbers
    if hd[0] != 0x0A324655 or hd[1] != 0x9E5D5157:
        continue
        
    flags = hd[2]
    if flags & 0x00000001:  # Skip NO-flash blocks
        continue
        
    addr = hd[3]
    datalen = hd[4]
    payload = block[32:32+datalen]
    blocks.append((addr, payload))

if not blocks:
    print("Error: No valid flash blocks found inside the UF2 file.")
    exit()

# Sort blocks by target address to handle out-of-order layouts gracefully
blocks.sort(key=lambda x: x[0])

# Group blocks into separate regions if there is a gap larger than 1MB
regions = []
current_region = []

for addr, payload in blocks:
    if not current_region:
        current_region.append((addr, payload))
    else:
        last_addr, last_payload = current_region[-1]
        expected_next = last_addr + len(last_payload)
        
        # If the gap between blocks is larger than 1MB, split into a new region
        if addr - expected_next > 1024 * 1024:
            regions.append(current_region)
            current_region = [(addr, payload)]
        else:
            current_region.append((addr, payload))

if current_region:
    regions.append(current_region)

# Write out each isolated region into its own binary file
print("\n--- Extraction Results ---")
for r in regions:
    base_addr = r[0][0]
    out_filename = f"extracted_0x{base_addr:08X}.bin"
    
    bin_data = bytearray()
    curr_pos = base_addr
    
    for addr, payload in r:
        if addr > curr_pos:
            # Pad small internal gaps safely with zeros
            bin_data.extend(b'\x00' * (addr - curr_pos))
        elif addr < curr_pos:
            continue  # Drop duplicate or overlapping frames safely
        bin_data.extend(payload)
        curr_pos = addr + len(payload)
        
    with open(out_filename, "wb") as out_f:
        out_f.write(bin_data)
        
    print(f"Success -> {out_filename}")
    print(f"           Size: {len(bin_data)} bytes")
    print(f"           Target Address: 0x{base_addr:08X}\n")