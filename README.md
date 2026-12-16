![PowDroid logo](powdroid/gui/ressources/PowDroid_Vertical.png)

PowDroid is an off-device energy profiler for Android.
Simply run your application for a few minutes to generate a machine-ready output file containing various energy-related metrics.

> PowDroid 3 is a major rewrite: no more Go runtime or battery-historian, measurements with Perfetto, recording over Wi-Fi, markers and a new interface. Its CSV output (format v3) is not compatible with PowDroid 2.
> Please try it on your phones and [report problems](#-reporting-a-problem) with the debug log.

## 🔧 Setup

You need:
- An Android phone with *USB debugging* enabled (Android 5.0 or newer, Android 10 or newer for Perfetto).
- The [Android SDK platform tools](https://developer.android.com/studio/releases/platform-tools) (`adb`), version 29 or newer.

Then install PowDroid:
- **Application** (Windows, macOS, Linux): download it from the [releases](https://github.com/powdroid-project/powdroid/releases). The macOS application is not signed, so right-click it and choose *Open* the first time.
- **With pip** ([Python 3.11+](https://www.python.org/downloads/)): `pip install "powdroid[gui] @ git+https://github.com/powdroid-project/powdroid@v3.0.0"`, then run `powdroid-gui` (GUI) or `powdroid` (CLI). Without `[gui]`, only the CLI is installed and it needs no other Python package.
- **From the source code**: `pip install -r requirements.txt` (PyQt6 and matplotlib, for the GUI), then `python powdroid.py`.

PowDroid looks for adb in the `ADB` environment variable (or `--adb PATH`), then in the `PATH`, then in the Android SDK (`ANDROID_HOME`, `ANDROID_SDK_ROOT`, or the folder where Android Studio installs it).

On Linux, adb needs the udev rules to access a phone over USB: install them (e.g. the `android-sdk-platform-tools-common` package) and add your user to the `plugdev` group.

## 🚀 Getting started

### Optimal test conditions

- Disable the Battery Saver Mode
- Disable screen timeout
- Set the brightness and sound level at 50%
- Kill running apps and background services
- Start with the battery below 100% (right after a full charge, the battery voltage is higher than usual)
- Record long enough to consume at least 20 mAh (often 5 to 10 minutes). PowDroid shows the uncertainty of the results and warns you when the session is too short
- Some phones (e.g. Pixel 3a) don't report their coulomb counter (`adb shell dumpsys battery` shows `Charge counter: 0`). PowDroid then estimates the energy from the battery level, which needs a much longer session: a drop of at least 10% of the battery

### Initial configuration

First, activate *USB Debugging* in your Android phone in *developer options*.
To verify and facilitate the use of PowDroid, it is advised to do the first "handshake" between your phone and the computer: connect the phone through USB and type `adb devices` in a terminal.
On your phone a prompt should appear asking for permission for debugging. If the computer is your personal computer and safe, you should check *Always allow from this computer*.

### Graphical interface (GUI)

Run the application, `powdroid-gui`, or `python powdroid.py` without arguments.
Choose your phone on the home page, click *Start recording*, then follow the instructions: unplug the phone, run your scenario, click *Stop*, and plug the phone back in.

Results are written to `~/PowDroid` by default (you can change it on the home page). The report page shows the summary, the charts, the data, and can export an HTML report.

### Command line interface (CLI)

Run `powdroid -o csv` (or `python powdroid.py -o csv`) and follow the instructions on screen.
While recording, type a label and press ENTER to add a marker, or press ENTER alone to stop.

Main options:
- `-o csv,html`: also write the HTML report
- `-d DIR`: output folder (default: the current folder)
- `-s SERIAL`: the phone to use, when several are connected
- `--duration SECONDS`: record for this long without asking anything
- `--connect HOST:PORT`: connect to a phone over Wi-Fi first
- `--no-perfetto`: use the battery statistics only
- `--reprocess PowDroid_<date>.json`: process a saved session again, without the phone
- `--collect-pending`: collect a session that was recorded but not collected
- `--debug`: write the debug log

Use `--help` for all options.

### Recording over Wi-Fi

Over USB, the phone has to be unplugged while recording (the cable charges it), and plugged back in to read the data. With Wi-Fi debugging, the phone stays connected: PowDroid starts recording when the phone runs on battery, and reads the data as soon as you stop. With `--duration`, a whole session can run without anyone touching the phone (e.g. with UI Automator or Espresso).

In the GUI, click *Connect over Wi-Fi…* on the home page. In the CLI, use `adb pair` and `adb connect`, or `--connect HOST:PORT`. The phone and the computer must be on the same network.
The Wi-Fi connection used by adb adds a little to the measured energy, and the report warns about it.

### Markers

Add markers during a recording to mark the steps of your scenario: *Add marker* (or the M key) in the GUI, or type a label in the CLI.
Each marker starts a phase, and the reports give the energy and average power of each phase.

### Perfetto

On Android 10 and newer, PowDroid also records the battery with [Perfetto](https://perfetto.dev), Android's tracing service. It reads the coulomb counter in µAh twice a second (instead of whole mAh from the battery statistics), and the energy of each power rail on phones that measure them (mostly recent Pixels).
If Perfetto is not available, PowDroid tells you why and uses the battery statistics.
Untick *Use Perfetto* on the home page, or use `--no-perfetto`, to use the battery statistics only.

### What PowDroid changes on the phone

To record a session, PowDroid resets the battery statistics, stops the background apps (`am kill-all`), and turns on two battery statistics options (`full-wake-history` and `no-auto-reset`) that it turns off again at the end.
With Perfetto, it writes a trace to `/data/misc/perfetto-traces/` and deletes it once copied.

If PowDroid stops before reading the data (crash, Ctrl-C, closed while recording), the session is kept and can be collected later from the GUI home page or with `powdroid --collect-pending`.

## 📄 Output files

Each session produces:
- `PowDroid_<date>.csv`: one row per time interval during which nothing changed on the phone, with time, battery (level, voltage, charge, current, power, energy, temperature), the state of the components (screen, CPU, Wi-Fi, GPS, etc.), the app on screen and the wakelocks. With Perfetto, there is also one column per power rail. Empty cells mean unknown values: for example, there is no current, power or energy while the phone is plugged in.
- `PowDroid_<date>.json`: the device, the summary (energy, average power, consumed charge, etc.), the markers and phases, the warnings about the reliability of the results, and how the session was measured.
- `PowDroid_<date>.html` when requested: a report that works offline.
- The raw battery statistics (and the Perfetto trace) in the `dump/` folder.

## 🐞 Reporting a problem

If PowDroid fails with your phone or computer, record a session with the debug log on and attach it to your [issue](https://github.com/powdroid-project/powdroid/issues):
- CLI: add `--debug`. The log is written to `DIR/logs/` and its path is printed at the end.
- GUI: tick *Debug log* at the bottom of the home page, then click *Open folder* to find the log.

The log contains your phone's serial number and model, and paths on your computer: check it before posting it publicly.

## 🛠️ Development

- Tests: `python -m unittest discover tests` (no phone needed, `tests/fake_adb.py` simulates one)
- Lint: `ruff check .`
- Every push runs the lint, the tests and a package build. Pushing a tag such as `v3.0.0` builds the Python package and the applications, and attaches them to a draft GitHub release.

## 🤝 Contributors

The project is developed and maintained by:
- Olivier Le Goaër
- Adel Noureddine

Previous contributors : Fares Bouaffar (initial author), Pierre-Antoine Larguet, Alex Striedelmeyer, Julien Desprez, Nathan Lorit.
PowDroid was first released on [our old university git repository here](https://git.univ-pau.fr/powdroid/powdroid), and on [our old gitlab repository here](https://gitlab.com/powdroid/powdroid-cli).

## 🔗 How to cite this work?

To cite PowDroid, please cite our paper in the 2nd International Workshop on Sustainable Software Engineering (SUSTAINSE) at ASE 2021 conference.

- **[PowDroid: Energy Profiling of Android Applications](https://hal.archives-ouvertes.fr/hal-03380605v1)**. Fares Bouaffar, Olivier Le Goaer, and Adel Noureddine. In the Second International Workshop on Sustainable Software Engineering (SUSTAINSE)/(ASE'21), Melbourne, Australia, November 2021.

```
@inproceedings{bouaffar2021powdroid,
  title = {PowDroid: Energy Profiling of Android Applications},
  author = {Bouaffar, Fares and Le Goaer, Olivier and Noureddine, Adel},
  booktitle = {2nd International Workshop on Sustainable Software Engineering (SUSTAINSE), at ASE 2021},
  address = {Melbourne, Australia},
  year = {2021},
  month = {Nov},
  keywords = {Energy consumption; Android; Battery drain; Estimation; Tool}
}
```

## :newspaper: License

PowDroid is licensed under the GNU GPL 3 license only (GPL-3.0-only).
Chart.js, included in the HTML reports (`powdroid/core/vendor`), is licensed under the MIT license.

Copyright (c) 2021-2026, Université de Pau et des Pays de l'Adour.
All rights reserved. This program and the accompanying materials are made available under the terms of the GNU General Public License v3.0 only (GPL-3.0-only) which accompanies this distribution, and is available at: https://www.gnu.org/licenses/gpl-3.0.en.html
