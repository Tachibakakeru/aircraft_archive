"""Blender -b models/blender/a321neo.blend -P tools/update_a321n_sharklets.py
Only update both fixed Sharklets on the refined A321neo. Preserve the later
landing gear, reverse mechanisms, motion tracks and every other GLB buffer.
Airbus AC A321, 2-2-0 sheet 2 (A321neo), 27.72 m aft station.
"""
import base64
import json
from pathlib import Path
import struct
import sys

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import build_a321neo_blender as ac
from build_a32ceo import Wing

MODELS = ROOT / "models"
BLEND = MODELS / "blender/a321neo.blend"
GLB = MODELS / "glb/a321neo.glb"
WEB = MODELS / "a321n.json"
SCALE = 12 / 44.51


def web_vectors(values):
    return np.array([(x, z, -y) for x, y, z in values], dtype="<f4")


def replace_glb(g, buf, ob, tris):
    prim = next(m for m in g["meshes"] if m["name"] == ob.name)["primitives"][0]
    attrs = prim["attributes"]
    assert set(attrs) == {"POSITION", "NORMAL"}
    positions = web_vectors(v.co for v in ob.data.vertices)
    normals = web_vectors(v.normal for v in ob.data.vertices)
    assert np.allclose(np.linalg.norm(normals, axis=1), 1, atol=.001)
    assert np.min(np.linalg.norm(np.cross(positions[tris[:, 1]] - positions[tris[:, 0]],
                                          positions[tris[:, 2]] - positions[tris[:, 0]]),axis=1)) > 0
    for idx, data in [(attrs["POSITION"], positions), (attrs["NORMAL"], normals),
                      (prim["indices"], tris.ravel())]:
        a = g["accessors"][idx]
        v = g["bufferViews"][a["bufferView"]]
        assert a["count"] == len(data) and v["byteLength"] == data.nbytes
        assert not a.get("byteOffset") and not v.get("byteStride")
        assert a["componentType"] == (5123 if data.ndim == 1 else 5126)
        off = v["byteOffset"]
        buf[off:off + data.nbytes] = data.tobytes()
        for key, fn in (("min", np.min), ("max", np.max)):
            if key in a:
                a[key] = np.atleast_1d(fn(data, axis=0)).tolist()


def update():
    assert Path(bpy.data.filepath).resolve() == BLEND.resolve()
    web = json.loads(WEB.read_bytes())
    old = GLB.read_bytes()
    size = struct.unpack_from("<I", old, 12)[0]
    g = json.loads(old[20:20 + size])
    buf = bytearray(old[28 + size:])
    assert len(buf) == struct.unpack_from("<I", old, 20 + size)[0]
    ac.c.SCALE = SCALE
    left = None
    for side, tag in [(1, "L"), (-1, "R")]:
        ob = bpy.data.objects["Blended Sharklet " + tag]
        assert not ob.parent and np.allclose(ob.matrix_world, np.eye(4))
        geom = Wing("a320").geometry()
        wing = ac.d.Surface(*geom[:4], (0, 1, 0), ac.UP, side)
        verts = ac.sharklet_vertices(wing)
        assert len(verts) == len(ob.data.vertices) == 270
        assert all((v.co - new).length < .00001 for v, new in zip(ob.data.vertices[:30], verts[:30]))
        rows = np.array(verts).reshape(9, 30, 3)
        assert np.all(np.diff(rows[:, :, 0].mean(axis=1)) < 0)
        assert abs(rows[-1, :, 0].min() - (44.51/2 - 27.72)) < .00001
        assert abs(np.max(np.abs(rows[:, :, 1])) - 17.9) < .00001
        if left is not None:
            assert np.allclose(left * [1, -1, 1], rows)
        left = rows
        for v, new in zip(ob.data.vertices, verts):
            v.co = new
        ob.data.update()
        original = next(e for e in web["parts"]["wingtip"] if e["name"] == ob.name)
        encoded = ac.c.encode(ob)
        # Blender ear-clips the mirrored tip cap differently. Mirror the
        # non-degenerate port triangulation and reverse winding on starboard.
        if side > 0:
            triangles = np.frombuffer(base64.b64decode(encoded["i"]), "<u2").reshape(-1, 3)
            assert len(triangles) == 536
        else:
            triangles = triangles[:, [0, 2, 1]]
            encoded["i"] = base64.b64encode(triangles.tobytes()).decode()
        q = np.frombuffer(base64.b64decode(encoded["q"]), "<u2").reshape(-1, 3).astype(np.int64)
        a, b, c = q[triangles].transpose(1, 0, 2)
        assert np.all(np.any(np.cross(b-a, c-a) != 0, axis=1))
        for key in ("q", "qo", "qs", "i", "iw"):
            original[key] = encoded[key]
        replace_glb(g, buf, ob, triangles)
        print(tag, "chord centres X", rows[:, :, 0].mean(axis=1).round(3))
    chunk = json.dumps(g, separators=(",", ":"), ensure_ascii=False).encode()
    chunk += b" " * (-len(chunk) % 4)
    out = (struct.pack("<4sIII4s", b"glTF", 2, 28 + len(chunk) + len(buf), len(chunk), b"JSON")
           + chunk + struct.pack("<I4s", len(buf), b"BIN\0") + buf)
    bpy.context.preferences.filepaths.save_version = 0
    assert "FINISHED" in bpy.ops.wm.save_as_mainfile(filepath=str(BLEND), compress=True)
    GLB.write_bytes(out)
    WEB.write_bytes(json.dumps(web, ensure_ascii=False, separators=(",", ":")).encode())


if __name__ == "__main__":
    update()
