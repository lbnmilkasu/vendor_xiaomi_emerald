#!/usr/bin/env python3
"""Generate build rules without reapplying stock-ROM binary patches."""
from pathlib import Path
import mmap
import os
import re
import sys

OUT = Path(__file__).resolve().parents[1]
ANDROID = OUT.parents[2]
for candidate in (ANDROID/'tools/extract-utils', ANDROID.parent/'recovery-tools/extract-utils'):
    if candidate.is_dir():
        sys.path.insert(0, str(candidate))
        break
else:
    raise SystemExit('Missing tools/extract-utils (use LineageOS lineage-23.2).')
if os.name == 'nt':
    mmap.MAP_PRIVATE = 0
from extract_utils import elf_parser
if os.name == 'nt':
    elf_parser.mmap = lambda fd, length, **kw: mmap.mmap(fd, length, access=mmap.ACCESS_COPY)
from extract_utils.module import ExtractUtilsModule, FirmwareProprietaryFile
from extract_utils.fixups_lib import (
    libs_clang_rt_ubsan, libs_proto_3_9_1, libs_proto_21_12,
    lib_fixup_remove_arch_suffix, lib_fixup_vendorcompat,
    lib_fixup_remove_proto_version_suffix,
)

def vendor_suffix(lib, partition, *args, **kwargs):
    return lib+'_vendor' if partition == 'vendor' else None

module = ExtractUtilsModule(
    'emerald', 'xiaomi', skip_main_proprietary_file=True, check_elf=True,
    namespace_imports=['device/xiaomi/emerald','hardware/mediatek',
                       'hardware/mediatek/libmtkperf_client','hardware/xiaomi'],
    lib_fixups={libs_clang_rt_ubsan:lib_fixup_remove_arch_suffix,
                libs_proto_3_9_1:lib_fixup_vendorcompat,
                libs_proto_21_12:lib_fixup_remove_proto_version_suffix,
                ('vendor.mediatek.hardware.videotelephony@1.0',):vendor_suffix})
module.vendor_path = str(OUT)
module.vendor_rel_path = 'vendor/xiaomi/emerald'
module.add_proprietary_file(str(OUT/'recovery/proprietary-files-recovered.txt'))
module.proprietary_files.append(FirmwareProprietaryFile(str(OUT/'recovery/proprietary-firmware-recovered.txt')))
module.parse(False, None)
module.write_makefiles(False, False)
for name in ('Android.bp','Android.mk','emerald-vendor.mk','BoardConfigVendor.mk'):
    p = OUT/name
    p.write_text(re.sub(r'\\+(?=[A-Za-z0-9_.-])', '/', p.read_text()),encoding='utf-8',newline='\n')
print('Generated build rules from recovered blobs; no binary fixups applied.')
