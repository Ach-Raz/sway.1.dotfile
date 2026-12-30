# Dotfiles package lists

These lists contain the Arch packages used by the tracked Sway, Waybar, and
SwayNC configs. They are a config dependency list, not a full machine package
snapshot.

The `environment.d` and `xdg-terminal-exec` configs select Foot as the default
terminal where applications honor `TERMINAL` or the XDG terminal chooser.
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
