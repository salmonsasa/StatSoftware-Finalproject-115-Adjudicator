import json
REQUIRED = ["id", "who", "measure", "unit", "dec", "test", "h1", "alpha",
            "mu0", "n", "xbar", "sigma", "s", "rumor_type"]
ANSWERS = {"stat", "crit", "p", "decision", "df"}   # 答案欄位不能出現

questions = json.load(open("data/questions.json", encoding="utf-8"))

errs = []
for i, L in enumerate(questions, 1):
    tag = f"第 {i} 關"
    missing = [k for k in REQUIRED if k not in L]
    if missing:
        errs.append(f"{tag}：缺少欄位 {missing}")
        continue
    if ANSWERS & set(L):
        errs.append(f"{tag}：不能包含答案欄位 {sorted(ANSWERS & set(L))}")
    if L["test"] not in ("z", "t"):
        errs.append(f"{tag}：test 必須是 z 或 t")
    if L["h1"] not in ("gt", "lt", "ne"):
        errs.append(f"{tag}：h1 必須是 gt、lt 或 ne")
    if L["alpha"] not in (0.1, 0.05, 0.01):
        errs.append(f"{tag}：alpha 必須是 0.1、0.05 或 0.01")
    sd = L["sigma"] if L["test"] == "z" else L["s"]
    if not (isinstance(sd, (int, float)) and sd > 0):
        errs.append(f"{tag}：{L['test']} 檢定需要正的 {'sigma' if L['test'] == 'z' else 's'}")
    if L["xbar"] == L["mu0"]:
        errs.append(f"{tag}：xbar 不可等於 mu0")