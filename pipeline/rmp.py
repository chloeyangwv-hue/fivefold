import json, sys, time, base64, urllib.request
OUT = sys.argv[1]
SCHOOLS = {'CM':234,'HM':400,'PO':774,'PZ':768,'SC':889}
Q = """query($q:TeacherSearchQuery!,$after:String){newSearch{teachers(query:$q,first:500,after:$after){
 pageInfo{hasNextPage endCursor} edges{node{legacyId firstName lastName department avgRating avgDifficulty numRatings wouldTakeAgainPercent}}}}}"""
res = []
for aff, sid in SCHOOLS.items():
    sid_b64 = base64.b64encode(f"School-{sid}".encode()).decode()
    after = None; n = 0
    while True:
        body = json.dumps({"query":Q,"variables":{"q":{"text":"","schoolID":sid_b64,"fallback":False},"after":after}}).encode()
        req = urllib.request.Request("https://www.ratemyprofessors.com/graphql", data=body,
              headers={"Authorization":"Basic dGVzdDp0ZXN0","Content-Type":"application/json","User-Agent":"Mozilla/5.0"})
        d = json.load(urllib.request.urlopen(req, timeout=30))
        t = d["data"]["newSearch"]["teachers"]
        for e in t["edges"]:
            x = e["node"]; x["school"] = aff; res.append(x); n += 1
        if not t["pageInfo"]["hasNextPage"]: break
        after = t["pageInfo"]["endCursor"]; time.sleep(1)
    print(aff, n, file=sys.stderr); time.sleep(1)
json.dump(res, open(OUT,"w"))
