"""Private local configuration and template generation."""
import configparser
import json
import os
import re
import tempfile
from pathlib import Path
from urllib.parse import urlsplit

DEFAULT = dict(url="", monitor="", width="700", height="160", opacity="1", horizontal="right", vertical="bottom", side_margin="16", vertical_margin="48")

def normalize(values):
    data = DEFAULT | dict(values)
    def number(key, lo, hi, typ):
        try:
            value = typ(data[key])
            if not lo <= value <= hi:
                raise ValueError()
            return value
        except (ValueError, TypeError):
            return typ(DEFAULT[key])
    url = data["url"].strip()
    try:
        parsed = urlsplit(url)
        valid = (parsed.scheme == "https" and parsed.hostname == "reactive.fugi.tech" and not parsed.username and not parsed.password and parsed.port in (None, 443) and bool(parsed.path.strip("/")))
    except ValueError:
        valid = False
    return dict(url=url if valid else "", monitor=str(data["monitor"]), width=number("width", 100, 3840, int), height=number("height", 64, 2160, int), opacity=number("opacity", .1, 1, float), horizontal=data["horizontal"] if data["horizontal"] in ("left","center","right") else "right", vertical=data["vertical"] if data["vertical"] in ("top","bottom") else "bottom", side_margin=number("side_margin",0,400,int), vertical_margin=number("vertical_margin",0,400,int))

def read(path):
    c = configparser.ConfigParser(interpolation=None)
    c.read(path)
    return normalize(c["overlay"] if c.has_section("overlay") else {})

def save(path, values):
    values = normalize(values)
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    c = configparser.ConfigParser(interpolation=None)
    c["overlay"] = {k:str(v) for k,v in values.items()}
    with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, delete=False) as f:
        temp = Path(f.name)
        c.write(f)
    temp.chmod(0o600)
    os.replace(temp, path)

def render(template, values):
    v = normalize(values)
    if not v["url"]:
        raise ValueError("Paste a valid HTTPS Fugi browser source.")
    tokens = dict(SOURCE_URL=v["url"], MONITOR_NAME=v["monitor"], VIEW_WIDTH=v["width"], VIEW_HEIGHT=v["height"], OVERLAY_OPACITY=v["opacity"], H_ALIGN=v["horizontal"], V_ALIGN=v["vertical"], SIDE_MARGIN=v["side_margin"], VERT_MARGIN=v["vertical_margin"])
    return re.sub(r"\b(" + "|".join(tokens) + r")\b", lambda m:json.dumps(tokens[m.group(1)]), template)


LAYOUT_KEYS = ("width", "height", "opacity", "horizontal", "vertical", "side_margin", "vertical_margin")

def write_layout(path, values):
    """Publish only normalized layout values atomically to the private runtime."""
    v = normalize(values)
    with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, delete=False) as f:
        temp = Path(f.name)
        json.dump({key:v[key] for key in LAYOUT_KEYS}, f)
    temp.chmod(0o600)
    os.replace(temp, path)
