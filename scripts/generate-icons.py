#!/usr/bin/env python3
"""Generate DayPrivileges SVG, Icon Composer, legacy, and menu bar assets.

Requires librsvg's rsvg-convert (brew install librsvg). No raster artwork or
external image service is needed; SVG files remain the editable originals.
"""
import json
from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "artwork"
ART.mkdir(exist_ok=True)
RSVG = shutil.which("rsvg-convert") or "/opt/homebrew/bin/rsvg-convert"


def svg(body, size=1024):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" '
            f'viewBox="0 0 {size} {size}">{body}</svg>\n')


def background(rounded=False, beta=False):
    top, bottom = ("#174756", "#09232F") if beta else ("#293C66", "#101A32")
    shape = ('x="64" y="64" width="896" height="896" rx="200"'
             if rounded else 'width="1024" height="1024"')
    return (f'<defs><linearGradient id="background" x1="0" y1="0" x2="1" y2="1">'
            f'<stop stop-color="{top}"/><stop offset="1" stop-color="{bottom}"/>'
            f'</linearGradient></defs><rect {shape} fill="url(#background)"/>')


def glyph(active=True, managed=False, beta=False):
    light, dark = ("#FFE9A0", "#F9AE32") if active else ("#D5E4F0", "#8295B3")
    rays = 'M512 168V216 M512 808V856 M168 512H216 M808 512H856 '
    rays += 'M268 268L302 302 M722 722L756 756 M268 756L302 722 M722 302L756 268'
    body = (f'<defs><linearGradient id="sun" x1="0" y1="0" x2="0.7" y2="1">'
            f'<stop stop-color="{light}"/><stop offset="1" stop-color="{dark}"/>'
            f'</linearGradient></defs>'
            f'<path d="{rays}" fill="none" stroke="url(#sun)" stroke-width="30" stroke-linecap="round"/>'
            f'<circle cx="512" cy="512" r="214" fill="url(#sun)"/>'
            '<circle cx="512" cy="512" r="179" fill="#233351"/>'
            '<circle cx="512" cy="512" r="167" fill="none" stroke="#FFFFFF" stroke-opacity="0.08" stroke-width="3"/>')
    hands = 'M512 386V512H410' if active else 'M448 512H576'
    body += (f'<path d="{hands}" fill="none" stroke="#FFF5D5" stroke-width="30" '
             'stroke-linecap="round" stroke-linejoin="round"/>')
    if active:
        body += '<circle cx="512" cy="512" r="22" fill="#FFF5D5"/>'
    if managed:
        body += ('<circle cx="760" cy="760" r="82" fill="#121E35"/>'
                 '<circle cx="760" cy="760" r="64" fill="#F47D66"/>'
                 '<path d="M730 760H790" fill="none" stroke="#FFF5D5" stroke-width="16" stroke-linecap="round"/>')
    if beta:
        for x in (480, 512, 544):
            body += f'<circle cx="{x}" cy="908" r="6" fill="#A7DDE1"/>'
    return body


def menu(active=True, managed=False):
    # Template alpha supplies the shape; macOS supplies the light/dark color.
    body = ('<g fill="none" stroke="#000" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round">'
            '<circle cx="8" cy="8" r="4.15"/>'
            '<path d="M8 0.8V2 M8 14V15.2 M0.8 8H2 M14 8H15.2"/>')
    if active:
        body += '<path d="M8 5.5V8H5.8 M2.8 2.8L3.5 3.5 M12.5 12.5L13.2 13.2 M2.8 13.2L3.5 12.5 M12.5 3.5L13.2 2.8"/>'
    else:
        body += '<path d="M6.4 8H9.6"/>'
    body += '</g>'
    if managed:
        body = ('<defs><mask id="badge-space"><rect width="16" height="16" fill="white"/>'
                '<circle cx="12.5" cy="12.5" r="3.4" fill="black"/></mask></defs>'
                '<g mask="url(#badge-space)">' + body + '</g>')
        # Even-odd minus cutout remains transparent in both menu bar themes.
        body += ('<path fill="#000" fill-rule="evenodd" d="M12.5 9.5a3 3 0 1 0 0 6a3 3 0 1 0 0-6Z '
                 'M10.8 11.9h3.4v1.2h-3.4Z"/>')
    return svg(body, 16)


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def render(source, destination, size):
    destination.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([RSVG, "--width", str(size), "--height", str(size),
                    "--output", str(destination), str(source)], check=True)


def composer(path, active=True, managed=False, beta=False):
    assets = path / "Assets"
    if assets.exists():
        shutil.rmtree(assets)
    write(assets / "midnight.svg", svg(background(beta=beta)))
    write(assets / "dayclock.svg", svg(glyph(active, managed, beta)))
    tint = lambda value: [{"appearance": "tinted", "value": {"solid": value}}]
    layers = [
        {"image-name": "midnight.svg", "name": "Midnight",
         "fill-specializations": tint("extended-gray:0.18000,1.00000")},
        {"image-name": "dayclock.svg", "name": "Day clock",
         "fill-specializations": tint("extended-gray:0.90000,1.00000")},
    ]
    # Icon Composer lists frontmost layers first, unlike SVG painter order.
    layers.reverse()
    data = {"fill": "automatic", "groups": [{"layers": layers,
            "position": {"scale": 1, "translation-in-points": [0, 0]},
            "shadow": {"kind": "neutral", "opacity": 0}, "specular": False,
            "translucency": {"enabled": False, "value": 0}}],
            "supported-platforms": {"squares": ["macOS"]}}
    write(path / "icon.json", json.dumps(data, indent=2) + "\n")


for beta in (False, True):
    suffix = "-Beta" if beta else ""
    source = ART / f"dayprivileges{suffix.lower()}.svg"
    write(source, svg(background(rounded=True, beta=beta) + glyph(beta=beta)))
    composer(ROOT / f"source/Shared/AppIcon{suffix}.icon", beta=beta)
    iconset = ROOT / f"source/Shared/Assets.xcassets/AppIcon{suffix}.appiconset"
    for size in (16, 32, 64, 128, 256, 512, 1024):
        render(source, iconset / f"AppIcon{suffix}-{size}.png", size)
    for active in (False, True):
        for managed in (False, True):
            state = ("unlocked" if active else "locked") + ("_managed" if managed else "")
            state_source = ART / f"{state}{suffix.lower()}.svg"
            write(state_source, svg(background(rounded=True, beta=beta) + glyph(active, managed, beta)))
            tile = ROOT / f"source/DayPrivilegesTile/AppIcons{suffix}.xcassets/{state}.imageset/{state}.png"
            render(state_source, tile, 512)
            native_name = ("Beta-" if beta else "") + state[0].upper() + state[1:]
            composer(ROOT / f"source/Icon Dummy/Icons/{native_name}.icon", active, managed, beta)

for active in (False, True):
    for managed in (False, True):
        state = ("unlocked" if active else "locked") + ("_managed" if managed else "")
        source = ART / f"menu-{state}.svg"
        write(source, menu(active, managed))
        image_set = ROOT / f"source/DayPrivilegesAgent/StatusItem.xcassets/{state}.imageset"
        for size in (16, 32):
            render(source, image_set / f"{state}-{size}.png", size)

render(ART / "dayprivileges.svg", ART / "dayprivileges-preview.png", 512)
print("Generated DayPrivileges app, beta, state, and template menu bar icons")
