"""Sample the full slider travel for gear/door mesh intersections in Blender.

blender -b models/blender/dreamlifter.blend --python-exit-code 1 --python tools/check_gear_clearance_blender.py
Also supports models/blender/a321neo.blend and A320neo / A319neo / A321XLR.
"""
import math
from itertools import combinations

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree


def check():
    scene = bpy.context.scene
    meshes = [ob for ob in scene.objects if ob.type == 'MESH']
    doors = [ob for ob in meshes if '_door_' in ob.get('joint', '')]
    gear = [ob for ob in meshes if ob.get('partId') == 'gear' and ob not in doors]
    assert doors and gear, 'No gear or door rig found'
    faces = {ob: [tuple(face.vertices) for face in ob.data.polygons] for ob in meshes}

    def tree(ob):
        points = [ob.matrix_world @ vertex.co for vertex in ob.data.vertices]
        return BVHTree.FromPolygons(points, faces[ob])

    guide_checks = []
    pairs = [(door, ob) for door in doors for ob in gear]
    neo = next((ob for ob in meshes if ob.name.startswith(('A321neo pressure shell',
                                                            'A320neo pressure shell', 'A319neo pressure shell', 'A321XLR pressure shell'))), None)
    if neo:
        shell = [ob for ob in meshes if ob == neo or ob.name.startswith(
            ('Wing-body and main gear fairing', 'Wing box', 'Fixed inboard trailing edge',
             'Fixed main wheel bay shoulder'))]
        wheels = [ob for ob in gear if ' tyre' in ob.name or ' hub' in ob.name]
        flaps = [ob for ob in meshes if ob.get('joint', '').startswith('flap_') and ob.name.startswith('Flap ')]
        tracks = [ob for ob in meshes if 'flap track fairing' in ob.name]
        assert wheels and flaps and tracks
        pairs += [(ob, wheel) for ob in shell for wheel in wheels]
        pairs += [(track, flap) for track in tracks for flap in flaps]
        if neo.name.startswith('A321XLR'):
            tank, = [ob for ob in meshes if ob.name.startswith('Integrated rear centre tank')]
            pairs += [(tank,ob) for ob in gear + doors + [neo]]
            pairs += list(combinations(flaps,2))
            assert sum(ob.name.startswith('Flap single slot') for ob in flaps) == 2
        if neo.name.startswith(('A319','A320','A321XLR')):
            front = [ob for ob in tracks if ob.name.startswith('Fixed')]
            aft = [ob for ob in tracks if ob.name.startswith('Moving')]
            slats = [ob for ob in meshes if ob.name.startswith('Leading-edge slat')]
            sleeves = [ob for ob in meshes if ob.name.startswith('Translating reverser')]
            pylons = [ob for ob in meshes if ob.name.startswith('Engine pylon')]
            assert (len(flaps),len(front),len(aft),len(slats),len(sleeves),len(pylons)) == (6 if neo.name.startswith('A321XLR') else 4,6,6,10,2,2)
            rails = [ob for ob in meshes if ob.name.startswith('Flap carriage rail')]
            assert len(rails) == 6
            if neo.name.startswith(('A319','A321XLR')):
                guides = [ob for ob in meshes if ob.name.startswith('Slat guide ')]
                assert len(guides)==20
                for track in guides:
                    _,_,side,number = track.name.split('.')[0].split()
                    slat = next(ob for ob in slats if ob.get('joint') == f'slat_{side}_{number}')
                    box = next(ob for ob in shell if ob.name.startswith('Wing box '+side))
                    guide_checks.append((track,slat,box))
                pairs += [(a,b) for a in guides for b in pylons + sleeves + tracks + flaps]
            pairs += [(a,b) for a in rails for b in flaps]
            pairs += [(a,b) for a in front for b in aft]
            pairs += [(a,b) for a in slats for b in tracks + flaps + pylons + sleeves]
            pairs += [(a,b) for a in sleeves for b in pylons + tracks]
        pairs += list(combinations([door for door in doors if 'main_door_' in door.get('joint','')], 2))

    objects = {ob for pair in pairs for ob in pair}
    fixed = {ob: tree(ob) for ob in objects if not ob.get('joint')}
    collisions = {}
    end=scene.timeline_markers.get('Original demonstration end')
    flight_end=end.frame if end else scene.frame_end
    for step in range(401):
        frame = scene.frame_start + (flight_end - scene.frame_start) * step / 400
        scene.frame_set(int(frame), subframe=frame - int(frame))
        trees = fixed | {ob: tree(ob) for ob in objects - fixed.keys()}
        # Two guide ends must stay captive inside the slat and fixed box.
        for track, slat, box in guide_checks:
            for end, host in ((0,slat),(10,box)):
                p = track.matrix_world @ (sum((v.co for v in track.data.vertices[end:end+10]),Vector()) / 10)
                for z in (1,-1):
                    hit = trees[host].ray_cast(p, Vector((0,0,z)))
                    assert hit[0] is not None and hit[3]>.026, (step,track.name,host.name,hit[3])
        for a, b in pairs:
            if trees[a].overlap(trees[b]):
                hit = collisions.setdefault((a.name, b.name), [step, step])
                hit[1] = step
    assert not collisions, '\n'.join(f'{a} vs {b}: {lo/400:.3f}–{hi/400:.3f}'
                                     for (a, b), (lo, hi) in collisions.items())
    print(f'Gear clearance OK: {len(doors)} door panels, {len(gear)} other gear meshes, 401 poses')
    if neo:
        for name, limit in [('aileron_L',23), ('aileron_R',23), ('elevator_L',27),
                            ('elevator_R',27), ('rudder',27)]:
            actual = math.degrees(bpy.data.objects[name].rotation_axis_angle[0])
            assert math.isclose(abs(actual), limit, abs_tol=.001), (name, actual, limit)
        lower_skin = [trees[ob] for ob in shell + doors]
        down = Vector((0, 0, -1))
        for wheel in wheels:
            for vertex in wheel.data.vertices:
                point = wheel.matrix_world @ vertex.co
                assert any(panel.ray_cast(point, down)[0] is not None for panel in lower_skin), (
                    'Exposed stowed wheel below skin', wheel.name, tuple(point))
        shoulders = [trees[ob] for ob in shell if ob.name.startswith('Fixed main wheel bay shoulder')]
        outer_doors = [trees[ob] for ob in doors if ob.name.startswith('outer_main_door_')]
        if shoulders or outer_doors:
            assert len(shoulders) == len(outer_doors) == 2
            probes = {"A319":(.21,.78,1.38),"A320":(.47,1.04,1.64),"A321":(-.32,.25,.85)}
            for x in probes[neo.name[:4]]:
                for y in (-2.82,-2.49,-2.11,2.11,2.49,2.82):
                    assert any(ob.ray_cast(Vector((x,y,4)),down)[0] is not None for ob in shoulders), (
                        'Open wing root over the main wheel bay', x, y)
                    assert any(ob.ray_cast(Vector((x,y,1)),-down)[0] is not None for ob in outer_doors), (
                        'Uncovered portion of outer main wheel bay', x, y)
        print(f'{neo.name} clearance OK: {len(wheels)} wheel meshes, {len(shell)} shell meshes, '
              f'{len(flaps)} flap elements, {len(tracks)} track fairing segments, 401 poses')


if __name__ == '__main__':
    check()
