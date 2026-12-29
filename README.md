# Dotfiles package lists

These lists contain the Arch packages used by the tracked Sway, Waybar, and
SwayNC configs. They are a config dependency list, not a full machine package
snapshot.

- `packages.txt`: official Arch repository packages.
- `aur-packages.txt`: AUR packages.

Install them with:

```sh
yay -S --needed $(cat packages.txt aur-packages.txt)
```

`otf-font-awesome` is listed because Waybar uses its glyphs; it is not currently
installed on this machine. The Sway `Mod+x` binding also references
`powermenu_t2`, which does not currently resolve to an installed command.
