# emerald vendor recovery — lineage-24.0 / Android 17

STATUS: INCOMPLETE — reconstruction from rom/vendor.img, system_ext.img and product.img; 14 original vendor-list entries are absent from every searched filesystem image; all 11 firmware images have now been restored.

Recovered 1962 unique files (1963 original list entries, including one duplicate).
The supplied image reports Android 17 / SDK 37 and was built on 2026-10-16.
Its fingerprint retains the stock Android 15 string; the fingerprint alone does not identify its runtime version.

Generated Android.bp, Android.mk, emerald-vendor.mk and BoardConfigVendor.mk using LineageOS extract-utils lineage-24.0. The source device tree is xaveroprjkt/device_xiaomi_emerald lineage-24.0; exact commits and the source image SHA-256 are recorded in recovery/sources.json.

Blobs were copied from their installed destination paths without reapplying stock-ROM blob fixups. Renamed libraries already have the expected SONAME. The device extraction script's dependency-name mappings were retained. This repository does not reconstruct the deleted repository's Git history.

## Missing inputs

14 entries from the current device list were not found; see recovery/missing-files.json.

- All 11 requested files outside vendor were recovered from system_ext.img and product.img provided by the user.
- 14 entries reside in vendor but are absent from the image: five MiSound files, vendor/lib/egl/egl.cfg, five MEOW graphics libraries, and three FPS actor/record libraries. No same-name or unrelated-ROM substitutes were used.
- All eleven radio firmware images have been restored from the supplied ROM, with SHA-1-checked packaging rules and AB_OTA_PARTITIONS. Exact bytes and hashes are recorded in recovery/firmware-provenance.json. The lk and preloader images do not match the two old pins in the original device list; the recovered list deliberately pins the actual supplied ROM files and does not claim they are the old pinned versions.

The device audio_effects.xml references libmisoundfx.so, and aurisys_config.xml references libmisound.so. Therefore absent MiSound files are relevant to runtime even though none of the recovered ELF files directly lists them in DT_NEEDED. The corresponding configurations installed in the supplied ROM do not reference MiSound. An UNAPPLIED patch, recovery/align-audio-with-source-rom.patch, copies the two source-ROM audio configurations into the device tree. This provides an evidence-based way to align with the supplied ROM, but still requires audio testing. The device tree was not modified.

## Checks performed

- SHA-256 verification for every recovered blob.
- All generated blob references are checked by recovery/verify.py; see recovery/verification.json for current counts.
- ELF files were parsed and SONAME checked; see recovery/elf-audit.json for current counts.
- No recovered ELF directly depends by basename on a file in the missing list. This does not validate dynamically loaded plugins, symbol versions, VINTF, SELinux, or all dependencies provided by Android source.
- No complete Android build or phone boot test was performed. Kernel/firmware compatibility has not been established for this reconstruction.

## Use and regenerate

Place this directory at vendor/xiaomi/emerald in a matching Android source tree. Keep the standalone vendor/mediatek/ims dependency specified by the device tree. No IMS patch from the older Android 16 recovery was applied.

With tools/extract-utils from lineage-24.0, run from the Android root:

```sh
python3 vendor/xiaomi/emerald/recovery/regenerate.py
python3 vendor/xiaomi/emerald/recovery/verify.py
```

verify.py distinguishes integrity success from INCOMPLETE recovery. Its zero exit status means the available files and build references passed integrity checks, not that the original file list is complete.

Do not run stock extract-files.py fixups on these already built ROM blobs. Original lists and extraction script are preserved under recovery for reference. No source image, device-tree audio configuration, or remote repository was modified. Tools were run locally on Windows; actual Android compilation requires the full source and Linux build environment.

Proprietary binaries retain their original owners' licensing terms. No new redistribution rights are implied.

## Full image-package review

All 21 supplied images were hashed and their identifiable filesystem/boot/AVB headers inspected. AVB signatures were not cryptographically verified. See recovery/source-images.json. The 14 absent file names were searched in system, system_ext, product and the extracted vendor filesystem; no matches were found. They cannot be recovered byte-for-byte from this package.

The source boot contains 5.10.269-HayaseYuuka-MillenniumTeam-android12-9+. Its compressed kernel is NOT byte-identical to Image.gz currently served by xaveroprjkt/device_xiaomi_emerald-kernel lineage-23.2. See recovery/kernel-comparison.json. The supplied ROM kernel and external branch are distinct choices; this recovery does not establish interchangeability of their modules.

To align audio with the source ROM, from the Android root and only against an unchanged matching device tree:

```sh
git apply --check vendor/xiaomi/emerald/recovery/align-audio-with-source-rom.patch
git apply vendor/xiaomi/emerald/recovery/align-audio-with-source-rom.patch
```

These instructions concern the source configuration difference, not a verified boot fix. No phone partitions were accessed or changed during this full-package review.
