import unittest,tempfile,os,threading,json,urllib.request
from http.server import ThreadingHTTPServer
from support import Support
from app import handler
def fake(prompt):
    return {"root_cause":"Possible upstream latency","recommendation":"Inspect health","citations":["KB-1"]}
class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.s=Support(os.path.join(self.tmp.name,"db"),fake)
        self.i=self.s.create("API timeout",["API timeout error"])["id"]
    def tearDown(self): self.tmp.cleanup()
    def test_workflow(self):
        self.assertEqual(self.s.report()["incidents"][0]["priority"],"P2")
        with self.assertRaises(ValueError): self.s.decide(self.i,"reviewer",True,"review")
        r=self.s.analyze(self.i)
        self.assertTrue(r["evaluation"]["citations_valid"])
        self.assertEqual(r["retrieved"][0]["id"],"KB-1")
        self.assertFalse(self.s.decide(self.i,"reviewer",True,"review")["executed"])
        self.assertEqual(Support(self.s.path).report()["incidents"][0]["state"],"approved")
    def test_invalid_output(self):
        self.s.model=lambda p: {"root_cause":"x","recommendation":"y","citations":["invented"]}
        with self.assertRaises(ValueError): self.s.analyze(self.i)
        self.assertEqual(self.s.report()["incidents"][0]["state"],"open")
    def test_reject(self):
        self.s.analyze(self.i)
        self.assertEqual(self.s.decide(self.i,"reviewer",False,"more evidence")["state"],"open")
    def test_sla(self):
        with self.s.db() as c: c.execute("UPDATE incidents SET due='2000-01-01T00:00:00+00:00'")
        self.assertTrue(self.s.report()["incidents"][0]["sla_due"])
    def test_http(self):
        s=ThreadingHTTPServer(("127.0.0.1",0),handler(self.s))
        t=threading.Thread(target=s.serve_forever,daemon=True);t.start()
        base="http://127.0.0.1:"+str(s.server_port)
        try:
            with urllib.request.urlopen(base+"/",timeout=3) as r: self.assertEqual(r.status,200)
            req=urllib.request.Request(base+"/analyze",data=json.dumps({"id":self.i}).encode(),headers={"Content-Type":"application/json"})
            with urllib.request.urlopen(req,timeout=3) as r: self.assertTrue(json.load(r)["requires_human_approval"])
        finally: s.shutdown();s.server_close();t.join()
