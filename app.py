"""Local research prototype. Never use for real railway travel or production identity."""
import base64,io,json,os,sqlite3,subprocess,tempfile,time,uuid
from pathlib import Path
from fastapi import FastAPI,HTTPException,UploadFile,File
from fastapi.responses import Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel,Field
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey,Ed25519PublicKey
from cryptography.hazmat.primitives import serialization
from reportlab.graphics.barcode.qr import QrCodeWidget
from reportlab.graphics.shapes import Drawing
from reportlab.graphics import renderSVG
from PIL import Image
ROOT=Path(__file__).resolve().parent
DATA=Path(os.environ.get("RAILSHIELD_DATA",str(ROOT/".local")))
DATA.mkdir(mode=0o700,parents=True,exist_ok=True)
KEY=DATA/"demo.key"
try:
    fd=os.open(KEY,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
    with os.fdopen(fd,"wb") as f:
        f.write(Ed25519PrivateKey.generate().private_bytes_raw())
except FileExistsError: pass
private=Ed25519PrivateKey.from_private_bytes(KEY.read_bytes())
public=private.public_key()
def b64(b): return base64.urlsafe_b64encode(b).decode().rstrip("=")
def un64(s): return base64.b64decode(s+"="*(-len(s)%4),altchars=b"-_",validate=True)
def sign(payload,key=private):
    body=json.dumps(payload,separators=(",",":"),sort_keys=True).encode()
    return "RS-DEMO."+b64(body)+"."+b64(key.sign(body))
def inspect(token,key=public,now=None):
    try:
        if len(token)>4096: raise ValueError()
        prefix,body,sig=token.split(".")
        if prefix!="RS-DEMO": raise ValueError()
        raw=un64(body);key.verify(un64(sig),raw);p=json.loads(raw)
        if set(p)!={"scope","id","route","exp"} or p["scope"]!="DEMO_ONLY" or not isinstance(p["exp"],int) or not isinstance(p["route"],str) or not isinstance(p["id"],str): raise ValueError()
        if p["exp"] <= (time.time() if now is None else now): return {"status":"expired","reason":"Demo credential expired"}
        return {"status":"valid","ticket":p,"reason":"Signature matches trusted demo issuer"}
    except Exception: return {"status":"invalid","reason":"Invalid format, signature or issuer"}
def qr(token):
    widget=QrCodeWidget(token,barLevel="M");widget.draw()
    m=widget.qr.modules;n=len(m)+8
    path="".join(f"M{x+4} {y+4}h1v1h-1z" for y,row in enumerate(m) for x,v in enumerate(row) if v)
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {n} {n}" shape-rendering="crispEdges"><rect width="{n}" height="{n}" fill="white"/><path d="{path}" fill="black"/></svg>'
def db():
    c=sqlite3.connect(DATA/"events.sqlite3")
    c.execute("CREATE TABLE IF NOT EXISTS scans(id TEXT PRIMARY KEY, count INTEGER NOT NULL, last INTEGER NOT NULL)")
    return c
app=FastAPI(title="RailShield AI • Research demo",version="0.1.0")
class Issue(BaseModel):
    route: str=Field(default="DEMO A → DEMO B",max_length=60,min_length=1)
class Verify(BaseModel):
    token: str=Field(max_length=4096)
@app.get("/api/health")
def health(): return {"status":"ok","scope":"DEMO_ONLY"}
@app.get("/api/key")
def key(): return {"algorithm":"Ed25519","public_key":b64(public.public_bytes_raw()),"scope":"DEMO_ONLY"}
@app.post("/api/issue")
def issue(data:Issue):
    p={"scope":"DEMO_ONLY","id":str(uuid.uuid4()),"route":data.route,"exp":int(time.time())+86400}
    token=sign(p); return {"ticket":p,"token":token,"qr_svg":qr(token)}
@app.post("/api/verify")
def verify(data:Verify):
    result=inspect(data.token)
    if result["status"]=="valid":
        id=result["ticket"]["id"]
        with db() as c:
            n=c.execute("INSERT INTO scans VALUES(?,1,?) ON CONFLICT(id) DO UPDATE SET count=count+1,last=excluded.last RETURNING count",(id,int(time.time()))).fetchone()[0]
        result["count"]=n
        if n>1: result.update(status="duplicate",reason="Previously scanned on this server; manual review required")
    return result
@app.get("/api/history")
def history():
    with db() as c: return [{"id":i,"count":n,"last":t} for i,n,t in c.execute("SELECT id,count,last FROM scans ORDER BY last DESC LIMIT 100")]
@app.post("/api/ocr")
async def ocr(image:UploadFile=File(...)):
    data=await image.read(5_000_001)
    if len(data)>5_000_000: raise HTTPException(413,"Image exceeds 5 MB")
    try:
        im=Image.open(io.BytesIO(data)); 
        if im.width*im.height>12_000_000: raise ValueError()
        im=im.convert("L")
    except Exception: raise HTTPException(400,"Invalid image")
    try:
        with tempfile.TemporaryDirectory() as tmp:
            inp=Path(tmp)/"scan.png";im.save(inp)
            res=subprocess.run(["tesseract",str(inp),"stdout","--psm","6"],capture_output=True,text=True,timeout=15,check=True)
        return {"text":res.stdout[:4000],"warning":"OCR is advisory; compare extracted information with signed payload."}
    except (FileNotFoundError,subprocess.SubprocessError): raise HTTPException(503,"OCR engine unavailable")
app.mount("/",StaticFiles(directory=ROOT/"docs",html=True),name="web")
