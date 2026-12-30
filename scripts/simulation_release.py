"""Offline AERO Addons SIM adapter candidate tool. No encryption keys, network or Wasm execution."""
from pathlib import Path
import argparse
import hashlib
import io
import json
import math
import re
import stat
import sys
import zipfile

MAX_MANIFEST=64*1024
MAX_WASM=1024*1024
MAX_RECORD=4*1024*1024
ID=re.compile(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*\Z")
KEY=re.compile(r"[A-Za-z_][A-Za-z0-9_]{0,63}\Z")
CALL=re.compile(r"(?:[A-Za-z_][A-Za-z0-9_]*(?:::[A-Za-z_][A-Za-z0-9_]*)+|[A-Za-z_][A-Za-z0-9_]*\.[A-Za-z_][A-Za-z0-9_]*)\Z")
VER=re.compile(r"(?:0|[1-9][0-9]{0,5})\.(?:0|[1-9][0-9]{0,5})\.(?:0|[1-9][0-9]{0,5})\Z")
SHA=re.compile(r"[0-9a-f]{64}\Z")
class Error(ValueError): pass
def require(ok,msg):
    if not ok: raise Error(msg)
def digest(b): return hashlib.sha256(b).hexdigest()
def encoded(v): return (json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False)+"\n").encode("utf-8")
def read(path,lim):
    p=Path(path)
    require(p.is_file() and not p.is_symlink(),"Expected a regular local file.")
    with p.open("rb") as f:b=f.read(lim+1)
    require(0<len(b)<=lim,"Input exceeds size limit.")
    return b
def decode(b):
    def pairs(p):
        d={}
        for k,v in p:
            require(k not in d,"Duplicate JSON property.")
            d[k]=v
        return d
    def bad(_): raise Error("Nonfinite JSON number.")
    try:return json.loads(b.decode("utf-8"),object_pairs_hook=pairs,parse_constant=bad)
    except Error:raise
    except (ValueError,UnicodeError,RecursionError):raise Error("Invalid JSON.") from None
def shape(d,r,o=()):
    return isinstance(d,dict) and set(r)<=d.keys()<=set(r)|set(o)
def text(v,n):return isinstance(v,str) and 0<v.isprintable() and len(v.encode("utf-8"))<=n and v==v.strip()
def numeric(v):return type(v) in (int,float) and -1e6<=v<=1e6 and math.isfinite(v)
def matched(s,rx):return isinstance(s,str) and rx.fullmatch(s) is not None

CONTROL=set("if else while for do switch return void pros std".split())
MOTOR=set("move move_voltage move_velocity brake tare_position set_value get get_position get_actual_velocity".split())
CHASSIS=set("isInMotion setPose moveToPoint moveToPose moveToPath moveToPosePath moveDistance turnToPoint turnToHeading swingToPoint swingToHeading waitUntil waitUntilDone cancelMotion cancelAllMotions".split())
def valid_call(name):
    if len(name)>128:return False
    if "." in name:
        p=name.split(".")
        return len(p)==2 and all(matched(v,KEY) for v in p) and p[0] not in CONTROL and p[1] not in MOTOR and not (p[0]=="chassis" and p[1] in CHASSIS)
    p=name.split("::")
    return 2<=len(p)<=8 and all(matched(v,KEY) for v in p) and p[0] not in CONTROL and p[0]!="chassis"

def validate_descriptor(d):
    require(shape(d,("schema_version","mode","feature_id","config","commands"),("label","description")),"Unexpected descriptor shape.")
    require(type(d["schema_version"]) is int and d["schema_version"]==1 and d["mode"]=="wasm","Only schema 1 Wasm descriptors are public SDK contributions.")
    require(matched(d["feature_id"],ID) and len(d["feature_id"])<=40,"Invalid feature ID.")
    for k,n in (("label",128),("description",1024)):
        if k in d:require(text(d[k],n),f"Invalid optional {k}.")
    c=d["config"]; require(isinstance(c,dict) and len(c)<=32,"Invalid config map.")
    for key,v in c.items():
        require(matched(key,KEY) and isinstance(v,dict),"Invalid config key.")
        t=v.get("type")
        if t=="number":
            require(shape(v,("type","min","max","default"),("label","description")) and all(numeric(v[k]) for k in ("min","max","default")) and v["min"]<=v["default"]<=v["max"],"Invalid numeric config bounds/default.")
        elif t=="boolean":
            require(shape(v,("type","default"),("label","description")) and type(v["default"]) is bool,"Invalid Boolean config default.")
        else: raise Error("Unknown config type.")
        for k,n in (("label",96),("description",512)):
            if k in v:require(text(v[k],n),"Invalid config display text.")
    names=set()
    require(isinstance(d["commands"],list) and 1<=len(d["commands"])<=32,"Expected 1–32 command descriptors.")
    for v in d["commands"]:
        require(shape(v,("name","export","args","config","context","output")),"Unexpected command shape.")
        require(matched(v["name"],CALL) and valid_call(v["name"]) and v["name"] not in names,"Invalid or duplicate literal command name.")
        names.add(v["name"])
        require(matched(v["export"],KEY),"Invalid export name.")
        require(isinstance(v["args"],list) and all(a in ("number","boolean") for a in v["args"]),"Invalid argument types.")
        require(isinstance(v["config"],list) and all(isinstance(k,str) and k in c for k in v["config"]) and len(set(v["config"]))==len(v["config"]),"Unknown or duplicate config key.")
        require(isinstance(v["context"],list) and all(k in ("x","y","theta","t") for k in v["context"]) and len(set(v["context"]))==len(v["context"]),"Invalid pose context.")
        require(sum(len(v[k]) for k in ("args","config","context"))<=16,"Command exceeds 16 f64 parameters.")
        require(v["output"] in ("scalar","drive"),"Output must be scalar or drive.")
    return d

class Reader:
    def __init__(self,b): self.b=b; self.i=0
    def byte(self):
        require(self.i<len(self.b),"Truncated Wasm.")
        n=self.b[self.i];self.i+=1;return n
    def uint(self):
        n=0
        for i in range(5):
            a=self.byte();n|=(a&127)<<(7*i)
            if not a&128:
                require(n<=0xffffffff,"Oversized Wasm integer.")
                return n
        raise Error("Oversized Wasm integer.")
    def take(self,n):
        require(0<=n<=len(self.b)-self.i,"Truncated Wasm section.")
        b=self.b[self.i:self.i+n];self.i+=n;return b
    def name(self):
        try:return self.take(self.uint()).decode("utf-8")
        except UnicodeError: raise Error("Invalid Wasm export name.") from None
    def end(self):require(self.i==len(self.b),"Unexpected trailing Wasm section data.")

def _vec(reader,fn,lim):
    n=reader.uint();require(n<=lim,"Wasm vector exceeds SDK limit.");return [fn() for _ in range(n)]

def inspect_wasm(b,d):
    """Bounded ABI preflight only, not a WebAssembly implementation/validator.

    Runtime must independently validate the entire module with its Wasm engine.
    """
    require(isinstance(b,bytes) and 8<len(b)<=MAX_WASM and b[:8]==b"\0asm\x01\0\0\0","Invalid Wasm v1 module.")
    r=Reader(b[8:]); sections={}
    while r.i<len(r.b):
        k=r.byte(); v=r.take(r.uint())
        require(0<=k<=12,"Unsupported Wasm section.")
        if k:
            require(k not in sections,"Duplicate Wasm section.")
            sections[k]=v
    require(8 not in sections,"Wasm start functions are prohibited.")
    if 2 in sections:
        i=Reader(sections[2]);require(i.uint()==0,"Wasm imports are prohibited (including WASI).");i.end()
    require(1 in sections and 3 in sections and 7 in sections and 10 in sections,"Missing function/type/export/code section.")
    t=Reader(sections[1])
    def signature():
        require(t.byte()==0x60,"Only ordinary Wasm function types supported.")
        def vt():
            x=t.byte();require(x in (0x7f,0x7e,0x7d,0x7c),"Unsupported Wasm parameter type.");return x
        return (_vec(t,vt,64),_vec(t,vt,16))
    types=_vec(t,signature,4096);t.end()
    f=Reader(sections[3]);fts=_vec(f,f.uint,4096);f.end()
    require(all(n<len(types) for n in fts),"Unknown Wasm function type.")
    e=Reader(sections[7]); exports={}
    def export():
        name=e.name();k=e.byte();i=e.uint()
        require(name not in exports and k<=3,"Invalid or duplicate Wasm export.");exports[name]=(k,i)
    _vec(e,export,4096);e.end()
    code=Reader(sections[10]);require(code.uint()==len(fts),"Function/code count mismatch.")
    for _ in fts:
        body=code.take(code.uint());require(len(body)>0 and body[-1]==0x0b,"Truncated Wasm function body.")
    code.end()
    for c in d["commands"]:
        entry=exports.get(c["export"]); require(entry is not None and entry[0]==0 and entry[1]<len(fts),"Missing required Wasm function export.")
        actual=types[fts[entry[1]]]
        count=sum(len(c[k]) for k in ("args","config","context"))
        expected=([0x7c]*count,[0x7c]*(3 if c["output"]=="drive" else 1))
        require(actual==expected,"Wasm export signature does not match descriptor ABI.")
    return True

def zip_bytes(members):
    out=io.BytesIO()
    with zipfile.ZipFile(out,"w",allowZip64=False) as z:
        for n,b in sorted(members.items()):
            i=zipfile.ZipInfo(n,(1980,1,1,0,0,0));i.create_system=3;i.external_attr=(stat.S_IFREG|0o644)<<16
            z.writestr(i,b)
    return out.getvalue()

def validate_candidate(manifest,wasm,feature_version,feature_sha256,simulation_version):
    d=validate_descriptor(decode(manifest));inspect_wasm(wasm,d)
    require(matched(feature_version,VER) and matched(simulation_version,VER),"Use a stable semantic version (major.minor.patch).")
    require(matched(feature_sha256,SHA),"Expected exact SHA-256 of the already reviewed original feature package ZIP.")
    members={"descriptor.json":encoded(d),"module.wasm":wasm}
    blob=zip_bytes(members);require(len(blob)<=MAX_RECORD,"Adapter exceeds archive bound.")
    return {"feature_id":d["feature_id"],"feature_version":feature_version,"feature_sha256":feature_sha256,
            "simulation_version":simulation_version,"size":len(blob),"sha256":digest(blob),
            "members":{n:digest(b) for n,b in members.items()}},blob

def submission_check(feature_index,feature_zip,feature_id,feature_version,candidate_dir):
    """Required local final gate. Still not a release or encryption credential."""
    require(matched(feature_id,ID) and len(feature_id)<=40 and matched(feature_version,VER),"Specify the exact new feature ID and version.")
    idx=decode(read(feature_index,2*1024*1024))
    require(isinstance(idx,dict) and type(idx.get("schema")) is int and idx["schema"]==3 and isinstance(idx.get("features"),dict),"Expected native candidate schema-3 index.")
    rows=idx["features"].get(feature_id)
    require(isinstance(rows,dict) and feature_version in rows,"Native candidate record not found.")
    r=rows[feature_version]
    require(isinstance(r,dict) and matched(r.get("sha256"),SHA) and type(r.get("size")) is int,"Invalid native candidate record.")
    native=read(feature_zip,MAX_RECORD)
    require(len(native)==r["size"] and digest(native)==r["sha256"],"Native feature ZIP does not match the selected candidate record.")
    candidate_dir=Path(candidate_dir)
    rec=decode(read(candidate_dir/"candidate.json",64*1024))
    require(shape(rec,("feature_id","feature_version","feature_sha256","simulation_version","size","sha256","members")),"Invalid simulation candidate record.")
    require(rec["feature_id"]==feature_id and rec["feature_version"]==feature_version and rec["feature_sha256"]==r["sha256"],"Simulation adapter is not pinned to the exact selected native feature ZIP.")
    raw=read(candidate_dir/"simulation.zip",MAX_RECORD)
    require(type(rec["size"]) is int and rec["size"]==len(raw) and rec["sha256"]==digest(raw),"Simulation candidate archive digest mismatch.")
    require(isinstance(rec["members"],dict) and set(rec["members"])=={"descriptor.json","module.wasm"} and all(matched(v,SHA) for v in rec["members"].values()),"Expected required descriptor and module; invalid inventory.")
    try:
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            files=z.infolist()
            require(len(files)==2 and {f.filename for f in files}==rec["members"].keys(),"Unexpected, duplicate or missing adapter member.")
            data={}
            for f in files:
                require(f.orig_filename==f.filename and not f.is_dir() and not f.flag_bits&1 and f.compress_type==zipfile.ZIP_STORED and f.file_size==f.compress_size and 0<f.file_size<=(MAX_MANIFEST if f.filename=="descriptor.json" else MAX_WASM) and stat.S_IFMT(f.external_attr>>16) in (0,stat.S_IFREG),"Unsafe simulation archive member.")
                b=z.read(f);require(digest(b)==rec["members"][f.filename],"Simulation member digest mismatch.")
                data[f.filename]=b
    except (zipfile.BadZipFile,OSError,ValueError,RuntimeError) as e:
        if isinstance(e,Error):raise
        raise Error("Invalid simulation candidate ZIP.") from None
    expected,canonical=validate_candidate(data["descriptor.json"],data["module.wasm"],feature_version,r["sha256"],rec["simulation_version"])
    require(expected==rec and canonical==raw,"Simulation candidate is not canonical or does not match its record.")
    return True

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__);subs=p.add_subparsers(dest="op",required=True)
    for cmd in ("check","pack"):
        s=subs.add_parser(cmd);s.add_argument("--manifest",type=Path,required=True);s.add_argument("--wasm",type=Path,required=True)
        if cmd=="pack":
            s.add_argument("--feature-version",required=True);s.add_argument("--feature-sha256",required=True)
            s.add_argument("--simulation-version",required=True);s.add_argument("--out",type=Path,required=True)
    s=subs.add_parser("submission-check",help="require a matching simulation candidate for the exact native feature")
    s.add_argument("--feature-index",type=Path,required=True)
    s.add_argument("--feature-zip",type=Path,required=True)
    s.add_argument("--feature-id",required=True);s.add_argument("--feature-version",required=True)
    s.add_argument("--simulation-candidate",type=Path,required=True)
    a=p.parse_args(argv)
    try:
        if a.op=="submission-check":
            submission_check(a.feature_index,a.feature_zip,a.feature_id,a.feature_version,a.simulation_candidate)
            print("Mandatory local native + SIM submission check passed; private runtime review still required.")
            return 0
        raw=read(a.manifest,MAX_MANIFEST);wasm=read(a.wasm,MAX_WASM)
        if a.op=="check":
            inspect_wasm(wasm,validate_descriptor(decode(raw)));print("ABI preflight passed; a sandboxed runtime test is still required.")
        else:
            record,archive=validate_candidate(raw,wasm,a.feature_version,a.feature_sha256,a.simulation_version)
            a.out.mkdir(parents=False,exist_ok=False)
            (a.out/"candidate.json").write_bytes(encoded(record));(a.out/"simulation.zip").write_bytes(archive)
            print("Private candidate written. Send both files privately to the maintainer; not a release.")
        return 0
    except (Error,OSError) as e:
        print(f"Error: {e}",file=sys.stderr);return 1
if __name__=="__main__":sys.exit(main())
