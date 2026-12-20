import json, subprocess, pathlib
d = pathlib.Path(__file__).parent
for f in ('ep09-mesh-v3-final.mp4', 'ep09-mesh-v3-upload.mp4'):
    out = subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(d/f)]).decode()
    assert 50 <= float(out) <= 55, (f, out)
prop = json.loads((d/'prop-state-v3.json').read_text())
states = {f['state'] for f in prop['frames']}
assert {'bury-mouth','bury-drop','buried','emerging','mouth-grip','basket','head','shared'} <= states, states
chase = [f for f in prop['frames'] if 21 < f['t'] < 26]
assert chase and all(f['state'] == 'mouth-grip' for f in chase)
assert max(f['vel'] for f in chase) > 600, 'bioscope ground speed'
assert chase[-1]['scroll'] - chase[0]['scroll'] > 3000, 'world travel during chase'
assert (d/'contact-mesh-v3.jpg').exists()
print('ALL PASS', sorted(states), 'maxvel', max(f['vel'] for f in chase))
