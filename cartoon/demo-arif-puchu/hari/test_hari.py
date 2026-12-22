import json,subprocess,pathlib
D=pathlib.Path(__file__).parent
def probe(f):
 r=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-show_entries","stream=codec_type,width,height,r_frame_rate","-of","json",str(f)],capture_output=True,text=True)
 return json.loads(r.stdout)
p=probe(D/"hari-final.mp4"); dur=float(p["format"]["duration"])
v=[s for s in p["streams"] if s["codec_type"]=="video"][0]
a=[s for s in p["streams"] if s["codec_type"]=="audio"]
assert 71.5<dur<72.5, dur
assert (v["width"],v["height"])==(720,1280), v
assert a, "no audio"
scene=json.loads((D/"scene.json").read_text())
lines=[e for e in scene["script"] if e.get("action")=="say"]
assert len(lines)==21
assert all(e.get("bubble") is False for e in lines)
assert any(e.get("action")=="grab" and e.get("prop")=="pot" for e in scene["script"])
assert (D/"contact.jpg").exists()
print("ALL PASS",round(dur,2),"s",v["width"],"x",v["height"],"lines",len(lines))
