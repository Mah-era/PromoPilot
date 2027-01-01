import json, shapely.geometry as g

a, b = [json.load(open("/tmp/bd" + str(i)))["features"] for i in (1, 2)]
ren = dict(
    Chittagong="Chattogram",
    Comilla="Cumilla",
    Barisal="Barishal",
    Bogra="Bogura",
    Jessore="Jashore",
    Brahamanbaria="Brahmanbaria",
    Nawabganj="Chapainawabganj",
    Rajshani="Rajshahi",
    Maulvibazar="Moulvibazar",
)


def name(x):
    n = x["properties"]["shapeName"]
    return ren.get(n, n)


for x in b:
    s = g.shape(x["geometry"])
    d = max(
        a, key=lambda f: g.shape(f["geometry"]).buffer(0).intersection(s.buffer(0)).area
    )
    x["properties"] = dict(name=name(x), division=name(d))
    x["geometry"] = g.mapping(s.simplify(0.005))
    print(x["properties"]) if "Noa" in x["properties"]["name"] else None
json.dump(dict(type="FeatureCollection", features=b), open("static/map.json", "w"))
