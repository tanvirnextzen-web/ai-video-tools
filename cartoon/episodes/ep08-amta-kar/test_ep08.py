import json, subprocess, pathlib
d=pathlib.Path(__file__).parent
out=subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(d/'ep08.mp4')]).decode()
assert 50<=float(out)<=55, out
prop=json.loads((d/'prop-state.json').read_text())
states={f['state'] for f in prop['frames'] if f['prop']=='mango'}
assert {'falling','between','rolling','basket','head','shared'} <= states, states
assert (d/'thumbnail.png').exists() and (d/'SCRIPT.md').exists()
print('ALL PASS',states)
