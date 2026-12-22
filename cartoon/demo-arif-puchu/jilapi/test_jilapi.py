import json,subprocess,pathlib
D=pathlib.Path(__file__).parent
s=json.loads((D/"scene.json").read_text()); assert s["duration"]==32 and s["fps"]==24
assert {a["id"] for a in s["actors"]}>={"arif","puchu","mitu","karim"}
assert any(e.get("action")=="impulse" and e.get("prop")=="jilapi" for e in s["script"])
out=subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-show_entries","stream=codec_name,width,height","-of","json",str(D/"jilapi-final.mp4")],text=True)
d=json.loads(out); assert abs(float(d["format"]["duration"])-32)<0.1
assert (D/"contact.jpg").exists()
print("ALL PASS",d["format"]["duration"],[x["codec_name"] for x in d["streams"]])
