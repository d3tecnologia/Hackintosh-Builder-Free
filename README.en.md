<div align="center">

# Hackintosh Builder Free

**Build your OpenCore EFI on Windows, with a graphical app and a few clicks.**
Hardware detection, compatibility check, official kexts, USB mapping and Apple Recovery, all in one app.

by **d3tecnologia** · 🇺🇸 English · 🇧🇷 [Português](README.md)

![Platform](https://img.shields.io/badge/platform-Windows-0A72E8)
![OpenCore](https://img.shields.io/badge/OpenCore-1.0.x-555)
![macOS](https://img.shields.io/badge/macOS-High%20Sierra%20→%20Tahoe-111)
![License](https://img.shields.io/badge/license-GPL--3.0-green)
![Languages](https://img.shields.io/badge/languages-EN%20%7C%20PT-orange)

<img src="docs/screenshots/en_2_compatibility.png" width="820" alt="Hackintosh Builder Free compatibility screen">

</div>

---

## What it is

**Hackintosh Builder Free** is a wizard for anyone who wants to try a **Hackintosh** at home without
paying for a consultant or memorizing the Dortania guide. Open the app on a Windows PC, go through 7
steps and you get:

- an **OpenCore EFI folder** ready for the USB drive, already checked by the official `ocvalidate`;
- a **USB port map** made right on Windows (`UTBMap.kext`);
- the **macOS Recovery** downloaded straight from Apple's servers;
- a **bootable USB drive**, written by the app itself (even for old PCs without UEFI);
- a **Mac app for after the install**, already on the USB drive: it copies the EFI to the SSD, creates a serial, adjusts the sound and undoes changes.

If it works, great: you have a Hackintosh. If you want to fine-tune it, the EFI is clean, organized and
easy to hand over to a professional.

> The engine that picks kexts, ACPI patches and `config.plist` is
> [OpCore-Simplify](https://github.com/lzhoang2801/OpCore-Simplify) by lzhoang2801.
> Hackintosh Builder Free adds the graphical interface, the new steps and the official-sources policy.
> Full credits in [NOTICE.md](NOTICE.md).

## What it does

| | Step | What happens |
|---|---|---|
| 1 | **Your hardware** | One click scans the PC with Hardware Sniffer (downloaded and hash-verified) and creates the report with the ACPI tables. |
| 2 | **Compatibility** | Shows, part by part, what works on each macOS and preselects the recommended version. Laptop dedicated graphics (Optimus) are disabled automatically. **Tahoe** is always allowed, with a clear warning when it needs community OCLP. |
| 3 | **Options** | **Old PC without UEFI** mode (legacy BIOS) · official and trusted kexts only · Intel Wi-Fi (AirportItlwm or itlwm) with pre-saved networks · **white Apple-style boot picker** · OpenCore boot entry protected from Windows · SATA drives shown as internal · more VRAM for Intel iGPUs. |
| 4 | **Map USB** | Optional. Plug a flash drive into each port: the port lights up green, the app counts the slots (macOS 15-port limit) and detects Bluetooth and the camera on its own. The EFI comes out with `UTBMap.kext`. |
| 5 | **Build EFI** | Downloads OpenCore and the kexts from official sources, verifies each file, builds the EFI, generates SMBIOS and validates with `ocvalidate`. Also lists BIOS settings and next steps. |
| 6 | **Recovery** | Downloads Recovery (High Sierra to Tahoe) straight from Apple, with progress bar and signature check. Works on its own. |
| 7 | **Write USB drive** | Formats the USB drive (with a warning and confirmation) and writes the EFI, the Recovery and, on old PCs, the OpenDuet legacy boot code. You leave with a drive ready to boot. |

## Screenshots

<table>
<tr>
<td><img src="docs/screenshots/en_1_hardware.png" alt="Your hardware step"><br><sub>1. Your hardware</sub></td>
<td><img src="docs/screenshots/en_3_options.png" alt="Options step"><br><sub>3. Options</sub></td>
</tr>
<tr>
<td><img src="docs/screenshots/en_4_usb_map.png" alt="Map USB step"><br><sub>4. Map USB</sub></td>
<td><img src="docs/screenshots/en_5_build_efi.png" alt="Build EFI step"><br><sub>5. Build EFI</sub></td>
</tr>
<tr>
<td><img src="docs/screenshots/en_6_recovery.png" alt="Recovery step"><br><sub>6. macOS Recovery</sub></td>
<td><img src="docs/screenshots/en_7_pendrive.png" alt="Write USB drive step"><br><sub>7. Write USB drive</sub></td>
</tr>
<tr>
<td><img src="docs/screenshots/boot_picker_white.png" alt="White OpenCore boot picker"><br><sub>White boot picker (OpenCanopy), in a UEFI virtual machine with no disks</sub></td>
<td><img src="docs/screenshots/boot_legacy_core2.png" alt="OpenCore menu on a legacy PC"><br><sub>The same menu on a PC without UEFI: virtual machine with an old BIOS and a Core 2 (Penryn) CPU, USB drive written by the app</sub></td>
</tr>
</table>

## How to use

1. Install **Python 3.13** from [python.org](https://www.python.org/downloads/windows/) and tick
   **"Add python.exe to PATH"**.
2. Download this project (**Code → Download ZIP**) and unzip it.
3. Double-click **`Iniciar Hackintosh Builder Free.bat`** ("iniciar" means "start"). The first time,
   it sets everything up on its own (1 to 2 minutes, needs internet).
4. Follow the steps. In the last one, **Write USB drive**, pick the drive and the app formats it and
   writes everything (Windows asks for administrator permission). If you'd rather do it by hand, the
   `EFI` and `com.apple.recovery.boot` folders are next to the `.bat`.

## Hackintosh on an old PC (Core 2 Duo and friends)

Got an old PC sitting around, no budget for new parts, and want to join the community? You can try.
Old boards that only boot in **BIOS mode** (no UEFI) use **OpenDuet**, OpenCore's official legacy
boot. The app handles it:

1. In **Your hardware**, the report shows whether the PC boots in legacy BIOS mode.
2. In **Options**, the **Old PC without UEFI** card is already on in that case.
3. In **Write USB drive**, the app erases the drive, creates a FAT32 partition on **MBR**, writes the
   boot code (`boot0` on the disk and `boot1f32` on the partition, the same as OpenCore's
   `BootInstall`) and copies OpenDuet, the EFI and the Recovery.
4. On the old PC, put the USB drive first in the boot order. If you only see a blinking cursor, try
   another USB port (prefer USB 2.0, on the back of the case) or another drive.

What to expect, straight up:
- **CPU:** macOS needs **SSE4.1**. Penryn-series Core 2 (45 nm) has it; older Core 2 (65 nm) doesn't
  and can't run modern macOS. The **Compatibility** step checks this for you.
- **macOS version:** the older the PC, the older the version. The Compatibility step shows how far each
  part goes.
- **Graphics:** old cards only get acceleration on older macOS versions. Without it the system boots
  but runs slowly.
- On CPUs without the RDRAND instruction (Sandy Bridge and older, Core 2 included), the app uses
  `HfsPlusLegacy.efi` instead of `HfsPlus.efi`, which would freeze the boot.

It's a project for the curious: for learning, tinkering and fun. For daily use, a newer PC is far
less hassle.

The app opens in your Windows language (English or Portuguese); switch with the 🌐 selector in the sidebar.
If something goes wrong, details are saved to `%LOCALAPPDATA%\Hackintosh Builder Free\erros.log`.

## Integrity and transparency

The goal is a **clean EFI, vanilla by default**, with nothing hidden:

- **Official sources.** Each kext comes from the Releases of Acidanthera, Dortania, OpenIntelWireless
  or the original author. Forks and mirrors are left out unless you tick "Use anyway". The full source
  list is in [`app/kext_sources.py`](app/kext_sources.py).
- **Everything hash-verified.** Each download is checked against the SHA-256 published by GitHub, a hash
  pinned in the app, or the repository hash. Files that don't match are deleted.
- **Tools too.** Hardware Sniffer and usbdump only run after being verified.
- **Apple-signed Recovery.** Every chunk of the image is checked against the signed chunklist.
- **No Apple files are distributed** with the app, and your PC's saved Wi-Fi networks are never read.
- **Open source.** Anyone can read, check and run it.

"Vanilla by default" means following the Dortania guide with official kexts. Community kexts you tick
yourself and community OCLP for Tahoe are your call.

## Disclaimer

**Experimental and educational** project, with no warranty. The macOS license only allows use on
Apple hardware: whoever installs it is responsible for its use. Test on a separate SSD and back up
your data. Some antivirus tools are wary of a `.bat` that downloads tools: the code for everything it
does is right here in the repository.

**Mac app in testing:** the post-install part is new and was tested on virtual disks, not yet on many PCs. Keep
your install USB drive: you can start the PC from it and undo any change.

## For developers

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python run.py
```

- Test without Windows using the sample reports in `samples/` (made up).
- `HBF_LANG=en` or `HBF_LANG=pt` forces the language; `HBF_USB_DEMO=1` simulates a PC in the Map USB step.
- Translations live in `app/i18n_en.py`; check them with `python tools/check_translations.py`.

## Credits

Created by **d3tecnologia**. Built on the work of:
[OpCore-Simplify](https://github.com/lzhoang2801/OpCore-Simplify) (lzhoang2801, BSD-3) ·
[OpenCorePkg, OcBinaryData and kexts](https://github.com/acidanthera) (Acidanthera) ·
[OpenIntelWireless](https://github.com/OpenIntelWireless) ·
[USBToolBox](https://github.com/USBToolBox/tool) (Dhinak G, MIT) ·
[Hardware Sniffer](https://github.com/lzhoang2801/Hardware-Sniffer) ·
[Dortania](https://dortania.github.io/OpenCore-Install-Guide/).
Details and licenses in [NOTICE.md](NOTICE.md).

## License

Copyright (C) 2026 **d3tecnologia**, under the [GPL-3.0](LICENSE) license. You may use, study, modify and share
it. In return, your version must **keep the credits**, **stay open source** under the same license and **use
another name**. Full terms are in [NOTICE.md](NOTICE.md). The OpCore-Simplify engine stays under its original
author's BSD-3 license.

<sub>Keywords: hackintosh, opencore, efi, opencore efi generator, hackintosh from windows,
usb mapping, utbmap, usbtoolbox, macos recovery, opencanopy, kexts, dortania, macOS Tahoe, Sequoia,
Sonoma, Ventura, Monterey, build hackintosh efi, install macOS on PC,
core 2 duo hackintosh, old pc hackintosh, opencore legacy bios, openduet, mbr usb, hackintosh without uefi.</sub>
