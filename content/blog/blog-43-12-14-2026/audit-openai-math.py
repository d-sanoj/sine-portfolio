#!/usr/bin/env python3
"""Read-only audit of openai/math Dec 12 2026 addition. Fetches text files only; executes no repo code."""
import json, re, urllib.request
BASE="https://raw.githubusercontent.com/openai/math/main/"
def get(p):
    with urllib.request.urlopen(BASE+p, timeout=60) as r: return r.read().decode()
readme=get("README.md"); history=get("history.md")
docs={n:get(f"lean/docs/{n}.md") for n in (382,383,384)}
challenges={}
for name in ["ExtendedRiemannHypothesis","ClassicalABC","EffectiveABC","Schanuel","PadicSchanuel"]:
    lean=get(f"lean/ComparatorChallenges/{name}.lean")
    cfg=json.loads(get(f"lean/ComparatorChallenges/{name}.json"))
    challenges[name]={"lines":len(lean.splitlines()),"sorry_in_challenge":len(re.findall(r'\bsorry\b',lean)),
      "theorems":cfg["theorem_names"],"permitted_axioms":cfg["permitted_axioms"],
      "enable_nanoda":cfg.get("enable_nanoda")}
out={
 "catalogue_manuscripts":int(re.search(r"catalogue contains (\d+) manuscripts",readme).group(1)),
 "catalogue_families":int(re.search(r"organized into (\d+) families",readme).group(1)),
 "dec12_new_manuscripts":int(re.search(r"added a total of (\w+) new manuscripts",history).group(1).replace("twelve","12")),
 "comparator_rows_by_family":{str(n):len(re.findall(r"^\| [^|]+ \| \[",d,re.M)) for n,d in docs.items()},
 "scope_not_covered_382":"Comparator statements do not cover" in docs[382],
 "challenges":challenges,
 "readme_raw_research_data":"raw research data" in readme,
 "readme_unformalized_could_have_issues":"unformalized results could have issues" in readme,
}
out["comparator_rows_total"]=sum(out["comparator_rows_by_family"].values())
print(json.dumps(out,indent=2))
with open("audit-openai-math.json","w") as f: json.dump(out,f,indent=2)
