# Contributing to Skaynex

Thanks for helping make Skaynex better. Bug reports, new lights, wallpaper
scenes, icons, styles and translations are all welcome.

## Reporting a bug

Open an issue with the **Bug report** template. Include:

- your desktop (Omarchy, Hyprland or GNOME) and its version
- your distribution
- the output of `skaynex doctor`
- the command you ran and what happened

## Making a change

1. Fork the repository and create a branch from `main`.
2. Change the **sources**, never the generated files:
   - theme files: `templates/`
   - colours, wallpapers, motion: `tools/skaynex_art/`
   - icons: `tools/skaynex_icons/`
   - GNOME styles: `gnome/`
3. Regenerate the shipped files:

   ```bash
   python3 tools/build.py
   ```

4. Run the tests. Each runs in a throwaway home directory and never touches
   your desktop:

   ```bash
   bash tests/test_install.sh             # Omarchy
   bash tests/test_hyprland_install.sh    # Hyprland
   bash tests/test_gnome_install.sh       # GNOME
   bash tests/test_i18n.sh                # translations
   python3 tests/check_hyprland_lua.py    # generated Lua (needs lupa)
   ```

5. Open a pull request. CI runs the same tests, plus a check with the real
   programs in an Arch container.

## Commit messages

Skaynex follows [Conventional Commits](https://www.conventionalcommits.org/):

```
feat(gnome): add a floating dock style
fix(install): detect Hyprland when it is not running
docs: explain the Frost mode
```

Use the imperative mood, keep the subject under 72 characters, and explain the
*why* in the body when it is not obvious.

## Translations

Messages live in `po/`. To add or update a language:

```bash
python3 tools/i18n.py all        # refresh po/skaynex.pot and every po/<lang>.po
# translate the new entries in po/<lang>.po
python3 tools/i18n.py compile    # build locale/
bash tests/test_i18n.sh
```

## Code style

- Shell: `bash` with `set -euo pipefail`; quote every expansion.
- Python: 3.10+, standard library first; Pillow only where images are drawn.
- Keep everything in the user's home directory. Nothing may need `sudo`
  except the opt-in boot splash.

## License

By contributing, you agree that your contributions are licensed under the
[MIT License](LICENSE).
