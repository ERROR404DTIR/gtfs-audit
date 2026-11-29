#!/usr/bin/env python3
"""Offline validator for core GTFS Schedule feeds."""
import argparse,csv,io,json,re,zipfile
from dataclasses import asdict,dataclass
from pathlib import Path
@dataclass
class Issue:
    level:str; file:str; row:int; message:str
REQUIRED=("agency.txt","routes.txt","trips.txt","stop_times.txt")
COLUMNS={"agency.txt":{"agency_name","agency_url","agency_timezone"},"routes.txt":{"route_id","route_type"},"trips.txt":{"route_id","service_id","trip_id"},"stop_times.txt":{"trip_id","stop_sequence"}}
TIME=re.compile(r"^\d{1,3}:[0-5]\d:[0-5]\d$")
def table(z,name,issues):
    try: raw=z.read(name).decode("utf-8-sig")
    except (KeyError,UnicodeDecodeError) as e:
        issues.append(Issue("error",name,0,f"Cannot read table: {e}")); return []
    reader=csv.DictReader(io.StringIO(raw))
    if not reader.fieldnames: issues.append(Issue("error",name,1,"Missing CSV header")); return []
    for col in sorted(COLUMNS.get(name,set())-set(reader.fieldnames)): issues.append(Issue("error",name,1,f"Missing required column: {col}"))
    return [dict(r) for r in reader]
def unique(rows,key,file,issues):
    seen=set()
    for n,r in enumerate(rows,2):
        v=(r.get(key) or "").strip()
        if not v: issues.append(Issue("error",file,n,f"Empty {key}"))
        elif v in seen: issues.append(Issue("error",file,n,f"Duplicate {key}: {v}"))
        seen.add(v)
    return seen
def audit(path):
    issues=[]
    try: z=zipfile.ZipFile(path)
    except (OSError,zipfile.BadZipFile) as e: return [Issue("error",str(path),0,f"Not a readable ZIP archive: {e}")]
    with z:
        names=set(z.namelist())
        for f in REQUIRED:
            if f not in names: issues.append(Issue("error",f,0,"Required GTFS file is missing"))
        if "stops.txt" not in names and "locations.geojson" not in names: issues.append(Issue("error","stops.txt",0,"stops.txt is required when locations.geojson is absent"))
        files={f:table(z,f,issues) for f in (*REQUIRED,"stops.txt") if f in names}
        routes=unique(files.get("routes.txt",[]),"route_id","routes.txt",issues)
        trips=unique(files.get("trips.txt",[]),"trip_id","trips.txt",issues)
        stops=unique(files.get("stops.txt",[]),"stop_id","stops.txt",issues)
        for n,r in enumerate(files.get("trips.txt",[]),2):
            if r.get("route_id","") not in routes: issues.append(Issue("error","trips.txt",n,f"Unknown route_id: {r.get('route_id','')}"))
        last={}
        for n,r in enumerate(files.get("stop_times.txt",[]),2):
            tid=r.get("trip_id","")
            if tid not in trips: issues.append(Issue("error","stop_times.txt",n,f"Unknown trip_id: {tid}"))
            sid=r.get("stop_id","")
            if sid and stops and sid not in stops: issues.append(Issue("error","stop_times.txt",n,f"Unknown stop_id: {sid}"))
            try:
                seq=int(r.get("stop_sequence",""))
                if seq<0: raise ValueError
            except ValueError:
                issues.append(Issue("error","stop_times.txt",n,"stop_sequence must be a non-negative integer")); continue
            if tid in last and seq<=last[tid]: issues.append(Issue("error","stop_times.txt",n,f"stop_sequence is not increasing for trip {tid}"))
            last[tid]=seq
            for field in ("arrival_time","departure_time"):
                value=(r.get(field) or "").strip()
                if value and not TIME.fullmatch(value): issues.append(Issue("error","stop_times.txt",n,f"Invalid {field}: {value}; expected H:MM:SS (hours may exceed 24)"))
    return issues
def main(argv=None):
    p=argparse.ArgumentParser(description="Validate a GTFS Schedule ZIP locally.")
    p.add_argument("feed"); p.add_argument("--json",action="store_true"); a=p.parse_args(argv)
    issues=audit(a.feed); errors=sum(x.level=="error" for x in issues)
    if a.json: print(json.dumps([asdict(x) for x in issues],indent=2))
    elif not issues: print("PASS  No issues found in checked core GTFS tables.")
    else:
        for x in issues: print(f"{x.level.upper():5} {x.file}:{x.row}: {x.message}")
        print(f"\n{errors} error(s), {len(issues)-errors} warning(s)")
    return 1 if errors else 0
if __name__=="__main__": raise SystemExit(main())
