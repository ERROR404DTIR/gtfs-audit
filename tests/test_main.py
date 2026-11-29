import sys,tempfile,unittest,zipfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from main import audit
class Tests(unittest.TestCase):
 def feed(self,bad=False):
  rows={"agency.txt":"agency_name,agency_url,agency_timezone\nDemo,https://example.org,Europe/Brussels\n","routes.txt":"route_id,route_type\nR1,3\n","trips.txt":"route_id,service_id,trip_id\nR1,WK,T1\n","stops.txt":"stop_id,stop_name\nS1,Central\n","stop_times.txt":"trip_id,arrival_time,departure_time,stop_id,stop_sequence\nT1,25:10:00,25:10:00,S1,1\n"}
  if bad: rows["stop_times.txt"]+="T9,8:00:00,8:00:00,UNKNOWN,1\n"
  f=tempfile.NamedTemporaryFile(suffix=".zip",delete=False); f.close()
  with zipfile.ZipFile(f.name,"w") as z:
   for n,v in rows.items(): z.writestr(n,v)
  return Path(f.name)
 def test_valid(self):
  p=self.feed(); self.assertEqual(audit(p),[]); p.unlink()
 def test_bad_foreign_keys(self):
  p=self.feed(True); m=[x.message for x in audit(p)]
  self.assertTrue(any("Unknown trip_id" in x for x in m)); self.assertTrue(any("Unknown stop_id" in x for x in m)); p.unlink()
 def test_over_24_hours_is_valid(self):
  p=self.feed(); self.assertEqual(audit(p),[]); p.unlink()
 def test_missing_files(self):
  f=tempfile.NamedTemporaryFile(suffix=".zip",delete=False); f.close()
  with zipfile.ZipFile(f.name,"w") as z: z.writestr("agency.txt","agency_name\nDemo\n")
  self.assertTrue(any("missing" in x.message for x in audit(f.name))); Path(f.name).unlink()
if __name__=="__main__": unittest.main()
