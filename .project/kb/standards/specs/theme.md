# Theme System Specification — standards/specs/theme.md

## What it is
Non-negotiable constraints for the eNuts theme system: shared QSS under `config/themes/qss/`, one palette file per theme at `config/themes/<theme_name>`, and `$keyword` token substitution in QSS.

## Constraints / invariants
- Palette file: no extension; format `keyword: color_value` per line; named colors or hex codes supported.
- Theme id = palette file name (e.g. `ironman`); `appconfig.json` field `theme` must match a palette file name.
- Loader: discover palette files in `config/themes/` (skip `qss/` and `options/` dirs); read `*.css`/`*.qss` sorted by name; replace `$keyword` (longest key first); concatenate into one stylesheet keyed by lowercased theme name.
- QSS example: `background: $surface;`.
- Widget option JSON at `config/themes/options/<theme_name>/<OptionName>.json`, resolved by `jAGQt.options.OptionsBase.resolvePath(themeName)`.

## Application wiring
`eNutsApplication.asyncSetStyeSheet(cfg.theme) → loadStyles(config/themes) → setStyleSheet(themeName)`.