import json, sys
L = [("dance music christmas party", [55,50,52,47,48,50,55]), ("Give me the moon", [50,52,53,55]),
     ("Sweet wine, the long road home is calling", [50,52,53,55,53,52,50,48,50,52]),
     ("She thought the village judge was rough and cheap", [48,50,52,53,52,50,48,47,48,50,52]),
     ("Yellow birds flew over zero hidden fences", [45,47,48,50,52,53,52,50,48,47,45,47])]
for i,(t,n) in enumerate(L):
    json.dump({"text": t, "notes": [[m, 0.4] for m in n]}, open(f"/tmp/l{i}.json","w"))
