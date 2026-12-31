# Dotfiles package lists

These lists contain the Arch packages used by the tracked Sway, Waybar, and
SwayNC configs. They are a config dependency list, not a full machine package
snapshot.

The `environment.d` and `xdg-terminal-exec` configs select Foot as the default
terminal where applications honor `TERMINAL` or the XDG terminal chooser, and
pin `LIBVA_DRIVER_NAME=iHD` for Intel UHD 620 hardware video acceleration.
Sway uses Hyprlock for the idle and before-sleep lock screen; its config lives
under `hypr/.config/hypr/`. The wlogout lock action calls Hyprlock directly.
Chromium's `chromium/.config/chromium-flags.conf` enables Intel VA-API video
decoding and disables usage-metrics uploads and crash reporting. Verify video
decoding at `chrome://gpu` after restarting Chromium.
Sway's `Mod+n` shortcut toggles a floating Quick Notes scratchpad saved at
`~/.local/share/quick-notes.md`.
Sway's `Mod+Shift+w` opens a compact 4x4, gold-accented Rofi grid with
thumbnails for supported image files in `~/Downloads`; previews are cached
for later opens, and the chosen wallpaper is also used by Hyprlock.
`thumbnailers/.local/share/thumbnailers/glycin-jpeg.thumbnailer` routes JPEG
previews through Glycin instead of the broken Aseprite thumbnailer.

- `packages.txt`: official Arch repository packages.
- `aur-packages.txt`: AUR packages.

Install official repository packages with pacman and AUR packages with yay:

```sh
sudo pacman -S --needed $(cat packages.txt)
yay -S --needed $(cat aur-packages.txt)
```

`otf-font-awesome` is listed because Waybar uses its glyphs; it is not currently
installed on this machine. The Sway `Mod+x` binding also references
`powermenu_t2`, which does not currently resolve to an installed command.

## System optimizations (`system/`)

System-level Arch tuning configs live under `system/etc/` and can be applied
with:

```sh
sudo ./system/apply.sh
```

This disables `preload.service`, `cups.service` (keeping `cups.socket` for
on-demand printing), and `NetworkManager-wait-online.service`; configures
`zstd` ZRAM (`zram-generator.conf`) and VM sysctl tuning
(`99-vm-zram-parameters.conf`); keeps `systemd-journald` strictly volatile in
RAM and removes stale `/var/log/journal`; pins `LIBVA_DRIVER_NAME=iHD` in
`/etc/environment`; switches `/` in `/etc/fstab` from `relatime` to `noatime`;
installs an optimized `pacman.conf` (`Color`, `VerbosePkgLists`,
`ParallelDownloads = 8`, and zero-risk `NoExtract` rules excluding strictly
unrelated Intel hardware families while keeping all `i915`, `iwlwifi`, and
`intel/ibt` firmware untouched) while replacing the `linux-firmware`
metapackage with `linux-firmware-intel`, `linux-firmware-realtek`, and
`linux-firmware-other` (keeping `sof-firmware`); grants `wheel` read access to
Intel RAPL `energy_uj` counters and `CAP_PERFMON` to `intel_gpu_top` (with a
pacman hook to persist across upgrades) for unprivileged GPU/CPU power
reporting; enables `paccache.timer` and trims the pacman cache; and removes
orphaned packages.
