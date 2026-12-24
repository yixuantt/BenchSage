"""Validate a small symbolic grid candidate without executing candidate code."""
import hashlib
import json
from collections import deque


class CandidateError(ValueError):
    pass


def validate_candidate(raw, *, min_path=6, max_path=20, known_hashes=(), expected_dimensions=None, max_walls=None):
    """Validate schema, bounds, BFS reachability, path-length band, and duplicate hashes."""
    if isinstance(raw, str):
        try:
            obj = json.loads(raw, object_pairs_hook=_unique_object)
        except (json.JSONDecodeError, CandidateError):
            return {"accepted": False, "reasons": ["invalid_json"], "score": 0.0}
    elif isinstance(raw, dict):
        obj = raw
    else:
        return {"accepted": False, "reasons": ["invalid_record"], "score": 0.0}
    reasons = []
    if set(obj) != {"width", "height", "start", "goal", "walls"}:
        reasons.append("wrong_keys")
    width, height = obj.get("width"), obj.get("height")
    if type(width) is not int or type(height) is not int or width < 1 or height < 1:
        return {"accepted": False, "reasons": reasons + ["invalid_dimensions"], "score": 0.0}
    if expected_dimensions is not None and (width, height) != tuple(expected_dimensions):
        reasons.append("wrong_dimensions")
    def cell(value):
        return isinstance(value, list) and len(value) == 2 and all(type(x) is int for x in value)
    start, goal, walls = obj.get("start"), obj.get("goal"), obj.get("walls")
    if not cell(start) or not cell(goal) or not isinstance(walls, list) or not all(cell(w) for w in walls):
        return {"accepted": False, "reasons": reasons + ["invalid_cells"], "score": 0.0}
    if max_walls is not None and len(walls) > max_walls:
        reasons.append("too_many_walls")
    start, goal = tuple(start), tuple(goal)
    wall_tuples = [tuple(w) for w in walls]
    if len(set(wall_tuples)) != len(wall_tuples): reasons.append("duplicate_cell")
    if any(not (0 <= x < width and 0 <= y < height) for x,y in [start,goal,*wall_tuples]): reasons.append("out_of_bounds")
    wall_set = set(wall_tuples)
    if start in wall_set: reasons.append("start_blocked")
    if goal in wall_set: reasons.append("goal_blocked")
    if reasons: return {"accepted":False,"reasons":sorted(set(reasons)),"score":0.0}
    q=deque([(start,0)]); seen={start}; path_length=None
    while q:
        (x,y),dist=q.popleft()
        if (x,y)==goal: path_length=dist; break
        for nxt in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
            if 0<=nxt[0]<width and 0<=nxt[1]<height and nxt not in wall_set and nxt not in seen:
                seen.add(nxt); q.append((nxt,dist+1))
    if path_length is None: reasons.append("unreachable")
    elif not min_path<=path_length<=max_path: reasons.append("path_out_of_band")
    canonical={"width":width,"height":height,"start":list(start),"goal":list(goal),"walls":[list(w) for w in sorted(wall_set)]}
    digest=hashlib.sha256(json.dumps(canonical,sort_keys=True,separators=(",",":")).encode()).hexdigest()
    if digest in set(known_hashes): reasons.append("duplicate_candidate")
    accepted=not reasons
    return {"accepted":accepted,"reasons":reasons,"path_length":path_length,"candidate_hash":digest,"score":1.0 if accepted else 0.0}


def _unique_object(pairs):
    out={}
    for key,value in pairs:
        if key in out: raise CandidateError("duplicate JSON key")
        out[key]=value
    return out
