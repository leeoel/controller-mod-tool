# controller-mod-tool (beta), DS4 fork

> [!WARNING]
> **This is a fork of [jun182/controller-mod-tool](https://github.com/jun182/controller-mod-tool) with extra,
> experimental mods for DS4 mode (blue light). Testing them is ENTIRELY AT YOUR OWN RISK.**
>
> - The DS4 mods were tested on **one controller only** (GameSir G8+ Bluetooth, firmware 2.20 base, with an iPhone
>   and a Mac). They may behave differently on yours, or not work at all.
> - They are **not made, reviewed or supported by jun182 or by GameSir**. Flashing them can brick your controller.
> - If you are not ready to lose your controller, don't flash them: use the
>   [original project](https://github.com/jun182/controller-mod-tool) or stock firmware instead.

Unofficial tool to add mods to game controller firmware. Supported controllers: **GameSir G8+ (Bluetooth
version)**, firmware 2.20, and **GameSir G8+ MFi (wired)**, firmware 8900 (build-only, see below). Pick the controller
type in the top row of the app. Terminal app for Linux, used with the arrow keys, Enter and Esc.

Other GameSir models (for example the X4) and other brands are **not supported**: the edit files only match the
firmware images listed above, and the app refuses any other file. The terminal app is Linux-only (it
uses Python's `curses` module and BlueZ's `bluetoothctl`); on Windows or macOS use the [browser version](https://leeoel.github.io/controller-mod-tool/web/app.html) below.

> [!CAUTION]
> **USE AT YOUR OWN RISK. NO WARRANTY. I AM MOST DEFINITELY NOT RESPONSIBLE FOR ANY DAMAGE.**
>
> - This is an **unofficial, experimental beta**. It is **not made, endorsed or supported by GameSir** (or any other
>   controller maker). "GameSir" and "G8+" are names of their owners, used only to say which hardware this works with.
> - Flashing modified firmware **can make your controller permanently unusable ("bricked")** and **may void its
>   warranty**.
> - The software is provided **"as is", without warranty of any kind**. The authors and contributors are **not
>   liable for any damage or loss of any kind**, whatever the cause, including but not limited to: mistakes or bugs
>   in this tool or its mods, a flat or low controller battery, a laptop that goes to sleep, loses power or loses
>   Bluetooth, a flash that is cancelled or interrupted for any reason, wrong use, or a controller or firmware
>   version this tool was not tested with.
> - Only use it if you accept that you alone are responsible for what happens to your controller.

## What it does

- Finds your controller over Bluetooth and shows which of the mods below it has.
- Lets you pick mods, builds that firmware from GameSir's **official firmware 2.20**, flashes it over Bluetooth and
  checks afterwards that the controller reports the new mods.
- Can also save a modded firmware file without flashing (to flash later, e.g. with GameSir's phone app),
  flash a firmware file as it is, or put the controller back on stock firmware.

### Mods (G8+ Bluetooth, Android mode = green light)

| Mod | Options | Status |
|---|---|---|
| Back buttons | stock (copy a face button) / independent: L4 = BUTTON_C, R4 = BUTTON_Z (set both paddles to unmapped, "null", in the GameSir app first) | tested |
| Input speed | Standard (~27 updates/s, stock) / Fast (~58/s) / Fastest (~115/s) | tested together with independent back buttons |
| Stick smoothing | Stock (two filters: ~24 ms + ~8 ms lag on slow moves) / Light (first filter off) / Off (both off) | tested on one controller: no idle jitter measured, feels good in games |
| Screenshot button | stock (phone screenshot: Volume Down + Power) / **Share** (seen natively as the Share button, e.g. by Nightjar; a Steam host can treat it as Quick Access) / Android Back / a keyboard key (Print Screen, F13 or any key combo you type) | Share and Back tested; keyboard key tested with F13 on a test build (2 bytes different from the current version) |
| Bluetooth address | stock (a new address every time you pair) / fixed (keeps the same address, so a phone's or PC's old pairing could stay valid) | **EXPERIMENTAL, NOT TESTED on any controller.** It may not help (the controller may still only accept the device paired last). Only try it on a controller you can afford to lose |

Faster input speed makes the Bluetooth radio work more often, so it probably uses more battery (not measured yet).
It can also disturb DS4 mode if your phone is paired with the controller in both modes. Combinations without the
back-button mod have not been tested on a controller yet; the app warns about them.

### DS4 mode mods (this fork, G8+ Bluetooth): EXPERIMENTAL, at your own risk

Aimed at lower input lag in **DS4 mode (blue light)** on an iPhone. You still flash them in Android mode (green), like
every other mod. **Testing them is entirely at your own risk** (see the warning at the top).

| Mod | Options | Status |
|---|---|---|
| Classic Bluetooth sniff (DS4 mode) | stock / **leave sniff** (the controller leaves the host's power-saving sniff mode whenever the host starts it, so reports go out at every poll) / refuse sniff | leave sniff: **tested on one controller** (iPhone, Mac): works and felt faster on the iPhone; uses more battery in DS4 mode. Refuse sniff: **no gain measured**, kept for testing only |
| Start mode | stock / **DS4**: Home alone starts DS4 mode (blue) and reconnects the phone paired in it; Home + X = DS4, Home + B = mode 9 (X and B swapped). Home + A (Android) and Home + Y (Switch) unchanged | **tested on one controller**: starts, pairs and reconnects in DS4 mode on an iPhone |
| M button (DS4 mode) | stock / touchpad click (like Capture) | **EXPERIMENTAL, NOT TESTED on any controller** |

The browser version has a **DS4 / iPhone** preset: Stick smoothing Light + leave sniff + DS4 start mode (file
`g8-bluetooth-firmware-7.51544.zip`). That exact build was tested on one controller. Stick smoothing Off adds
nothing in DS4 mode (its second filter only runs in Android mode), so the preset uses Light.

**After flashing with DS4 start mode:** Home alone starts DS4 mode. For the next update, turn the controller on with
**Home + A** (Android, green) and put it in pairing mode. If a Mac or PC was ever paired with the controller, remove it
in that computer's Bluetooth settings first, or flashing fails with "Unsupported device". If the iPhone does not find
the controller in DS4 pairing mode, pair it in Switch mode (Home + Y) and then switch to DS4 with Home + X.

**What we measured** (Mac, DS4 mode, `python3 -I tools/hidrate.py`; macOS only):

- macOS puts game controllers into 15 ms sniff on purpose (its Bluetooth log says
  `applyHIDSniffIntervalGameControllers ... shifting to 15.00 ms`); iOS probably does the same (not measured).
  With leave sniff the Mac polls about every 1.25 ms (~340 reports/s), but it starts sniff again about 7 times a second,
  which leaves 30-140 ms gaps between reports. The host decides this, so the controller can't raise the Bluetooth
  polling rate further on its own.
- The controller updates the stick data every 1-2 ms, so its own sampling is not the bottleneck.
- Refuse sniff (link policy without sniff) did not help: the controller still accepted the host's 15 ms sniff and then
  stayed in it.

### G8+ MFi (wired, Android/HID mode): build-only

The app builds `G8-Plus-MFi-firmware-99xx.zip` from GameSir's **official firmware 8900**; you copy it to your phone
and flash it with the GameSir phone app ("local file"). The app does not flash the MFi itself. With the controller
plugged into the laptop it shows the USB mode and, for builds made by this app, which mods are installed (read from
what Linux already knows about the device; nothing is sent to the controller).

| Mod | Options | Status |
|---|---|---|
| Back buttons | stock (copy a face button) / independent: L4 = BUTTON_C, R4 = BUTTON_Z (set both paddles to unmapped, "null", in the GameSir app first) | tested |
| Home button | stock (held back ~0.8 s, Home + D-pad = volume) / remove Home button delay (Home + D-pad volume shortcut removed) | tested together with independent back buttons |
| Stick smoothing | Stock / Light (first filter's averaging off, est. 1-3 ms faster) / Off (also the second filter, "anti_shake", which GameSir's app has no switch for; est. ~3 ms more) | tested (no idle jitter measured, fine in games) |
| Screenshot button | stock (phone screenshot) / **Share** (seen natively as the Share button) / Android Back | tested |

**File names:** `G8-Plus-MFi-firmware-99<number>.zip`, where the number is the sum of the chosen mods:

| Mod | Number |
|---|---|
| Independent back buttons | 1 |
| Remove Home button delay | 2 |
| Stick averaging off | 4 |
| Screenshot = Android Back | 8 |
| Screenshot = Share | 16 |
| Stick smoothing Off (adds to 4) | 32 |

So 9901 = back buttons only, 9903 = back buttons + Home delay fix, 9907 = + stick averaging off, 9923 = + Share (9915 = + Back instead), 9955 = 9923 with stick smoothing Off. Starting at 9900 keeps the number above GameSir's
own firmware (8900), so the phone app accepts the file as a newer version, and the name tells you what's inside.

Files from this app also carry a one-byte build marker in the controller's descriptor, so the app can show which mods
are installed (tested: 9903 on a G8+ MFi, Android phone and Linux).

### Tested combinations

Combinations tested on a real controller (the app also marks these as "Tested combination"; anything else gets a
warning). Updated with each release.

**G8+ Bluetooth** (firmware 2.20)

| Back buttons | Input speed | Stick smoothing | Tested |
|---|---|---|---|
| independent | Standard | Stock | yes |
| independent | Fast | Stock | yes |
| independent | Fastest | Stock | yes |
| independent | Fastest | Light | yes |
| independent | Fastest | Off | yes |
| independent | Fastest | Off, screenshot = Share | yes |
| independent | Fastest | Off, screenshot = Android Back | yes |
| stock | Standard | Light + leave sniff + DS4 start mode (DS4 / iPhone preset, this fork) | yes, one controller (iPhone, Mac) |

**G8+ MFi** (firmware 8900)

| Back buttons | Home button | Stick smoothing | File | Tested |
|---|---|---|---|---|
| independent | stock | stock | 9901 | yes |
| independent | delay removed | stock | 9903 | yes |
| independent | delay removed | averaging off | 9907 | yes |
| independent | delay removed | averaging off, screenshot = Android Back | 9915 | yes |
| independent | delay removed | averaging off, screenshot = Share | 9923 | yes |
| independent | delay removed | smoothing Off, screenshot = Share | 9955 | yes |

## What it does NOT include

**No GameSir firmware is included or distributed here**, only our own code and small edit files (lists of
"position: new bytes"). The app gets the official firmware 2.20 one of these ways:

1. you put `g8-bluetooth-firmware-2.20.zip` next to `g8tui.py` or in a `firmware/` folder there; or
2. you pick the file in the app; or
3. only if you choose so in the app: it downloads it from GameSir's own update server and saves it to `firmware/`.

Whatever the source, the app only applies mods to a file that is byte-identical to the official 2.20
(sha256 `8e5d2d0c49eecbc9e9bad78adf11e9e43a501c088693c9fdd4eea46978768160`). For the MFi the same applies to
`G8-Plus-MFi-firmware-8900.zip` (ota.bin sha256 `3c35f03453e97eedcc0e47bc59423f8c4c27d242e651918114737a98c0774fc5`).

## Browser version (G8+ Bluetooth and G8+ MFi)

No install needed: open **https://leeoel.github.io/controller-mod-tool/web/app.html** in **Chrome or Edge** (Windows,
macOS, Linux or Android; Firefox, Safari and iPhone/iPad browsers can't talk to Bluetooth devices). Pick GameSir's
official firmware file (the page links to GameSir's download; it can keep the file in your browser so you pick it
only once), choose the mods or a preset (**Stock**, **Faster**, **Fastest**: every non-stock preset turns on the
independent back buttons and makes the screenshot button Android Back), then either save the zip for the GameSir phone app ("local
file") or flash over Bluetooth. To flash, the controller must be in Android mode (green light) **and in pairing mode**
(light flashing rapidly), not connected to a phone or PC. A flash takes about 3 minutes.

The **G8+ MFi (wired)** tab builds the MFi zip from the official 8900 file; flash it with the GameSir phone app
("local file"), like the terminal app. The page says when a combination has not been tested on a controller. The
fixed Bluetooth address mod is **EXPERIMENTAL and untested** there too.

It builds the same firmware as the terminal app, checked byte for byte. It can't read back which mods a controller
already has. Flashing over Bluetooth was tested with Edge on Windows and (this fork) Chrome on macOS.
The original, without the DS4 mods: https://jun182.github.io/controller-mod-tool/web/app.html

## Updates

The app shows its version in the top line (`python3 g8tui.py --version` prints it too). **Check for updates** in the
menu asks GitHub for the newest release and tells you; it never downloads or installs anything (in this fork it
still checks the original project's releases). Update with `git pull` in the app's folder. Versions follow [Semantic Versioning](https://semver.org); 0.x versions are beta.

## Requirements

- Linux with BlueZ (`bluetoothctl`) and Bluetooth LE. Tested on Arch-based CachyOS.
- Python **3.14** or newer (no extra packages, no root).
- The controller in **Android mode** (A + Home, green light). Turn your phone's Bluetooth off while flashing: if the
  controller is connected to the phone, the laptop can't see it.

## Download and run

There is nothing to install or build: the app is a Python script.

1. Download it: on this page click **Code > Download ZIP** and unzip it, or
   `git clone https://github.com/leeoel/controller-mod-tool`. (Without the DS4 mods: the original project's
   [latest release](https://github.com/jun182/controller-mod-tool/releases/latest).)
2. Open a terminal in that folder and start it:

```
python3 g8tui.py
```

The first time you build a firmware, the app offers to download GameSir's official firmware for you (or put the file
in a `firmware/` folder next to `g8tui.py` yourself).

## Use

Up/Down move, Left/Right or Enter change a mod, Enter runs an action, Esc goes back / quits. Before flashing:
charge the controller, plug the laptop in, keep both close together, and don't touch the controller until the
app says Done (about 2 minutes).

**How long a flash takes:**
- **G8+ Bluetooth** (flashed by this app over Bluetooth): about **2 minutes**, with a progress percentage. Keep the
  controller on and close by until the app says Done.
- **G8+ MFi** (flashed with the GameSir phone app over the cable): **under a second**. That is normal, not a failed
  update: the controller restarts with the new firmware straight away.

Optional: you can name your own controllers in `known_controllers.json` next to the script, for example
`{"A0:5A:59:12:34:56": "spare"}`. If you name one "spare" or "test", the app warns before flashing any other.

## If something goes wrong

- The flash failed but the controller still turns on in Android mode: flash again from the app.
- The controller doesn't work any more: hold **screenshot + Start for ~1 s** while it's on (recovery mode, blinking
  light blue) and update it with the **GameSir phone app**, or reset it to stock from this app.
- There is no guarantee that recovery works in every case (see the disclaimer above).

## How it works (short)

Firmware images are encrypted and protected by checksums. `g8fw.py` decrypts the official image, applies the edit
files in `mods/`, writes a one-byte marker (in the controller's HID descriptor, so the app can later read which mods
are installed), fixes the checksums, encrypts it again and checks that nothing else changed. `g8ota.py` sends it to the
controller over Bluetooth LE with the same update protocol the GameSir app uses.
`python3 g8tui.py --selftest` builds every mod combination and checks its marker (needs the official file, no network).

## Credits

The tool itself is **jun182**'s [controller-mod-tool](https://github.com/jun182/controller-mod-tool); this fork only
adds the DS4 mode mods, the DS4 / iPhone preset and `tools/hidrate.py`. Thank you, jun182!

Built on the work of **enij90** and their firmware patches for the Lenovo Legion G9 controller
(https://github.com/enij90/legion-g9-firmware), which runs on the same Jieli chip family. From that project we learned:

- how these Jieli firmware images are scrambled and how to unscramble them (the SFC keystream; the G8+ uses the same
  scheme with a different key, which we found ourselves),
- the approach of shipping no firmware: download the official image and apply small edit files (`offset:bytes`),
- how the back buttons are wired and remapped on a Jieli controller, which guided our G8+ work.

Our code is our own implementation; no code was copied from that project. Thank you, enij90!

## Licence

[MIT](LICENSE) for this project's own code and edit files. It covers nothing of GameSir's: their firmware stays
theirs, is not included here, and is downloaded by you from their own server.

This is an independent hobby project made for interoperability (letting the back buttons and sticks work as their
own inputs on Android and Linux). It is not affiliated with, endorsed by or supported by GameSir. If you represent
GameSir and have a concern, please open an issue and we will respond.
