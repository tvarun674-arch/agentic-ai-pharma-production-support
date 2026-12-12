import tempfile,os
from support import Support
if __name__=="__main__":
    with tempfile.TemporaryDirectory() as d:
        s=Support(os.path.join(d,"live.db"))
        i=s.create("Synthetic API timeout",["API timeout error"])["id"]
        r=s.analyze(i)
        assert r["evaluation"]["schema_valid"] and r["evaluation"]["citations_valid"]
        assert r["model_output"]["citations"], "Expected at least one retrieved citation"
        print("Live Gemini response received and validated")
