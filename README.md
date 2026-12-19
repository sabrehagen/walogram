# walogram

Generate Telegram (`.tdesktop-theme`) themes for [Telegram Desktop](https://desktop.telegram.org/) and [Quill](https://github.com/sabrehagen/quill) from [pywal](https://github.com/dylanaraps/pywal) or [wallust](https://codeberg.org/explosion-mental/wallust) color palettes.

- Supports both dark and light palettes
- Generates balanced surfaces, borders, message bubbles, and readable text colors
- Supports solid backgrounds or wallpaper images
- Zero external dependencies — Python 3 only

## Install

```sh
sudo make install
```

Or run `./walogram` directly.

## Usage

After running `wal`, run:

```sh
walogram
```

This reads `~/.cache/wal/colors.json` (or `colors.sh`) and writes `~/.cache/wal/wal.tdesktop-theme`.

### Options

| Option | Description |
| --- | --- |
| `-f, --input PATH` | Palette file (`colors.json` or `colors.sh`) |
| `-o, --output PATH` | Output path (default: `~/.cache/wal/wal.tdesktop-theme`) |
| `-a, --accent VALUE` | Override accent (`0`–`15` wal slot or `#rrggbb`) |
| `-b, --background HEX` | Override solid chat background (`#rrggbb`) |
| `-W, --wallpaper` | Use wal's wallpaper image instead of a solid background |
| `-i, --image PATH` | Use a specific `.png` or `.jpg` chat background |
| `--tint FLOAT` | Tint strength (`0.0`–`1.5`, default: `1.0`) |
| `-p, --preview` | Print swatches and contrast ratios |
| `--dry-run` | Preview without writing a file |

## Applying the theme

- **Quill**: Open **Settings → Appearance → Custom themes → Import theme file** and select `~/.cache/wal/wal.tdesktop-theme`. Re-running `wal` and `walogram` updates the theme automatically.
- **Telegram Desktop**: Open **Settings → Chat Settings → Choose from file** and select `~/.cache/wal/wal.tdesktop-theme`.

## Tests

```sh
make test
```

## License

MIT — see [LICENSE](LICENSE).
