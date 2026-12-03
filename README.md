# emerald vendor recovery for LineageOS 24.0

The supplied Android 17 build contains every file in the device tree lists. This repository contains 1976 unique proprietary files from 1977 list entries and all 11 radio firmware images. The source partitions report SDK 37 and a build date of 2026-10-07 UTC.

The replacement ROM supplied the 14 missing files, including MiSound and MEOW. The installed audio configuration references MiSound. Compared with the earlier recovery, 1959 proprietary files and all 11 firmware images are byte-identical. EngineerMode and the two Hotword APKs changed.

The boot image contains HayaseYuuka 5.10.257. Its kernel bytes match the Image.gz blob previously inspected from the lineage-23.2 kernel branch. The recovered lk and preloader images retain the supplied ROM bytes and differ from the original device list pins.

Use this repository at vendor/xiaomi/emerald in the matching Android source tree with the device tree's vendor/mediatek/ims dependency. The build files were generated with LineageOS extract-utils from installed paths. The installed binaries already contain their build-time fixups.

With LineageOS 24.0 tools/extract-utils, run from the source root:

```sh
python3 vendor/xiaomi/emerald/recovery/regenerate.py
python3 vendor/xiaomi/emerald/recovery/verify.py
```

The recovery directory records the source image hashes, file provenance, and static verification. The AVB metadata was parsed. AVB signature verification, a full Android build and a phone boot test remain pending.

Proprietary files retain their original owners' licensing terms.
