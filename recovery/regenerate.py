#!/usr/bin/env python3
from pathlib import Path
import mmap,os,sys,re,runpy
OUT=Path(__file__).resolve().parents[1]
ANDROID=OUT.parents[2]
sys.path.insert(0,str(ANDROID/'tools/extract-utils'))
if os.name=='nt':mmap.MAP_PRIVATE=0
from extract_utils import elf_parser
if os.name=='nt':elf_parser.mmap=lambda fd,length,**kw:mmap.mmap(fd,length,access=mmap.ACCESS_COPY)
from extract_utils.module import ExtractUtilsModule, FirmwareProprietaryFile
ns=runpy.run_path(str(OUT/'recovery/extract-files.py.original'))
module=ExtractUtilsModule('emerald','xiaomi',skip_main_proprietary_file=True,check_elf=True,lib_fixups=ns['lib_fixups'],namespace_imports=ns['namespace_imports'])
module.vendor_path=str(OUT);module.vendor_rel_path='vendor/xiaomi/emerald'
module.add_proprietary_file(str(OUT/'recovery/proprietary-files-recovered.txt'))
firmware=OUT/'recovery/proprietary-firmware-recovered.txt'
if firmware.exists():module.proprietary_files.append(FirmwareProprietaryFile(str(firmware)))
module.parse(False,None)
module.write_makefiles(False,False)
for name in ['Android.bp','Android.mk','emerald-vendor.mk','BoardConfigVendor.mk']:
    p=OUT/name
    p.write_text(re.sub(r'\\+(?=[A-Za-z0-9_.-])','/',p.read_text()),encoding='utf-8',newline='\n')
print('Generated Android build rules. No blob fixups or firmware substitutions applied.')
