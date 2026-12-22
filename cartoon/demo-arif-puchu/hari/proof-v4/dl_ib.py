import subprocess, json, base64
MID="m_agrg5zlhshwe7gyhiagztvb7oq"
HELPER="/home/hatch/workspace/custom-connectors/custom.instabox/bin/instabox.py"
SIZE=2380035; CH=8000; out=b""
for i in range(0,SIZE,CH):
    cmd=f"dd if=/data/animeStudio/demo-arif-puchu/hari/proof-v4/proof-v4-raw.mp4 bs=1 skip={i} count={CH} 2>/dev/null | base64 -w0"
    r=subprocess.run(["python3",HELPER,"exec",MID,cmd],capture_output=True,text=True)
    d=json.loads(r.stdout); out+=base64.b64decode(d["stdout"].strip())
    if i%160000==0: print(i,len(out),flush=True)
open("/home/hatch/workspace/animeStudio/demo-arif-puchu/hari/proof-v4/proof-v4-raw-ib.mp4","wb").write(out)
print("DONE",len(out))
