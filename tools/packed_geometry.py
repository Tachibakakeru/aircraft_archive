"""Remove degenerate triangles after 16-bit vertex encoding."""
import json

def prune_quantized_faces(path):
    """Very short edges can collapse only after v2 packing. Keep intact
    vertices, UV order, component membership and all rig data."""
    import numpy as np
    from base64 import b64decode,b64encode
    model=json.loads(path.read_bytes())
    groups=list(model['parts'].values())+[s['e'] for s in model['surfaces']]
    removed=0
    for group in groups:
        for e in group:
            pts=np.frombuffer(b64decode(e['q']),'<u2').reshape(-1,3)*e['qs']
            faces=np.frombuffer(b64decode(e['i']),'<u%d'%e['iw']).reshape(-1,3)
            a,b,c=pts[faces.T]
            keep=np.linalg.norm(np.cross(b-a,c-a),axis=1)>=1e-11
            if not keep.all():
                assert keep.any(),path.name
                removed+=int((~keep).sum())
                e['i']=b64encode(faces[keep].tobytes()).decode()
    if removed:
        path.write_text(json.dumps(model,separators=(',',':')),encoding='utf-8')
        print('Omitted',removed,'collapsed faces',path.name)
