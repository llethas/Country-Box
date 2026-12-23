# Changelog

## 1.0.13-fps — 2026-12-22

- **Video > Frame rate** has a new **120 (experimental)** option, applied at the next start. On a screen below 120 Hz the
  game stays at 60 fps unless you pick "Use 120 anyway" in the warning the launcher and the F1 menu show.
- Tropical Freeze: 120 fps now covers update 1.0.2 as well as 1.0.0.
- Returns HD 1.0.0 and 1.1.0: 120 fps with halved frame steps, ported from Unbarreled, including its barrel-shot fix (pull request #70; not yet tested here).

## 1.0.12 — 2026-12-12

### 🙏 Sorry, Windows players

**1.0.11 shipped a Windows download that couldn't build either game, and setting it up from RecompLauncher didn't
work on Windows either. That's on me, and I'm sorry for the time it cost you.**

I'm a student, receiving help from some pretty nice people, and doing what I can with the resources I have, time
included. The Windows build is still experimental: this version fixes what broke, and I'll keep working on it.

Nevertheless, thanks to everyone for the support and attention, and for the logs, the testing and the patience.

— Walt

---

A fix for Windows. Nothing changes in how the games play on Linux and Steam Deck.

- **Windows: both games build again** — on 1.0.11, Prepare stopped near the end on Windows for both games with a
  linker error (`undefined symbol: kern_free_thread_count`): a function added for Returns HD 1.1.0 was only in the
  Linux side of the runtime. Contributed by [@llethas](https://github.com/llethas)
  ([#58](https://github.com/zWalt01/Country-Box/pull/58), [#55](https://github.com/zWalt01/Country-Box/issues/55),
  [#56](https://github.com/zWalt01/Country-Box/issues/56), [#57](https://github.com/zWalt01/Country-Box/issues/57),
  [#60](https://github.com/zWalt01/Country-Box/issues/60)); thanks to [@VGEsoterica](https://github.com/VGEsoterica),
  [@aetmgh](https://github.com/aetmgh) and [@R4MR0D87](https://github.com/R4MR0D87) for testing it on Windows.
- **RecompLauncher on Windows finds Country-Box** — the RecompLauncher file only named the Linux programs, so on
  Windows its setup and Play had nothing to start. It now names `country-box-launcher.exe` too, and RecompLauncher's
  settings, saves and logs pages look in the `Country-Box-data` folder next to it.
- **The Windows build is marked experimental** — in the launcher (next to the version, on every screen) and in the
  README.

## 1.0.11 — 2026-12-10

Both games prepare once more after updating (the runtime changed), so the first start takes a few minutes longer.

- **Returns HD 1.1.0 is supported** — the launcher accepts a copy of the base game (1.0.0) or the base game with its
  1.1.0 update, and prepares the one you have. There are no shader lists for 1.1.0 yet, so shaders are translated
  the first time they appear and you may see a short hitch then. Contributed by [@llethas](https://github.com/llethas)
  ([#45](https://github.com/zWalt01/Country-Box/pull/45), [#22](https://github.com/zWalt01/Country-Box/issues/22), [#48](https://github.com/zWalt01/Country-Box/issues/48)).
- **Windows download** — Country-Box now ships a Windows x86-64 zip next to the Linux AppImage, built
  by GitHub from the same sources. Movies on Windows use Cisco's OpenH264, downloaded from Cisco during Prepare and
  checked by its hash (it can be turned off). Tested under Wine; reports from real Windows machines are welcome.
  Contributed by [@llethas](https://github.com/llethas) ([#52](https://github.com/zWalt01/Country-Box/pull/52),
  [#32](https://github.com/zWalt01/Country-Box/issues/32)), on top of the port by
  [@testsenvergonha-sys](https://github.com/testsenvergonha-sys).
- **Movies show their last picture** — the decoder kept back the final frame of the title and intro movies, which
  stopped one frame early. Contributed by [@llethas](https://github.com/llethas)
  ([#47](https://github.com/zWalt01/Country-Box/pull/47)).
- **GPU memory imports clean up safely** — a failed import no longer closes a file descriptor the driver may already
  have closed. Contributed by [@llethas](https://github.com/llethas) ([#46](https://github.com/zWalt01/Country-Box/pull/46)).
- **The "move your data" screen's buttons work again** — on the screen that offers to move the old data folder, the
  four buttons did nothing and only Esc left it. Contributed by [@llethas](https://github.com/llethas)
  ([#51](https://github.com/zWalt01/Country-Box/pull/51)).
- **The Prepare bar no longer jumps back** while the shaders are prepared. Contributed by
  [@llethas](https://github.com/llethas) ([#49](https://github.com/zWalt01/Country-Box/pull/49)).
- **Clearer Advanced settings** — the virtual core gate's On/Off was shown inverted (your saved value keeps its
  meaning), the unused 1 ms timer option is gone, the pipeline library option shows Automatic, and Reset all also
  resets the bindings. Contributed by [@llethas](https://github.com/llethas) ([#53](https://github.com/zWalt01/Country-Box/pull/53)).
- **Quit asks first** — the in-game menu has a Quit tab and both it and the launcher ask before closing. Contributed
  by [@llethas](https://github.com/llethas) ([#54](https://github.com/zWalt01/Country-Box/pull/54)).
- **RecompLauncher: one data folder, and your old saves still come with you** — the one-time copy of your whole old
  data into the game's folder (1.0.10) is gone, with its marker and the extra paths in the RecompLauncher file. Coming
  from 1.0.9 or earlier, the launcher now brings over only each game's saves and settings from the old
  `Country-Box-data` folder next to the game, and only where the game's own folder has none; nothing is replaced and
  the old folder is left as it was. Contributed by [@Xarishark](https://github.com/Xarishark)
  ([#42](https://github.com/zWalt01/Country-Box/pull/42)), with the saves step added on top.

## 1.0.10 — 2026-12-04

Both games prepare once more after updating (the shader translator and the lifter changed), so the first start takes
a few minutes longer.

- **A cause of random softlocks on NVIDIA fixed** — on NVIDIA under Linux the game could freeze at any point (the driver logged
  `Xid 32`): the thread that records the GPU's commands now makes sure everything it wrote is visible before the
  work is submitted. Contributed by [@llethas](https://github.com/llethas)
  ([#35](https://github.com/zWalt01/Country-Box/pull/35), [#33](https://github.com/zWalt01/Country-Box/issues/33)).
- **Tropical Freeze 1.0.2 is supported** — the launcher accepts a copy of the base game (1.0.0) or the base game with
  its 1.0.2 update, and prepares the one you have. Contributed by [@llethas](https://github.com/llethas)
  ([#43](https://github.com/zWalt01/Country-Box/pull/43), part of [#22](https://github.com/zWalt01/Country-Box/issues/22)).
- **Tropical Freeze at a native 120 Hz (experimental, off by default, 1.0.0 only)** — the game runs its own
  simulation and drawing at 120 Hz. Turn it on with `CB_DKCTF_120=1 %command%` and a 120 Hz display; moving
  platforms and some collisions are not fully tested yet. Contributed by [@cat99sky](https://github.com/cat99sky)
  ([#34](https://github.com/zWalt01/Country-Box/pull/34)); timing sites from theboy181's patch.
- **Freeze reports** — when the game stops presenting frames for 10 seconds while the GPU still has work, the log
  says where the GPU stopped, which helps the next softlock report. It also lists the `MP4_`/`CB_` settings the game
  started with (paths left out). `CB_WATCHDOG=0` turns it off. Contributed by
  [@llethas](https://github.com/llethas) ([#40](https://github.com/zWalt01/Country-Box/pull/40)).
- **Launcher settings don't blink anymore** when you change a value, a click on the left or right half of an option
  steps it that way, and the in-game settings boxes are the same size on every row. Contributed by
  [@llethas](https://github.com/llethas) ([#37](https://github.com/zWalt01/Country-Box/pull/37),
  [#38](https://github.com/zWalt01/Country-Box/pull/38), [#41](https://github.com/zWalt01/Country-Box/pull/41)).
- **Windows: builds from source (experimental)** — the runtime, launcher and build scripts compile for Windows x86-64.
  There is no official Windows download yet. Contributed by
  [@testsenvergonha-sys](https://github.com/testsenvergonha-sys) ([#39](https://github.com/zWalt01/Country-Box/pull/39)).
- **Tropical Freeze renders again on NVIDIA under Wayland** — with NVIDIA's driver on a Wayland desktop, the driver
  refused a large block of game memory, so the title screen and the levels rendered broken
  ([#26](https://github.com/zWalt01/Country-Box/issues/26)). Country-Box now opens its window through XWayland there,
  which renders correctly. `SDL_VIDEO_DRIVER=wayland %command%` (or `MP4_NVIDIA_WAYLAND=1`) keeps native Wayland.
  Thanks to [@Xentor0206](https://github.com/Xentor0206) for the logs and for finding that X11 works.
- **More of Tropical Freeze's particles show up, without a hitch the first time** — 7 of the 48 particle programs
  still drew nothing in 1.0.9, and the pipelines with a geometry stage are now prepared ahead like the others.
  Contributed by [@llethas](https://github.com/llethas) ([#29](https://github.com/zWalt01/Country-Box/pull/29)).
- **RecompLauncher keeps everything with the game** — when RecompLauncher starts Country-Box, builds, saves, settings
  and logs now live in the folder RecompLauncher gives the game, so its settings page, backups, cloud saves,
  Uninstall and Move see them. The first start copies your current data in; nothing is moved or deleted.
  RecompLauncher installs the updates there, so Country-Box doesn't update itself. Contributed by
  [@Xarishark](https://github.com/Xarishark) ([#30](https://github.com/zWalt01/Country-Box/pull/30)).
- **Launcher settings: the arrows pulse when a value changes and turn grey at the end of the range** — contributed by
  [@llethas](https://github.com/llethas) ([#31](https://github.com/zWalt01/Country-Box/pull/31)).

## 1.0.9 — 2026-11-25

Heads up: you may see a bit more movement in Country-Box from now on. My final exams are over (and they went
well!), so I have more time for it again.

- **Tropical Freeze's particle effects are back (experimental)** — bubbles underwater, balloon pops, the clouds and
  stars when an enemy is defeated, banana coin shine, smashed rocks. The game draws them with *geometry shaders*,
  a shader stage Country-Box ignored, so every particle reached the GPU as a bare dot. Contributed by
  [@llethas](https://github.com/llethas) ([#27](https://github.com/zWalt01/Country-Box/pull/27)), combined with our
  own branch for the same fix ([#17](https://github.com/zWalt01/Country-Box/issues/17)). Tropical Freeze prepares its
  shaders once more after updating. A short hitch can still happen the first time an effect appears.
- **Local two-player co-op (experimental, off by default)** — a second controller joins as player 2 in both games.
  Contributed by [@oSyphon](https://github.com/oSyphon) ([#25](https://github.com/zWalt01/Country-Box/pull/25)). Turn
  it on with `MP4_COOP=1` (Steam launch options: `MP4_COOP=1 %command%`) or `coop = 1` in the game's `mp4.ini`.
  Player 2 has no rumble or gyro yet.

## 1.0.8 — 2026-11-22

- **Preparing a game works again when the AppImage is in a folder with spaces** (for example
  `~/Downloads/Tropical Freeze/`). Since 1.0.7 the build tools live next to the AppImage, and the bundled build kit
  (used on the Steam Deck and on PCs without a compiler) split that folder's name in two, so the compiler stopped with
  "no such file or directory". Found and fixed by [@llethas](https://github.com/llethas)
  ([#20](https://github.com/zWalt01/Country-Box/issues/20), [#21](https://github.com/zWalt01/Country-Box/pull/21)) —
  thank you!

## 1.0.7 — 2026-11-21

- **Windows support is on its way, thanks to [@testsenvergonha-sys](https://github.com/testsenvergonha-sys)**
  ([#19](https://github.com/zWalt01/Country-Box/pull/19), closes [#5](https://github.com/zWalt01/Country-Box/issues/5)).
  They ported Country-Box's core and launcher to Windows x86_64, a huge piece of work that I honestly never expected
  anyone to do for this project. Thank you so much! The code is in this version; a Windows download isn't ready yet
  (I don't have a Windows machine to build and test it), but it's coming very soon.
- **Everything in one folder.** Country-Box now keeps everything it writes (your games' builds, saves, settings,
  logs, its own Python and temporary files) in one folder, `Country-Box-data`, next to the AppImage (or next to the
  extracted tarball). Delete that folder and Country-Box is gone completely; nothing is left in your home folder.
- **You choose where, and your saves stay safe.** The first time you open 1.0.7 with your current library, it asks:
  keep it where it is (nothing changes, and it won't ask again), move it next to Country-Box, or move it to a folder
  you pick. Before anything moves, **a copy of your saves goes to your Desktop** (`Country-Box saves backup <date>`,
  with a note on how to put them back), and the saves move with your games too, so they end up in two places.
  *Move library* (About tab) works the same way. Starting a game straight from Steam never moves anything.
- After moving, each game's next *Prepare update* rebuilds it from scratch (about 10 minutes for Returns HD on my
  PC, under 3 for Tropical Freeze).
- **A tarball download** next to the AppImage (`Country-Box-linux-x86_64.tar.gz`), for those who prefer not to use
  AppImages. It updates itself the same way.
- **Command-line options for everything** (`--help` lists them): `--skip [GAME]` starts the game you played last
  without opening the launcher; `--fullscreen`, `--windowed` and `--resolution WxH` for that run; `--data-dir DIR`;
  `--no-update`.

## 1.0.6 — 2026-11-17

Heads up: this one is **lightly tested**. I'm buried in university exams right now, so instead of sitting on these
fixes until I can test every corner, I'm putting them out so anyone who needs them can use them today. If something
breaks, please open an issue (or, if you figure it out yourself, even better: tell me how!). Thanks for your
patience, and wish me luck on my exams.

- **Rumble in Tropical Freeze.** It never reached any controller: the game asks for a different kind of vibration
  handle than Returns HD, and Country-Box dropped all of them. It vibrates now (tried with one real controller). The
  log also says what happened with the first rumble (`input: first rumble …: the gamepad took it`, or why not)
  ([#8](https://github.com/zWalt01/Country-Box/issues/8)).
- **Fewer shader hitches in Tropical Freeze.** The game rewrites a few bytes of each shader at every launch, and those
  bytes made the same shader look new every time. They're ignored now and the shipped lists were rebuilt: on a clean
  install, the shaders translated while playing a level dropped from 74–90 to 16 (the 16 left are built by the game at
  run time and can't be prepared ahead). Tropical Freeze prepares its shaders once more after updating, and it's
  faster too (about 10.7 s → 6 s on my PC) ([#13](https://github.com/zWalt01/Country-Box/issues/13)).
- **Installing from RecompLauncher.** It didn't work properly: after picking your copy, setup stopped with "Its setup
  program is missing", so installing and launching from RecompLauncher wasn't reliable. Country-Box's RecompLauncher
  file pointed at the wrong program. That file is fixed now, and RecompLauncher reads it straight from this
  repository, so the fix applies without waiting for a new version. This should fix it; I'm on it and testing it on
  a Steam Deck right now.
- **Steam Deck: prepare the game on the Deck itself.** SteamOS has no compiler, so until now a Deck could only play a
  build made on a PC. Country-Box now carries the tools it needs to prepare the game. They are used only while a game
  is being prepared, and nothing is installed on your system. Because of that, **the download grows from about 10 MB
  to about 200 MB**. This is the least tested part of the release: I haven't had the time to run a full Prepare on a
  real Deck yet, so if you try it, please tell me how it went in
  [#15](https://github.com/zWalt01/Country-Box/issues/15).
- **An update never takes PLAY away.** After updating Country-Box, your games keep playing as before; *Prepare
  update* is optional and brings the newest fixes when you like. Until now the card asked you to prepare first, which
  on a Steam Deck meant you couldn't play.
- **B exits** Country-Box from the Games tab (handy on the Steam Deck).
- About: the text no longer runs past the bottom of the panel on the Steam Deck's screen.
- Steam Deck: with FSR on, the picture looked blocky. The Deck's screen is only slightly taller than the game's
  picture, and FSR is made for bigger enlargements; for small ones the regular scaling is used now, which looks
  smoother.
- Start a game directly, skipping the launcher: `--returns` or `--freeze` (also `--play returns` / `--play freeze`),
  handy as Steam launch options or in a desktop shortcut. If the game can't start yet, a window tells you why
  ([#6](https://github.com/zWalt01/Country-Box/issues/6)).
- RomFS mods (`MP4_ROMFS_MODS`) work again: an overlay that replaces a game file was always refused, because the
  original was hashed from a packed image that these builds don't use. Thanks to cat99sky
  ([#9](https://github.com/zWalt01/Country-Box/pull/9)).
- For developers: the `MP4_TRACE=perf` slow-frame line also shows `drain` and `other` (the frame time not spent
  waiting), so a slow frame's time adds up ([#12](https://github.com/zWalt01/Country-Box/issues/12)).

## 1.0.5 — 2026-11-14

- *Donkey Kong Country Returns HD* now accepts copies of the **physical cartridge**. Until now the launcher only
  recognised the eShop version and called a cartridge copy incompatible, even though it is the same game
  ([#7](https://github.com/zWalt01/Country-Box/issues/7)).
- After updating, each game asks for a quick Prepare (a few seconds on PC; your saves and settings stay).
- A reminder: **save states are still experimental** (F5 saves, F6 loads; Select+Start opens the menu). I haven't
  received any feedback on them yet, so if you try them, please tell me how it went in
  [#3](https://github.com/zWalt01/Country-Box/issues/3) or a new issue — even "it worked fine" helps.

Thank you for playing and for every report so far. Any feedback is appreciated: it's what helps me make Country-Box
better.

## 1.0.4 — 2026-11-13

- **Save states (experimental).** F5 saves, F6 loads; with a controller, Select+Start opens the menu with *Save
  state*, *Load state* and *Load older state*. The last 3 states are kept, so a save made mid-fall can be undone, and
  they only work while the game stays open (closing it deletes them). They have not been deeply tested yet, so I
  can't promise they work in every level or on every machine: a load can be refused after some level changes, the
  sound may skip for a moment, and each state is about 2 GB on disk (under a second on a fast SSD, longer on a
  microSD card). **Feedback is needed to polish them**: if a save or load fails or does something odd, please tell me
  in [#3](https://github.com/zWalt01/Country-Box/issues/3) or a new issue, with the game, the level and what happened.
- Folder picker: the list scrolls (mouse wheel, drag, d-pad), you can paste or type a folder path and press Enter, and
  on the desktop there is a button for your system's own file picker
  ([#1](https://github.com/zWalt01/Country-Box/issues/1)).
- Folders with spaces or other characters in their path (portable mode included) build again
  ([#2](https://github.com/zWalt01/Country-Box/issues/2)).
- About → *Move library…*: choose where the builds and saves live; everything moves there, saves included
  ([#2](https://github.com/zWalt01/Country-Box/issues/2)).
- The AppImage runs on older distributions now (built on Ubuntu 22.04: glibc 2.35 or newer; started on Ubuntu 22.04,
  Debian 12 and Fedora). 1.0.3 did not start on Ubuntu 22.04.
- Prepare no longer needs the `lz4` Python package (it had no ready-made package for Python 3.15, e.g. on current
  Fedora).
- The Prepare screen keeps its text clear of the buttons at any window size.
- After updating, each game asks to be prepared once more (only the game's runtime is rebuilt; saves and settings
  stay).

## 1.0.3 — 2026-11-12

- RecompLauncher's Easy Setup: you pick the folder of either game and the launcher tells which one it is
  (`country-box-launcher --setup auto=FOLDER`). To add the other game, pick its folder too; both stay set up.

## 1.0.2 — 2026-11-12

- RecompLauncher support: the AppImage carries `recomplauncher.json`, so [RecompLauncher](https://recomplauncher.com)
  can set Country-Box up from your copy, build it, show its main settings and start each game.
- New for launchers and scripts: `country-box-launcher --setup dkcrhd=FOLDER dkctf=FOLDER` checks each copy and
  prepares it without a window, printing `progress` lines. Nothing changes if you don't use it.
- The release file is now named `Country-Box-1.0.2-linux-x86_64.AppImage`. Updating from 1.0.1 works as before.

## 1.0.1 — 2026-11-12

- The launcher now updates itself when it runs as an AppImage: it downloads the new AppImage from the release,
  checks its SHA-256, replaces the file you run (the previous one is kept next to it as `.old`) and restarts.
  1.0.0 could not do this, so if you have 1.0.0, download 1.0.1 by hand once.

## 1.0.0 — 2026-11-12

First release: *Donkey Kong Country Returns HD* and *Donkey Kong Country: Tropical Freeze* on Linux and the Steam
Deck, built on your machine from your own copy, with the launcher (add your copy, Prepare, Play, updates, Import a
build). Known issues: [docs/KNOWN-ISSUES.md](docs/KNOWN-ISSUES.md).
