"""Copy a gzipped NIfTI-1 label image with its voxels stored as TemplateFlow 2.0 stores labels.

Discrete segmentations (``*_dseg.nii.gz``) are stored as int16 and masks (``*_mask.nii.gz``)
as uint8, both without scaling (scl_slope and scl_inter 0). The input must hold values that
the new type represents exactly, read without scaling; the script stops otherwise. Nothing
else changes: the header keeps every other field (grid, codes, description) and any
extension, and the voxels keep their order. Only the datatype and bitpix fields, the two
scaling fields and the voxel bytes differ.

Usage: python set_storage.py IN_FILE OUT_FILE
"""

import gzip
import math
import struct
import sys

import numpy as np

TYPES = {2: 'u1', 4: 'i2', 8: 'i4', 16: 'f4', 64: 'f8', 256: 'i1', 512: 'u2', 768: 'u4'}

src, out = sys.argv[1:3]
if src.endswith('_dseg.nii.gz'):
    datatype, bitpix, code = 4, 16, 'i2'
elif src.endswith('_mask.nii.gz'):
    datatype, bitpix, code = 2, 8, 'u1'
else:
    raise SystemExit(f'{src}: neither a dseg nor a mask image')

with gzip.open(src, 'rb') as f:
    raw = f.read()
order = next((o for o in '<>' if struct.unpack(f'{o}i', raw[:4])[0] == 348), None)
if order is None or raw[344:348] != b'n+1\0':
    raise SystemExit(f'{src}: not a single-file NIfTI-1 image')

dim = struct.unpack(f'{order}8h', raw[40:56])
old_type, = struct.unpack(f'{order}h', raw[70:72])
vox_offset = int(struct.unpack(f'{order}f', raw[108:112])[0])
slope, inter = struct.unpack(f'{order}ff', raw[112:120])
if not ((slope in (0.0, 1.0) or math.isnan(slope)) and (inter == 0.0 or math.isnan(inter))):
    raise SystemExit(f'{src}: stored with scaling (slope {slope}, inter {inter}); re-export instead')

count = math.prod(dim[1:dim[0] + 1])
old = np.dtype(order + TYPES[old_type])
end = vox_offset + count * old.itemsize
if len(raw) != end:
    raise SystemExit(f'{src}: {len(raw) - end} bytes after the voxel data')
data = np.frombuffer(raw, dtype=old, count=count, offset=vox_offset)
new = data.astype(order + code)
if not np.array_equal(new.astype('f8'), data.astype('f8')):
    raise SystemExit(f'{src}: values that {np.dtype(code).name} does not hold')

header = bytearray(raw[:vox_offset])
header[70:74] = struct.pack(f'{order}hh', datatype, bitpix)
header[112:120] = struct.pack(f'{order}ff', 0.0, 0.0)
with open(out, 'wb') as f, gzip.GzipFile(filename='', mode='wb', fileobj=f, mtime=0) as g:
    g.write(bytes(header) + new.tobytes())
