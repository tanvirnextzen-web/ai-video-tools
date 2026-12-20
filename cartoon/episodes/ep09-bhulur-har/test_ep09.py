import json, subprocess, pathlib
d=pathlib.Path(__file__).parent
for f in ('ep09-final.mp4','ep09-upload.mp4'):
    out=subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(d/f)]).decode()
    assert 50<=float(out)<=55, (f,out)
prop=json.loads((d/'prop-state.json').read_text())
states={f['state'] for f in prop['frames'] if f['prop']=='bone'}
assert {'buried','digging','held','chase','basket','head','shared'} <= states, states
assert (d/'thumbnail.png').exists() and (d/'SCRIPT.md').exists() and (d/'contact.jpg').exists()
print('ALL PASS',states)
