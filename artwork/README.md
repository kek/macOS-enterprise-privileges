# DayPrivileges icons

The DayPrivileges mark combines a sun with a clock showing nine o'clock, reflecting the app's nine-hour default. The release app uses gold on midnight blue; the beta app uses a teal background and three small dots.

Menu bar icons are monochrome templates, so macOS adapts their color to the menu bar appearance. A clock with diagonal rays indicates elevated privileges. A horizontal dash with cardinal rays indicates standard privileges. Restricted states add a minus badge at the lower right.

The SVG files are editable vector originals. `scripts/generate-icons.py` generates the layered Icon Composer assets, legacy PNG sizes, and 1x/2x menu bar templates:

```sh
brew install librsvg
python3 scripts/generate-icons.py
bash scripts/build.sh
```

The generator also updates the unused Dock tile compatibility assets so that older macOS icon paths retain the same branding. It uses deterministic vector drawing and librsvg; no image-generation service is required.
