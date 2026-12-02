# Arch package (AUR)

`PKGBUILD` builds `skaynex-git` from this repository: the files go to
`/usr/share/skaynex` and `skaynex` to `/usr/bin`. After installing:

```bash
yay -S skaynex-git      # or: makepkg -si in this folder
skaynex doctor          # what is still missing
skaynex setup           # install for Omarchy, Hyprland or GNOME
```

Updates come with the package; run `skaynex apply` afterwards to rebuild your
themes from your settings.

To publish on the AUR: create the `skaynex-git` package there, copy this
`PKGBUILD`, run `makepkg --printsrcinfo > .SRCINFO`, commit both and push.
