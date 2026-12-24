import unittest
import json
from pathlib import Path
from validate_grid_candidate import validate_candidate
VALID={"width":6,"height":6,"start":[0,0],"goal":[5,5],"walls":[[1,1],[2,1],[3,1],[4,1],[1,3],[2,3],[4,3],[4,4]]}
class GridCandidateTests(unittest.TestCase):
 def test_packaged_fixture(self):
  records=json.loads((Path(__file__).parent.parent / "assets" / "grid_candidates.json").read_text())
  self.assertTrue(validate_candidate({k:v for k,v in records[0].items() if k!="id"})["accepted"])
  self.assertIn("duplicate_cell",validate_candidate({k:v for k,v in records[1].items() if k!="id"})["reasons"])
 def test_valid_example_and_path(self):
  r=validate_candidate(VALID); self.assertTrue(r["accepted"]); self.assertEqual(r["path_length"],10); self.assertEqual(r["score"],1.0)
 def test_duplicate_wall_rejected(self):
  r=validate_candidate(dict(VALID,walls=VALID["walls"]+[[1,1]])); self.assertIn("duplicate_cell",r["reasons"])
 def test_blocked_goal_and_unreachable(self):
  c={"width":3,"height":3,"start":[0,0],"goal":[2,2],"walls":[[2,2]]}; self.assertIn("goal_blocked",validate_candidate(c)["reasons"])
  c["walls"]=[[1,0],[0,1]]; self.assertIn("unreachable",validate_candidate(c,min_path=0)["reasons"])
 def test_strict_json_and_known_duplicate(self):
  raw='{"width":6,"width":6,"height":6,"start":[0,0],"goal":[5,5],"walls":[]}'; self.assertEqual(validate_candidate(raw)["reasons"],["invalid_json"])
  r=validate_candidate(VALID); self.assertIn("duplicate_candidate",validate_candidate(VALID,known_hashes=[r["candidate_hash"]])["reasons"])
 def test_path_band_edges_and_extra_keys(self):
  c={"width":6,"height":1,"start":[0,0],"goal":[5,0],"walls":[]}; self.assertTrue(validate_candidate(c,min_path=5,max_path=5)["accepted"]); self.assertIn("path_out_of_band",validate_candidate(c,min_path=6)["reasons"]); self.assertIn("wrong_keys",validate_candidate(dict(VALID,debug=True))["reasons"])
 def test_task_specific_dimensions_and_wall_cap(self):
  r=validate_candidate(dict(VALID,width=7),expected_dimensions=(6,6),max_walls=10); self.assertIn("wrong_dimensions",r["reasons"])
  walls=[[x,y] for x in range(1,5) for y in range(3)]
  r=validate_candidate(dict(VALID,walls=walls),expected_dimensions=(6,6),max_walls=10); self.assertIn("too_many_walls",r["reasons"])
  self.assertTrue(validate_candidate(VALID,expected_dimensions=(6,6),max_walls=10)["accepted"])
if __name__=="__main__": unittest.main()
