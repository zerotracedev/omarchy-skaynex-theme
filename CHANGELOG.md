# Changelog

All notable changes to Skaynex are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

### Added
- GNOME: choose the bar, dock, menu, quick settings, Files and terminal
  prompt styles separately (`skaynex bar|dock|menu|shell|files|term`), plus
  ready-made sets with `skaynex look`
- Six cursor sets: Night, Neon, Aurora, Ice, Emerald and Violet
- Wallpaper gallery: twelve scenes, each in night and Frost
- Project page with every style and 4K wallpaper downloads
- Frost mode on GNOME that follows the system light and dark setting
- Translations into 28 languages
- VS Code, Neovim and btop themes
- Cursors, sounds, an optional boot splash and time-of-day lights
- Arch package (`skaynex-git`)

### Fixed
- A named light such as Amber could link its Frost icon theme instead of
  the night one
- The GNOME bar keeps its rounded corners with Blur my Shell enabled
- Hyprland version detection when Hyprland is not running
- Installing without Pillow
