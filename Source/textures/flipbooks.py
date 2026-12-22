"""Bake looping 4 by 4 sheets for MHK/Lit from the track painters' final textures."""

import sys
from math import tau
from pathlib import Path

import numpy as np
from PIL import Image

# Material, source image, motion. Keep the paint and alpha of the base map for the static fallback.
LOOPS = {
    "alpine_pass": [("AL_Crystal", "al_caveice.jpg", "glint"), ("AL_Water", "mt_water.jpg", "waves")],
    "ancient_greece": [("AG_Vines", "ag_cut_vines.png", "hang"), ("AG_Sea", "mt_water.jpg", "waves"),
                       ("AG_Lantern", "ag_lantern.jpg", "candle")],
    "cakelandia": [("CK_Pour", "ck_cocoa.jpg", "cascade"), ("CK_Swirl", "ck_swirl.jpg", "sugar")],
    "coconut_cove": [("CC_Waterfall", "mt_waterfall.png", "cascade"), ("CC_Reeds", "mt_cut_reeds.png", "sway")],
    "dusty_gulch": [("DG_PitLantern", "dg_siding.jpg", "candle"), ("DG_Reeds", "mt_cut_reeds.png", "sway")],
    "firefly_fen": [("FF_Lantern", "ff_paper.jpg", "candle"), ("FF_Fronds", "ff_fronds.png", "hang"),
                    ("FF_Halo", "ff_halo.jpg", "beacon")],
    "forest": [("FR_Current", "fr_current.jpg", "waves"), ("FR_Cascade", "mt_waterfall.png", "cascade")],
    "moon_and_back": [("MB_HoloNeon", "mb_holo.jpg", "scan"), ("MB_TowerWindows", "mb_facade.jpg", "windows")],
    "north_pole": [("NP_StringLamp", "np_bulbs.png", "chase"), ("NP_RunwayLamp", "np_lampglow.jpg", "beacon")],
    "pinball_palace": [("PP_Score", "pp_score.jpg", "marquee"), ("PP_Bonus", "pp_bonus.jpg", "marquee"),
                       ("PP_Extra", "pp_extra.jpg", "marquee")],
    "scorpion_dungeon": [("SP_FlameCore", "sp_light.jpg", "candle"), ("SP_Target", "sp_cut_target.png", "radar"),
                         ("SP_Waterfall", "mt_waterfall.png", "cascade")],
    "sketchbook_sprint": [("SK_Dash", "sk_cut_dash.png", "arrows"), ("SK_Smear", "sk_cut_smear.png", "brush")],
    "stadium": [("SD_CrowdBlue", "sd_cut_crowd_blue.png", "cheer"), ("SD_CrowdRed", "sd_cut_crowd_red.png", "cheer"),
                ("SD_Bunting", "sd_bunting.png", "hang")],
    "the_junction": [("JX_Clock", "jx_cut_clock.png", "clock"), ("JX_Mist", "jx_mist.jpg", "vortex"),
                     ("JX_Sludge", "jx_sludge.jpg", "radar")],
    "thunderhead": [("TH_Gust", "th_gust.png", "gust"), ("TH_Lamp", "th_paint.jpg", "beacon")],
    "tulip_valley": [("TV_TulipRow_" + colour, "tv_cut_tulips_" + colour + ".png", "sway")
                     for colour in ("red", "yellow", "orange", "pink", "purple")],
}


def frame(src, x, y, motion, phase):
    """x and y are normalised pixel centres. Displace cutouts with their alpha, never through an atlas edge."""
    h, w = src.shape[:2]
    pixels = src
    gain = np.float32(1)
    extra = 0.0
    wave = np.sin(tau * (2 * x + phase))
    if motion in ("sway", "hang"):
        bend = y if motion == "hang" else 1 - y
        offset = (0.068 * h) * bend**1.6 * (wave + 0.28 * np.sin(tau * (5 * x - phase)))
        return src[np.arange(h)[:, None], (np.arange(w) - np.rint(offset).astype(int)) % w]
    if motion == "cheer":
        # Waves of spectators jump. Pin the bottom of the stands to the railing.
        lift = h * 0.095 * (1 - y) * np.sin(tau * (np.floor(16 * x) / 8 - phase))
        rows = np.arange(h)[:, None] + np.rint(lift).astype(int)
        pixels = src[np.clip(rows, 0, h - 1), np.arange(w)]
        pixels[rows < 0] = 0
        return pixels
    if motion in ("waves", "cascade", "gust", "brush"):
        current = np.sin(tau * (y * 3 - phase + 0.18 * wave))
        dx = (0.014 if motion == "waves" else 0.007) * current
        dy = 0.018 * wave if motion == "waves" else 0.0
        u = (np.arange(w) + np.rint(w * dx).astype(int)) % w
        v = (np.arange(h)[:, None] + np.rint(h * dy).astype(int)) % h
        pixels = src[v, u]
        if motion == "brush":
            gain = 0.78 + 0.22 * current
        elif motion == "gust":
            pixels[..., 3] = pixels[..., 3] * (0.74 + 0.26 * current)
            return pixels
        else:
            gain = 0.94 + 0.22 * current
            extra = (np.maximum(current, 0) ** 6 * 35)[..., None]
    elif motion == "windows":
        lit = np.cos(tau * (phase + np.floor(16 * x) * 0.41 + np.floor(8 * y) * 0.71))
        extra = np.clip(8 * (lit - 0.84), 0, 1)[..., None] * np.array([105, 56, 10])
    elif motion == "candle":
        flicker = np.sin(tau * (2 * phase + y * 0.35)) * 0.12 + np.sin(tau * (phase - x)) * 0.09
        gain = 0.82 + flicker + 0.18 * np.sin(tau * phase)
    elif motion == "beacon":
        gain = 0.52 + 0.56 * np.cos(tau * (phase - 0.1 * y)) ** 4
    elif motion == "chase":
        gain = 0.40 + 0.72 * np.maximum(0, np.cos(tau * (np.floor(4 * x) / 4 - phase)))
    elif motion == "arrows":
        gain = 0.56 + 0.59 * np.maximum(0, np.cos(tau * (np.floor(3 * y) / 3 + phase)))
    elif motion == "marquee":
        rail = (y < 0.16) | (y > 0.84)
        bulbs = np.cos(tau * (np.where(y < 0.5, 1, -1) * np.floor(x * 32) / 8 - phase))
        gain = np.where(rail, 0.74 + 0.53 * bulbs, 1.0)
        extra = (np.maximum(0, np.cos(tau * (x + 0.07 * y - phase))) ** 18 * 55)[..., None]
    elif motion == "scan":
        extra = np.maximum(0, np.cos(tau * (y - phase)))[:, :, None] ** 14 * np.array([15, 92, 110])
    elif motion == "radar":
        gain = 0.79 + 0.49 * np.cos(np.arctan2(y - 0.5, x - 0.5) - tau * phase)
    elif motion == "clock":
        # The dial is an ellipse on the upper third of the cutout. Leave the brass hub in front.
        a = (x - 0.5) / 0.38
        b = (y - 0.326) / 0.145
        angle = tau * phase
        length = a * np.sin(angle) - b * np.cos(angle)
        distance = np.abs(a * np.cos(angle) + b * np.sin(angle))
        hand = (length > 0.13) & (length < 0.92)
        result = src.copy()
        result[hand & (distance < 0.033), :3] = (95, 29, 17)
        result[hand & (distance < 0.017), :3] = (240, 56, 22)
        return result
    elif motion == "vortex":
        radius = np.hypot(x - 0.5, y - 0.5)
        turn = 0.45 * np.sin(12 * radius - tau * phase) * np.maximum(0, 1 - 2 * radius)
        u = (x - 0.5) * np.cos(turn) - (y - 0.5) * np.sin(turn) + 0.5
        v = (x - 0.5) * np.sin(turn) + (y - 0.5) * np.cos(turn) + 0.5
        return src[(h * v).astype(int), (w * u).astype(int)]
    elif motion in ("glint", "sugar"):
        if motion == "sugar":
            sweep = np.arctan2(y - 0.5, x - 0.5) + 10 * np.hypot(y - 0.5, x - 0.5)
        else:
            sweep = tau * (x + y + src[..., 0] / 900)
        extra = (np.maximum(0, np.cos(sweep - tau * phase)) ** 10 * 92)[..., None]
    else:
        raise ValueError(motion)
    result = pixels.copy() if pixels is src else pixels
    result[..., :3] = np.clip(pixels[..., :3] * gain[..., None] + extra, 0, 255)
    return result


def make(tracks: Path, name: str) -> None:
    dest = tracks / f"moretracks_{name}" / "Textures"
    for material, source, motion in LOOPS.get(name, ()):
        path = dest / source
        if not path.exists():
            path = tracks / "Shared/Textures" / source
        with Image.open(path) as original:
            image = original.convert("RGBA" if original.has_transparency_data else "RGB")
            image.thumbnail((512, 512) if image.width != image.height else (256, 256), Image.Resampling.LANCZOS)
            w, h = image.size
            src = np.asarray(image)
            sheet = Image.new(image.mode, (w * 4, h * 4))
            x = (np.arange(w, dtype=np.float32)[None, :] + 0.5) / w
            y = (np.arange(h, dtype=np.float32)[:, None] + 0.5) / h
            for i in range(16):
                tile = frame(src, x, y, motion, i / 16)
                sheet.paste(Image.fromarray(tile), (i % 4 * w, i // 4 * h))
        folder = dest.parent / "Flipbooks"
        folder.mkdir(exist_ok=True)
        sheet.save(folder / (material + ".png"), compress_level=3)


if __name__ == "__main__":
    root = Path(sys.argv[1]) / "Packages/org.mhkose.mod.moretracks/Tracks"
    for track in sys.argv[2:] or LOOPS:
        make(root, track)
