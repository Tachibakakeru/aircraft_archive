"""Run in Blender on the completed ATR or Concorde .blend after add_ground_access."""
import json
from math import sin, cos
from pathlib import Path
import sys

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_dreamlifter_blender as d
import check_engine_access as qa
from export_blender_glb import export


def line(a, b, radius, material):
    d.rod("Powerplant " + material, a, b, radius, d.M[material], "engine", None, 12)


def relief(section, profile, material, reverse=False):
    """Surface of a casing in the existing inspection recess, with raised bands."""
    vertices = [section(x, i/24, depth) for x, depth in profile for i in range(25)]
    faces = d.grid_faces(len(profile), 25, False, False)
    if reverse:
        faces = [face[::-1] for face in faces]
    d.mesh("Powerplant " + material, vertices, faces, material, "engine")


def atr_side(center, side):
    def section(x, t, depth):
        a = -.36 + 1.35*t
        r = .306 + depth
        return x, center + side*r*cos(a), 3.35 + r*sin(a)

    relief(section, [(3.25,0), (3.40,.006), (3.48,0), (3.81,0), (3.85,.004)],
           "case", side < 0)
    for x in (3.31, 3.46, 3.71, 3.78):
        relief(section, [(x-.012,0),(x-.009,.016),(x+.009,.016),(x+.012,0)],
               "rib", side < 0)
    for t, mat in ((.22,"return"), (.39,"feed"), (.51,"rib")):
        line(section(3.27,t,.037), section(3.82,t,.037), .011, mat)
        for x in (3.30, 3.69, 3.78):
            line(section(x,t,.037), section(x+.022,t,.037), .016, "rib")
    line(section(3.50,.73,.038), section(3.66,.73,.038), .035, "feed")
    line(section(3.66,.73,.038), section(3.68,.73,.038), .038, "return")


def olympus(center, start, end, rear):
    def section(x, t, depth):
        offset = (t-.5)*1.19
        return x, center + offset, 3.17 + .52*offset**2 - depth

    relief(section, [(start,0),(end,0)], "exhaust" if rear else "case")
    for i in range(1, 4 if rear else 6):
        x = start + (end-start)*i/(4 if rear else 6)
        relief(section, [(x-.052,0),(x-.04,.026),(x+.04,.026),(x+.052,0)], "rib")
    for t, material in ((.18,"return"),(.26,"feed"),(.72,"rib")):
        points = [section(start+.04,t,.063), section(start+.84,t,.063),
                  section(start+1.06,t+.087,.063), section(end-.04,t+.087,.063)]
        for a,b in zip(points,points[1:]):
            line(a,b,.022,material)
        for x in (end-.54, end-.22):
            line(section(x,t+.087,.063), section(x+.067,t+.087,.063), .033, "rib")
    if not rear:
        line(section(start+.43,.51,.066), section(start+1.13,.51,.066), .067, "exhaust")
    # Visible service equipment below the case, not a cutaway of the core.
    for offset, t, length, radius in ([(.54,.42,.37,.048),(1.69,.61,.43,.048)] if rear
                                     else [(.31,.394,.39,.051),(1.48,.54,.62,.079),(2.24,.422,.27,.047)]):
        x=start+offset
        line(section(x,t,.093),section(x+length,t,.093),radius,"feed" if rear else "return")
        for dx in (.023,length-.056):
            line(section(x+dx,t,.093),section(x+dx+.033,t,.093),radius+.009,"rib")
        pts=[section(x+length,t,.09),section(x+length+.08,t,.09),
             section(x+length+.13,t+.095,.056),section(x+length+.13,t+.153,.022)]
        for a,b in zip(pts,pts[1:]):
            line(a,b,.013,"feed")
    for t in (.66,.686):
        for a,b in ((.06,.77),(.77,1.52),(1.52,2.58)):
            line(section(start+a,t,.046),section(start+b,t,.046),.009,"return")
        for dx in (.32,.89,1.39,2.21):
            line(section(start+dx,t,.016),section(start+dx,t,.055),.016,"rib")


def main():
    source = Path(bpy.data.filepath)
    path = qa.ROOT / (source.stem+".json")
    data = json.loads(path.read_bytes())
    d.c.SCALE = 12 / {"atr72":27.166,"atr72f":27.166,"concorde":62.10}[source.stem]
    bpy.context.scene.frame_set(1)
    for ob in list(bpy.context.scene.objects):
        if ob.name.startswith("Powerplant "):
            bpy.data.objects.remove(ob, do_unlink=True)
    colors = {"case": (.19,.25,.31), "rib": (.59,.62,.64), "feed": (.66,.31,.09),
              "exhaust": (.29,.22,.17), "return": (.04,.05,.06)}
    for key, color in colors.items():
        name = "Powerplant " + key
        d.M[key] = bpy.data.materials.get(name) or d.c.material(name,color,.48)
    if source.stem == "concorde":
        for y in (-6.75,-5.,5.,6.75):
            olympus(y,-10.69,-7.91,False)
            olympus(y,-13.88,-11.00,True)
    else:
        for y in (-4.07,4.06):
            for side in (-1,1):
                atr_side(y,side)
    bpy.context.view_layer.update()
    d.recalc_normals()
    engine = data["parts"]["engine"]
    engine[:] = [e for e in engine if not e.get("name","").startswith("Powerplant ")]
    engine.extend(d.c.encode(ob) for ob in d.OBJECTS)
    if not qa.inspect(path,data) or qa.errors:
        raise ValueError(f"Engine clearance check failed: {path.stem}")
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(source),compress=True)
    path.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')),encoding="utf8")
    export()


if __name__ == "__main__":
    main()
