import json, subprocess, pathlib
d=pathlib.Path(__file__).parent
out=subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(d/'ep07.mp4')]).decode()
assert abs(float(out)-52)<0.1, out
prop=json.loads((d/'prop-state.json').read_text())
states={f['state'] for f in prop['frames'] if f['prop']=='shadow'}
assert {'following','running','hiding','jumping'} <= states, states
assert (d/'thumbnail.png').exists() and (d/'SCRIPT.md').exists()
print('ALL PASS',states)
