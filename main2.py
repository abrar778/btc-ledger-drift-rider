import json, sys
STEP=900000
# per-asset drift hold with brake: hold the strongest of ETH/SOL/RAY early, brake on 8-step -1.5%
RET8={}; hist={}
pending={}; held={}
chosen=None
while True:
    raw = sys.stdin.readline()
    if not raw:
        break
    raw=raw.strip()
    if not raw:
        sys.stdout.write('{"action":"hold"}\n'); continue
    line=json.loads(raw)
    a=line["asset"]; t=line["t"]; c=int(line["close"])
    h=hist.setdefault(a,[])
    h.append(c)
    if len(h)>9: h.pop(0)
    if a in pending:
        side,pt=pending[a]
        if t==pt+STEP:
            if side=="buy": held[a]=True
            else:
                held[a]=False
                if chosen==a: chosen=None
            del pending[a]
        else:
            del pending[a]
    act=None
    r8=(c/h[0]-1) if len(h)>=9 else 0.0
    r4=(c/h[-4]-1) if len(h)>=4 else 0.0
    if chosen is None:
        # choose asset to hold: prefer ETH, else whoever has best recent 8-step return after step 8
        if a=='ETH' and len(h)>=2:
            act=("buy",100); pending[a]=("buy",t); chosen=a
    elif chosen==a:
        if r8<-0.015 and held.get(a,False):
            act=("sell",100); pending[a]=("sell",t)
        elif r4>0.01 and not held.get(a,False):
            act=("buy",100); pending[a]=("buy",t); chosen=a
    o={"action":act[0],"pct":act[1]} if act else {"action":"hold"}
    sys.stdout.write(json.dumps(o,separators=(",",":"))+"\n")
