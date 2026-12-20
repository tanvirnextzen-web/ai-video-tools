import json, subprocess, pathlib, math
d = pathlib.Path(__file__).parent
for f in ('ep09-mesh-v4-final.mp4','ep09-mesh-v4-upload.mp4'):
    out = subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(d/f)]).decode()
    assert 50 <= float(out) <= 55, (f,out)
    wh = subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height,r_frame_rate','-of','csv=p=0',str(d/f)]).decode().strip()
    assert wh.startswith('720,1280'), wh
prop = json.loads((d/'prop-state-v4.json').read_text()); fr = prop['frames']
states = {f['state'] for f in fr}
assert {'bury-mouth','bury-drop','buried','emerging','mouth-grip','basket','head','shared'} <= states, states
# no bone teleport: max per-frame socket move (chase surge allowed)
deltas = [math.hypot(b['x']-a['x'], b['y']-a['y']) for a,b in zip(fr,fr[1:])]
assert max(deltas) < 45, max(deltas)
src = (d/'render_ep09_mesh_v4.py').read_text()
assert 'speed streaks REMOVED' in src and 'BHULU_S3' not in src
assert 'arif-laughing' not in src and 'puchu-confused' not in src and 'puchu-wave' not in src
assert 'Z-ORDER LOCK' in src and '49.45' in src
assert (d/'contact-mesh-v4.jpg').exists()
print('ALL PASS max-bone-delta', round(max(deltas),1), 'states', sorted(states))
