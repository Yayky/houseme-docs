#!/usr/bin/env python3
"""Pack generated STLs onto 256 x 256 plates and write one 3MF per plate.

Plain core-spec 3MF: every part is its own <object> with its own build item, so
a slicer can never weld two parts together the way a multi-part Bambu object
does. Open in Bambu Studio, pick the P1S / 0.20 mm Standard profile, slice.
"""
import os, sys, json, struct, zipfile, argparse
import numpy as np

PLATE = 256.0
MARGIN = 6.0          # keep the brim on the bed
GAP = 4.0


def read_stl(path):
    with open(path, "rb") as f:
        head = f.read(84)
        n = struct.unpack("<I", head[80:84])[0]
        raw = np.frombuffer(f.read(n * 50), dtype=np.uint8).reshape(n, 50)
    tri = raw[:, 12:48].copy().view("<f4").reshape(n, 3, 3).astype(np.float64)
    V, idx = np.unique(tri.reshape(-1, 3).round(5), axis=0, return_inverse=True)
    return V, idx.reshape(-1, 3)


def pack(items):
    """Shelf-pack (name, w, d) into plates. Returns [[(name, x, y, rot), ...], ...]."""
    usable = PLATE - 2 * MARGIN
    rest = sorted(items, key=lambda t: -max(t[1], t[2]))
    plates, cur, shelf_y, shelf_h, cx = [], [], MARGIN, 0.0, MARGIN
    for name, w, d in rest:
        rot = 0
        if d > usable and w <= usable:
            w, d, rot = d, w, 90
        if w > usable or d > usable:
            raise SystemExit(f"{name} {w:.1f}x{d:.1f} does not fit a {PLATE} plate")
        if cx + w > MARGIN + usable:                       # new shelf
            shelf_y += shelf_h + GAP
            shelf_h, cx = 0.0, MARGIN
        if shelf_y + d > MARGIN + usable:                  # new plate
            plates.append(cur)
            cur, shelf_y, shelf_h, cx = [], MARGIN, 0.0, MARGIN
        cur.append((name, cx, shelf_y, rot))
        cx += w + GAP
        shelf_h = max(shelf_h, d)
    if cur:
        plates.append(cur)
    return plates


MODEL_HEAD = ('<?xml version="1.0" encoding="UTF-8"?>\n'
              '<model unit="millimeter" xml:lang="en-US" '
              'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">\n'
              ' <metadata name="Title">HouseMe! printable kit</metadata>\n'
              ' <resources>\n')


def write_3mf(path, parts):
    """parts: list of (name, V, F, tx, ty, rot_deg)"""
    res, build = [], []
    for i, (name, V, F, tx, ty, rot) in enumerate(parts, start=1):
        v = "".join(f'<vertex x="{a:.4f}" y="{b:.4f}" z="{c:.4f}"/>' for a, b, c in V)
        t = "".join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in F)
        res.append(f'  <object id="{i}" type="model" name="{name}">\n'
                   f'   <mesh><vertices>{v}</vertices><triangles>{t}</triangles></mesh>\n'
                   f'  </object>\n')
        m = ("0 1 0 -1 0 0 0 0 1" if rot == 90 else "1 0 0 0 1 0 0 0 1")
        build.append(f'  <item objectid="{i}" transform="{m} {tx:.4f} {ty:.4f} 0" printable="1"/>\n')
    xml = MODEL_HEAD + "".join(res) + " </resources>\n <build>\n" + "".join(build) + " </build>\n</model>\n"
    ct = ('<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
          '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
          '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
    rels = ('<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Target="/3D/3dmodel.model" Id="rel-1" '
            'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", ct)
        z.writestr("_rels/.rels", rels)
        z.writestr("3D/3dmodel.model", xml)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kit", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--parts", required=True, help="comma list, name or name*count")
    ap.add_argument("--tag", default="plate")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    want = []
    for tok in a.parts.split(","):
        nm, _, cnt = tok.partition("*")
        want += [nm] * int(cnt or 1)
    mesh = {}
    items = []
    for j, nm in enumerate(want):
        if nm not in mesh:
            mesh[nm] = read_stl(os.path.join(a.kit, nm + ".stl"))
        V, F = mesh[nm]
        lo, hi = V.min(0), V.max(0)
        items.append((f"{nm}#{j}", hi[0] - lo[0], hi[1] - lo[1]))
    plates = pack(items)
    summary = []
    for pi, plate in enumerate(plates, start=1):
        parts = []
        for (tagname, x, y, rot) in plate:
            nm = tagname.split("#")[0]
            V, F = mesh[nm]
            V = V - V.min(0)                       # park on the plate origin
            if rot == 90:
                V = np.column_stack([-V[:, 1], V[:, 0], V[:, 2]])
                V = V - V.min(0)
            parts.append((nm, V + np.array([x, y, 0.0]), F, 0.0, 0.0, 0))
        path = os.path.join(a.out, f"{a.tag}_{pi}.3mf")
        write_3mf(path, parts)
        names = [p[0] for p in parts]
        ext = np.vstack([p[1] for p in parts])
        summary.append({"file": os.path.basename(path), "parts": names,
                        "extent": [round(float(ext[:, i].max()), 1) for i in range(3)]})
        print(f"{os.path.basename(path)}: {len(names)} parts, "
              f"extent {summary[-1]['extent']} -> {', '.join(names)}")
    json.dump(summary, open(os.path.join(a.out, f"{a.tag}_plates.json"), "w"), indent=1)


main()
