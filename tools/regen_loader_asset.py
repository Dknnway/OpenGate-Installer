#!/usr/bin/env python3
"""Regenerate og_loader_z / OG_LOADER_RAW_LEN / OG_LOADER_CRC32 in og_assets_data.c
and og_assets.h from a freshly built loader/mc0_loader.elf.
Uso: python3 tools/regen_loader_asset.py loader/mc0_loader.bin
(o .bin deve vir de: objcopy -O binary loader/mc0_loader.elf loader/mc0_loader.bin)
"""
import sys, re, zlib, pathlib

raw_path = pathlib.Path(sys.argv[1])
raw = raw_path.read_bytes()
raw_len = len(raw)
raw_crc = zlib.crc32(raw) & 0xffffffff
comp = zlib.compress(raw, 9)

rows = [", ".join(f"0x{b:02x}" for b in comp[i:i+12]) for i in range(0, len(comp), 12)]
new_array = ("const unsigned char og_loader_z[] = {\n    "
             + ",\n    ".join(rows) + "\n};\n")

data_path = pathlib.Path("og_assets_data.c")
src = data_path.read_text()
src = re.sub(r"const unsigned char og_loader_z\[\] = \{.*?\};\n",
             new_array, src, count=1, flags=re.S)
src = re.sub(r"const unsigned int og_loader_z_len = \d+u;",
             f"const unsigned int og_loader_z_len = {len(comp)}u;", src, count=1)
data_path.write_text(src)

h_path = pathlib.Path("og_assets.h")
h = h_path.read_text()
h = re.sub(r"#define OG_LOADER_RAW_LEN \d+u", f"#define OG_LOADER_RAW_LEN {raw_len}u", h)
h = re.sub(r"#define OG_LOADER_CRC32   0x[0-9a-fA-F]+u", f"#define OG_LOADER_CRC32   0x{raw_crc:08x}u", h)
h_path.write_text(h)

print(f"loader raw: {raw_len} bytes, crc32=0x{raw_crc:08x}, compressed={len(comp)} bytes")
