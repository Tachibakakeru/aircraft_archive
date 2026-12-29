#!/usr/bin/env python3
"""
從 convert_fr24.py 的輸出產生列表頁側視縮圖
用法: python3 make_thumb.py <models/xxx.json> <assets/thumb_xxx.png>
輸出 640x360 RGBA PNG：機體剪影（垂直尾翼以琥珀色標示）
"""
import json, base64, struct, zlib, sys
import numpy as np

W, H = 640, 360
BODY  = (174, 186, 199)   # 機體
VSTAB = (255, 181, 71)    # 尾翼識別色

def parked_groups(model):
    """Show gear-down hinges at control zero, including normally open doors."""
    for part, entries in model['parts'].items():
        yield part, entries, None
    transforms = {}
    for s in model.get('surfaces', []):
        parent = transforms.get(s.get('parent'))
        t = next((v for f, v in s.get('motion', ()) if f == 0), 0)
        matrix = parent
        if t:
            x, y, z = s['ax']
            k = np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
            a = s['angle'] * t
            local = np.eye(4)
            rot = np.eye(3) + np.sin(a)*k + (1-np.cos(a))*(k@k)
            local[:3,:3] = rot
            pivot = np.array(s['pv'])
            local[:3,3] = pivot - rot@pivot + t*np.asarray(s.get('travel', (0,0,0)))
            matrix = local if parent is None else parent@local
        if 'id' in s:
            transforms[s['id']] = matrix
        yield s.get('part','wing'), s['e'], matrix


def depth_thumb(tris, colors, palette, cx, cy, pixels):
    """Interpolate depth per pixel: long skins used to cover inset window rows."""
    from PIL import Image
    w,h=4*W,4*H
    p=tris.copy().astype(np.float32)
    p[:,:,0]=(p[:,:,0]-cx)*pixels+w*.5
    p[:,:,1]=(cy-p[:,:,1])*pixels+h*.5
    lo=np.ceil(p[:,:,:2].min(1)).astype(int)
    size=np.maximum(0,np.floor(p[:,:,:2].max(1)).astype(int)+1-lo)
    a=p[:,0]; b=p[:,1]-a; c=p[:,2]-a
    den=b[:,0]*c[:,1]-b[:,1]*c[:,0]
    counts=np.where(abs(den)>1e-6,size[:,0]*size[:,1],0)
    offsets=np.r_[0,np.cumsum(counts)]
    # The low bits store the swatch. A single reduction resolves occlusion
    # regardless of draw order. Split by sample count to bound working memory.
    shades,swatch=np.unique(np.array(palette,dtype=np.uint8),axis=0,return_inverse=True)
    swatch=swatch.ravel()[colors]+1
    stride=len(shades)+1
    target=np.zeros(w*h,np.int64)
    for start in range(0,int(offsets[-1]),131072):
        sample=np.arange(start,min(start+131072,offsets[-1]))
        i=np.searchsorted(offsets,sample,side='right')-1
        y,x=np.divmod(sample-offsets[i],size[i,0])
        x+=lo[i,0];y+=lo[i,1]
        u=x-a[i,0];v=y-a[i,1]
        s=(u*c[i,1]-v*c[i,0])/den[i]
        t=(v*b[i,0]-u*b[i,1])/den[i]
        ok=(s>=0)&(t>=0)&(s+t<=1)&(x>=0)&(x<w)&(y>=0)&(y<h)
        z=a[i,2]+s*b[i,2]+t*c[i,2]
        depth=np.rint((z+32)*1e6).astype(np.int64)
        np.maximum.at(target,(y*w+x)[ok],(depth*stride+swatch[i])[ok])
    rgba=np.zeros((stride,4),np.uint8)
    rgba[1:,:3]=shades;rgba[1:,3]=255
    return Image.fromarray(rgba[(target%stride).reshape(h,w)]).resize((W,H),Image.Resampling.LANCZOS)


def main(src, dst, solid=False, elevation=0, depth=False):
    # API callers requesting a depth pass must get the same filled mesh as --depth.
    solid = solid or depth
    with open(src, encoding="utf-8") as model:
        d = json.load(model)
    angle = np.deg2rad(elevation)
    view = np.array([[1,0,0],[0,np.cos(angle),-np.sin(angle)],[0,np.sin(angle),np.cos(angle)]])
    # 收集全部三角形（附部位標記）
    tris_all = []
    for pid, entries, matrix in parked_groups(d):
        for e in entries:
            rgb = VSTAB if pid == "vstab" else BODY
            if "q" in e:   # v2 量化格式
                q = np.frombuffer(base64.b64decode(e["q"]), np.uint16).reshape(-1,3).astype(np.float32)
                pos = q * np.array(e["qs"], np.float32) + np.array(e["qo"], np.float32)
            else:          # v1 舊格式
                pos = np.frombuffer(base64.b64decode(e["p"]), np.float32).reshape(-1,3)
            if matrix is not None:
                pos = pos @ matrix[:3,:3].T + matrix[:3,3]
            if elevation:
                pos = pos @ view.T
            idx = np.frombuffer(base64.b64decode(e["i"]),
                                np.uint32 if e["iw"]==4 else np.uint16)
            # Preserve the GA glass and tyre outlines in the two-tone card.
            dark = solid and tuple(round(v,3) for v in e.get('c',[])[:3]) in {
                (.024,.078,.116), (.025,.115,.178), (.043,.081,.124), (.021,.025,.032),
                (.012,.018,.024), (.035,.107,.169), (.026,.03,.034), (.011,.018,.026)}
            if solid:
                name = e.get("name","").lower()
                if pid == "engine" and name.startswith(("fan cowl", "common barrel", "inlet ", "reverser door")):
                    rgb = (135, 154, 174)
                if pid == "engine" and d.get("meta", {}).get("model", "").startswith(("dc9", "md8", "md90")):
                    if name.startswith(("intake barrel", "cowl crown", "tapered tailpipe", "reverser bucket",
                                        "d5 translating sleeve", "c duct beam", "bypass plenum")):
                        rgb = (135, 154, 174)
                    if name.startswith(("inlet joint", "panel join", "exhaust liner", "sleeve edge", "tail plug")):
                        rgb = (81, 103, 126)
                if name.startswith(("cabin window pane", "observation port pane", "passenger window", "door observation port", "blown canopy")) or (
                        pid in ("windshield", "cockpit") and "seal" not in name and
                        ("window" in name or "windshield" in name)):
                    dark = True
                if name.startswith(("cabin light", "aft pane pane", "av blade", "jet pipe")):
                    dark = True
                elif name.startswith(("engine nacelle", "access panel", "lower case", "av hub", "pod shield")):
                    rgb = (135, 154, 174)
                dark |= ("tyre" in name or "glazing pane" in name or
                         (pid == "windshield" and "pane" in name))
            tris_all.append((pos[idx.astype(np.int64)].reshape(-1,3,3), (65,86,110) if dark else rgb))

    # 依整體包圍盒決定縮放（側視：畫 x-y 平面）
    mn = np.min([t.reshape(-1,3).min(0) for t,_ in tris_all], axis=0)
    mx = np.max([t.reshape(-1,3).max(0) for t,_ in tris_all], axis=0)
    span_x, span_y = mx[0]-mn[0], mx[1]-mn[1]
    S = min((W-60)/span_x, (H-60)/span_y)
    cx, cy = (mn[0]+mx[0])/2, (mn[1]+mx[1])/2

    if solid:
        # Rasterize full projected triangles at 4x resolution. A random
        # point budget leaves holes in large low-poly cabin panels.
        from PIL import Image, ImageDraw
        img = Image.new('RGBA', (4*W, 4*H))
        draw = ImageDraw.Draw(img)
        # A long curved fuselage panel can sort in front of its own windows
        # if depth is averaged over the entire mesh. Sort individual faces.
        tris = np.concatenate([t for t,_ in tris_all])
        palette = [rgb for _,rgb in tris_all]
        colors = np.repeat(np.arange(len(palette)), [len(t) for t,_ in tris_all])
        if depth:
            depth_thumb(tris,colors,palette,cx,cy,4*S).save(dst)
            return
        xy = ((tris[:,:,:2] - [cx,cy]) * [4*S,-4*S] + [2*W,2*H]).round().astype(int).reshape(-1,6)
        for i in np.argsort(tris[:,:,2].mean(axis=1), kind='stable'):
            draw.polygon(xy[i].tolist(), fill=palette[colors[i]])
        img.resize((W,H), Image.Resampling.LANCZOS).save(dst)
        return

    rgba  = np.zeros((H, W, 4), np.uint8)
    depth = np.full((H, W), -1e9, np.float32)

    for tris, rgb in tris_all:
        area = np.linalg.norm(np.cross(tris[:,1]-tris[:,0], tris[:,2]-tris[:,0]), axis=1)/2
        for t, a in zip(tris, area):
            k = max(3, min(400, int(a*S*S*0.9)))
            u, v = np.random.rand(k), np.random.rand(k)
            f = u+v > 1; u[f], v[f] = 1-u[f], 1-v[f]
            pts = t[0] + np.outer(u, t[1]-t[0]) + np.outer(v, t[2]-t[0])
            xs = (W/2 + (pts[:,0]-cx)*S).astype(int)
            ys = (H/2 - (pts[:,1]-cy)*S).astype(int)
            zs = pts[:,2]
            ok = (xs>=0)&(xs<W)&(ys>=0)&(ys<H)
            for x, y, z in zip(xs[ok], ys[ok], zs[ok]):
                if z >= depth[y, x]:
                    depth[y, x] = z
                    rgba[y, x] = (*rgb, 255)

    # 寫出 RGBA PNG
    def chunk(t, data):
        c = t + data
        return struct.pack(">I", len(data)) + c + struct.pack(">I", zlib.crc32(c))
    raw = b"".join(b"\x00" + rgba[y].tobytes() for y in range(H))
    with open(dst, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n"
                + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 6, 0, 0, 0))
                + chunk(b"IDAT", zlib.compress(raw, 6))
                + chunk(b"IEND", b""))
    print(f"縮圖輸出: {dst}")

if __name__ == "__main__":
    elevation = next((float(a.split('=',1)[1]) for a in sys.argv[3:] if a.startswith('--elevation=')), 0.)
    main(sys.argv[1], sys.argv[2], '--solid' in sys.argv[3:] or '--depth' in sys.argv, elevation, '--depth' in sys.argv)
