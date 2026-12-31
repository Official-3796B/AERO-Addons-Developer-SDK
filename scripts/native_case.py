"""Check, render or verify a private native C++ simulation case (standard library only)."""
import argparse, json, math, re, sys
from pathlib import Path
ID=r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*"
VER=r"(?:0|[1-9][0-9]{0,5})(?:\.(?:0|[1-9][0-9]{0,5})){2}"
MAX=4*1024*1024
def require(ok, msg):
    if not ok: raise ValueError(msg)
def pairs(items):
    result={}
    for k,v in items:
        require(k not in result,"duplicate JSON field");result[k]=v
    return result
def load(path, limit=MAX):
    path=Path(path)
    require(not path.is_symlink() and path.is_file() and 0<path.stat().st_size<=limit,"not a bounded regular local file")
    return json.loads(path.read_text(encoding="utf-8"),object_pairs_hook=pairs)
def number(x): return type(x) in (int,float) and abs(x)<=1e12 and math.isfinite(x)
def validate(c):
    require(type(c)==dict and set(c)-{"generate_rig"}=={"schema","feature","files","config","field_package","observations"} and type(c["schema"])==int and c["schema"]==1,"expected native case schema 1")
    ident=c["feature"]; require(type(ident)==dict and set(ident)=={"id","version"} and type(ident["id"])==str and len(ident["id"])<=40 and re.fullmatch(ID,ident["id"]) and type(ident["version"])==str and re.fullmatch(VER,ident["version"]),"invalid feature identity")
    rig = c.get("generate_rig",False)
    require(type(rig)==bool,"generate_rig must be Boolean")
    fs=c["files"]; required="src/autos.cpp" if rig else "src/main.cpp"
    require(type(fs)==dict and 1<=len(fs)<=64 and required in fs,"provide "+required+" and optional user-owned project files")
    if rig:
        # A behavioral proof must exercise the actual generated modules, even on
        # case-insensitive filesystems. It may supply autos.cpp and custom files.
        generated = {"src/main.cpp", "src/robot.cpp", "include/robot.hpp"}
        for stem in ("robot_config", "chassis_config", "depot_config"):
            generated.update({"src/"+stem+".cpp", "include/"+stem+".hpp"})
        require(not any(isinstance(name, str) and name.lower() in generated for name in fs),
                "generated files cannot be supplied by a verification case")
    spell={}
    for name,body in fs.items():
        require(type(name)==str and len(name)<=160 and re.fullmatch(r"(?:src|include)/(?:[A-Za-z0-9_][A-Za-z0-9_.-]*/)*[A-Za-z0-9_][A-Za-z0-9_.-]*\.(?:hpp|h|cpp)",name),"unsafe or unsupported project file")
        require(type(body)==str and 0<len(body.encode("utf-8"))<=1024*1024 and "\0" not in body,"invalid source")
        parts=name.split("/")
        for i,part in enumerate(parts):
            require(part.split('.')[0].upper() not in {'AUX','PRN','CON','NUL',*['COM'+str(n) for n in range(10)],*['LPT'+str(n) for n in range(10)]} and not part.endswith('.'),"non-portable filename")
            path="/".join(parts[:i+1]); v=(path,i!=len(parts)-1)
            require(spell.setdefault(path.lower(),v)==v,"path collision")
    require(type(c["config"])==dict and (c["field_package"] is None or type(c["field_package"])==dict),"invalid robot/field")
    obs=c["observations"];require(type(obs)==list and 2<=len(obs)<=32,"provide at least two distinct behavioral observations")
    names=set()
    for o in obs:
        require(type(o)==dict and set(o)=={"label","expected","tolerance"} and type(o["label"])==str and re.fullmatch(r"[a-z][a-z0-9_]{0,39}",o["label"]) and o["label"] not in names,"invalid or duplicate observation")
        require(number(o["expected"]) and number(o["tolerance"]) and o["tolerance"]>=0,"expected finite value and nonnegative finite tolerance")
        names.add(o["label"])
    return c
def request(c,idx):
    f=c["feature"];require(idx.get("schema")==3,"expected native candidate index v3")
    rec=idx.get("features",{}).get(f["id"],{}).get(f["version"],{})
    require(type(rec.get("sha256"))==str and re.fullmatch(r"[a-f0-9]{64}",rec["sha256"]),"feature/version missing exact source archive pin")
    return {**({"generate_rig":True} if c.get("generate_rig") else {}),"features":[dict(f,sha256=rec["sha256"])],**{k:c[k] for k in ("files","config","field_package")}}
def verify(c,r,require_arm=False):
    if require_arm: require(c.get("generate_rig") is True and r.get("rig_arm_linked") is True,"real generated V5 ARM link not verified")
    if c.get("generate_rig"): require(r.get("rig_codegen_verified") is True,"generated Rig C++ was not compiled and run")
    require(r.get("runtime")=="sandboxed-wasm32-cpp" and r.get("stdout_truncated") is False,"not a complete bounded native C++ run")
    stdout=r.get("virtual_stdout");require(type(stdout)==str,"missing guest diagnostics")
    values={}
    for line in stdout.splitlines():
        if not line.startswith("AERO_PROOF "):continue
        parts=line.split();require(len(parts)==3 and parts[1] not in values,"malformed or duplicate measurement")
        value=float(parts[2]); require(number(value),"nonfinite measurement")
        values[parts[1]]=value
    for o in c["observations"]:
        require(o["label"] in values and abs(values[o["label"]]-o["expected"])<=o["tolerance"],"missing or out-of-tolerance observation: "+o["label"])
def main():
    ap=argparse.ArgumentParser(description=__doc__);sub=ap.add_subparsers(dest="cmd",required=True)
    sub.add_parser("check").add_argument("case")
    p=sub.add_parser("request");p.add_argument("case");p.add_argument("--index",required=True);p.add_argument("--out",required=True,type=Path)
    p=sub.add_parser("verify");p.add_argument("case");p.add_argument("report");p.add_argument("--require-arm",action="store_true")
    ns=ap.parse_args();c=validate(load(ns.case))
    if ns.cmd=="request":
        with ns.out.open("x",encoding="utf-8") as out: json.dump(request(c,load(ns.index)),out,allow_nan=False)
    elif ns.cmd=="verify":verify(c,load(ns.report,32*1024*1024),ns.require_arm)
    print("Native case "+ns.cmd+" passed.")
if __name__=="__main__":
    try:main()
    except (ValueError,KeyError,TypeError,OSError,RecursionError) as exc:sys.exit(str(exc))
