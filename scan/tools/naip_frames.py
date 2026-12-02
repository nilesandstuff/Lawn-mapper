"""
EACH NAIP FRAME BY ITSELF, ON THE MAP'S SQUARES (core session, 2026-12-01; docs/SCAN-PLAN.md 148). A STUDY'S WITNESS
ONLY, as naip-squares.mjs is (the owner: "we can tentatively include an NAIP check, atleast for the pre-production
phase... NAIP can still be up to 3 years old, so I don't want to be permanently reliant on it").

The mosaic naip-squares.mjs reads shows only its newest frame, resampled; on the owner's lot that is an October one, and
its reading of canopy was blunt (SCAN-PLAN 145: 76% of the lidar's crowns called canopy, 58% of its open ground open).
A crown and a lawn are both green from above; what tells them apart is that a crown is ROUGH (lit and shadowed leaves
at the picture's own 0.6 m) and stays so from year to year. So each frame the catalogue lists (four or so, two years
apart) is read at its own pixels: the four bands, and the near infrared's spread over 3 by 3 of its own pixels, each
put on the 1 ft squares by the nearest pixel. cloud_study.naip_canopy fits them.

    python scan/tools/naip_frames.py <ask.json from naip-squares.mjs> <out.json, naip-squares.mjs's, added to>

The ask holds the map's point, so it is deleted here. Prints dates, sizes and shares only.
"""
import base64
import json
import os
import sys
import urllib.request
import zlib

import numpy as np

R_EARTH = 6378137.0
TOKEN = "https://planetarycomputer.microsoft.com/api/sas/v1/token/naip"
MAX_DATES = 4


def squares_lonlat(origin, g):
    """The squares' centres (lidar-built.mjs localToMerc's own metres east and north of the map's point). -> lon, lat (h, w)"""
    ii, jj = np.meshgrid(np.arange(g["w"]), np.arange(g["h"]))
    e, n = (g["i0"] + ii + 0.5) * g["cellM"], (g["j0"] + jj + 0.5) * g["cellM"]
    k = np.cos(np.radians(origin[1]))
    return origin[0] + np.degrees(e / (R_EARTH * k)), origin[1] + np.degrees(n / R_EARTH)


def on_squares(a, cols, rows, c0, r0):
    """A window's pixels (bands, hh, ww) at the squares' pixel places (cols, rows in the whole frame; the window's corner
    c0, r0) -> (bands + 1, n) uint8 with the near infrared's 3 x 3 spread last, and which squares the window lit."""
    from scipy import ndimage
    N = a[3].astype(np.float64)
    m_ = ndimage.uniform_filter(N, 3, mode="nearest"); m2 = ndimage.uniform_filter(N * N, 3, mode="nearest")
    tex = np.clip(np.sqrt(np.maximum(m2 - m_ * m_, 0.0)) * 4.0, 0, 255)          # a quarter of a count a step
    ci, ri = np.floor(cols).astype(np.int64) - c0, np.floor(rows).astype(np.int64) - r0
    ok = (ci >= 0) & (ri >= 0) & (ci < a.shape[2]) & (ri < a.shape[1])
    out = np.zeros((5, len(ci)), np.uint8)
    out[:4, ok] = a[:4, ri[ok], ci[ok]]
    out[4, ok] = np.round(tex[ri[ok], ci[ok]]).astype(np.uint8)
    return out, ok & (out[:4].sum(0) > 0)


def main():
    ask_f, out_f = sys.argv[1:3]
    try:
        ask = json.load(open(ask_f))
    finally:
        if os.path.exists(ask_f):
            os.remove(ask_f)
    import rasterio
    from rasterio.warp import transform
    from rasterio.windows import Window
    g, origin = ask["grid"], ask["origin"]
    lon, lat = squares_lonlat(origin, g)
    tok = json.load(urllib.request.urlopen(TOKEN, timeout=60))["token"]
    by = {}
    for f in ask["frames"]:
        by.setdefault(f["date"], []).append(f)
    enc = lambda a: base64.b64encode(zlib.compress(np.ascontiguousarray(a).tobytes(), 9)).decode()
    each, said = [], []
    with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tif", GDAL_HTTP_MAX_RETRY="3", GDAL_HTTP_RETRY_DELAY="2"):
        for date in sorted(by, reverse=True)[:MAX_DATES]:
            acc = np.zeros((5, g["h"] * g["w"]), np.uint8); lit = np.zeros(g["h"] * g["w"], bool); gsd = None
            for f in by[date]:
                if lit.all():
                    break
                try:
                    with rasterio.open(f["href"] + "?" + tok) as ds:
                        if ds.count < 4:
                            continue
                        xs, ys = transform("EPSG:4326", ds.crs, lon.ravel().tolist(), lat.ravel().tolist())
                        cols, rows = ~ds.transform * (np.asarray(xs), np.asarray(ys))
                        c0, c1 = max(0, int(np.floor(cols.min())) - 4), min(ds.width, int(np.ceil(cols.max())) + 5)
                        r0, r1 = max(0, int(np.floor(rows.min())) - 4), min(ds.height, int(np.ceil(rows.max())) + 5)
                        if c1 - c0 < 4 or r1 - r0 < 4:
                            continue
                        a = ds.read(indexes=[1, 2, 3, 4], window=Window(c0, r0, c1 - c0, r1 - r0))
                        got, ok = on_squares(a, cols, rows, c0, r0)
                        new = ok & ~lit
                        acc[:, new] = got[:, new]; lit |= new
                        gsd = float(abs(ds.transform.a))
                except Exception as e_:
                    said.append(f"{date}: a frame not read ({type(e_).__name__})")
            if lit.mean() < 0.5:
                said.append(f"{date}: under half of the squares lit, left out")
                continue
            each.append({"date": date, "gsd": gsd, **{k_: enc(acc[i_]) for i_, k_ in enumerate(("r", "g", "b", "n", "t"))}})
            said.append(f"{date}: {gsd:.1f} m pixels, {100 * lit.mean():.0f}% of the squares lit")
    out = json.load(open(out_f))
    out["each"] = each
    out["eachWhat"] = "each frame by itself at its own pixels, nearest to each square: r, g, b, n, and t the near infrared's spread over 3 x 3 of its own pixels (a quarter of a count a step)"
    with open(out_f, "w") as fh:
        json.dump(out, fh)
    print(f"  NAIP, EACH FRAME BY ITSELF, a study's witness: {len(each)} frames kept; " + "; ".join(said) + ".")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:     # a study's witness: never the run's failure
        print(f"  NAIP, EACH FRAME BY ITSELF: not read ({type(e).__name__}).")
