import os,tempfile,unittest,time,io
temp=tempfile.TemporaryDirectory()
os.environ["RAILSHIELD_DATA"]=temp.name
import app
from fastapi.testclient import TestClient
from PIL import Image,ImageDraw
class Tests(unittest.TestCase):
    def setUp(self): self.c=TestClient(app.app)
    def issue(self): return self.c.post("/api/issue",json={}).json()
    def test_verify_repeat(self):
        d=self.issue();self.assertIn("<svg",d["qr_svg"])
        self.assertEqual(self.c.post("/api/verify",json={"token":d["token"]}).json()["status"],"valid")
        self.assertEqual(self.c.post("/api/verify",json={"token":d["token"]}).json()["status"],"duplicate")
    def test_tamper(self):
        t=self.issue()["token"];p,b,s=t.split(".")
        self.assertEqual(app.inspect(p+"."+app.b64(b'{}')+"."+s)["status"],"invalid")
    def test_expiration(self):
        t=app.sign({"scope":"DEMO_ONLY","id":"1","route":"DEMO","exp":int(time.time())-1})
        self.assertEqual(app.inspect(t)["status"],"expired")
    def test_malformed(self):
        self.assertEqual(app.inspect("broken")["status"],"invalid")
        self.assertEqual(self.c.post("/api/verify",json={"token":"x"*5000}).status_code,422)
    def test_wrong_issuer(self):
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
        t=app.sign({"scope":"DEMO_ONLY","id":"1","route":"DEMO","exp":int(time.time())+60},Ed25519PrivateKey.generate())
        self.assertEqual(app.inspect(t)["status"],"invalid")
    def test_site(self):
        self.assertIn("RailShield AI",self.c.get("/").text)
        self.assertEqual(self.c.get("/api/key").json()["algorithm"],"Ed25519")
    def test_ocr_invalid(self): self.assertEqual(self.c.post("/api/ocr",files={"image":("invalid.png",b"no","image/png")}).status_code,400)
    def test_ocr(self):
        im=Image.new("RGB",(900,150),"white");ImageDraw.Draw(im).text((10,10),"DEMO ONLY",fill="black",font_size=75)
        buf=io.BytesIO();im.save(buf,"PNG")
        r=self.c.post("/api/ocr",files={"image":("sample.png",buf.getvalue(),"image/png")})
        if r.status_code==503:self.skipTest("Tesseract unavailable")
        self.assertEqual(r.status_code,200);self.assertIn("DEMO",r.json()["text"].upper())
if __name__=="__main__":unittest.main()
