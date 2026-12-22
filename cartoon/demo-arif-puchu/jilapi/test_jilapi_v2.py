import subprocess,json,pathlib
D=pathlib.Path(__file__).parent
o=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(D/"jilapi-v2-final.mp4")]))
v=[s for s in o["streams"] if s["codec_type"]=="video"][0];a=[s for s in o["streams"] if s["codec_type"]=="audio"]
assert (v["width"],v["height"])==(720,1280) and a and 31<float(o["format"]["duration"])<33
assert (D/"contact-v2.jpg").exists() and (D/"scene-v2.json").exists()
print("ALL PASS")
