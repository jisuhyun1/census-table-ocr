"""raw_ocr.json + review.json -> table.csv, document.md, manifest.json, 좌표표, 시각화.
document.md가 이미 있으면 손으로 적은 검토 기록을 지키려고 멈춘다. 다시 만들려면 --force."""
import csv, hashlib, json, os, platform, re, shutil, sys
from datetime import datetime
from importlib.metadata import version
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "outputs" / "ocr"
IMG = OUT / "input_census_table.png"
DOC = OUT / "document.md"
if DOC.exists() and "--force" not in sys.argv:
    sys.exit("document.md가 이미 있습니다. 덮어쓰려면 --force")
load = lambda p: json.loads(p.read_text(encoding="utf-8"))
raw, review, run = load(OUT/"raw_ocr.json"), load(OUT/"review.json"), load(OUT/"run_info.json")
fix = {c["id"]: c for c in review["corrections"]}

# 원본 이미지의 괘선 위치(px): 열 경계 x, 본문 위아래 y
X1, X2, TOP, BOTTOM = 672, 856, 97, 455
items = []
for i, (t, s, b) in enumerate(zip(raw["rec_texts"], raw["rec_scores"], raw["rec_boxes"])):
    if i in fix:
        assert fix[i]["raw"] == t, (i, t)
    cx, cy = (b[0]+b[2])/2, (b[1]+b[3])/2
    items.append(dict(id=i, raw=t, text=fix[i]["fixed"] if i in fix else t, score=s, box=b, cy=cy,
                      section="header" if cy < TOP else "body" if cy < BOTTOM else "footnote",
                      col=0 if cx < X1 else 1 if cx < X2 else 2, row=None))
rows = [dict(name=re.sub(r"[ .]+$", "", x["text"]), y=x["cy"], left=x["box"][0], label=x, cells={})
        for x in items if x["section"] == "body" and x["col"] == 0]
rows.sort(key=lambda r: r["y"])
for x in items:
    if x["section"] != "body": continue
    r = min(rows, key=lambda r: abs(r["y"]-x["cy"]))
    assert abs(r["y"]-x["cy"]) < 11, x
    x["row"] = rows.index(r) + 1
    if x["col"]:
        assert x["col"] not in r["cells"], x
        r["cells"][x["col"]] = x
def number(x):
    return int(re.sub(r"[ ,.]", "", x["text"])) if x else None
flag_rows = {n["row"] for n in review["needs_check"] if n["row"]}
for k, r in enumerate(rows):
    r["area"], r["pop"] = number(r["cells"].get(1)), number(r["cells"].get(2))
    r["foot"] = fix.get(r["cells"][2]["id"], {}).get("footnote", "")
    r["level"] = 0 if k == 0 else 1 if r["left"] < 50 else 2
    r["check"] = r["name"] in flag_rows or r["foot"] == "2"

# 합계 검산
S = lambda key, lv: sum(r[key] or 0 for r in rows if r["level"] == lv)
checks = []
for key, label in (("area", "Gross area"), ("pop", "Population: 1910")):
    checks.append((f"{label}: 하위 8개 지역 합 = Outlying possessions", S(key, 2), rows[2][key]))
    checks.append((f"{label}: 본토 + 속령 = 전체", S(key, 1), rows[0][key]))
H = ["Area", "Gross area (land and water) in square miles", "Population: 1910"]
notes = {"1": "Population in 1903", "2": "Population in 1912"}
with open(OUT/"table.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f); w.writerow(H + ["Level", "Footnote", "확인 필요"])
    for r in rows:
        w.writerow([r["name"], "" if r["area"] is None else r["area"], r["pop"], r["level"],
                    notes.get(r["foot"], ""), "확인 필요" if r["check"] else ""])
with open(OUT/"text_boxes.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f); w.writerow("id raw_text corrected_text score x_min y_min x_max y_max section table_row table_col".split())
    for x in items:
        w.writerow([x["id"], x["raw"], x["text"] if x["id"] in fix else "", f"{x['score']:.4f}", *x["box"],
                    x["section"], x["row"] or "", x["col"]+1 if x["section"] != "footnote" else ""])

# 시각화: 파랑=그대로, 빨강=수정, 주황=확인 필요
Z = 2
im = Image.open(IMG).convert("RGB"); im = im.resize((im.width*Z, im.height*Z), Image.LANCZOS)
d = ImageDraw.Draw(im); font = ImageFont.load_default(size=15)
check_ids = {n["id"] for n in review["needs_check"] if n["id"] is not None}
def mark(b, color, tag):
    b = [v*Z for v in b]; d.rectangle(b, outline=color, width=3)
    w = d.textlength(tag, font=font)+6
    d.rectangle([b[0]-w, b[1], b[0], b[1]+18], fill=color); d.text((b[0]-w+3, b[1]), tag, fill="white", font=font)
for x in items:
    mark(x["box"], "#d97700" if x["id"] in check_ids else "#d01c1c" if x["id"] in fix else "#1f6fd6", str(x["id"]))
for r in rows:
    if r["area"] is None: mark([X1+6, r["y"]-10, X2-6, r["y"]+10], "#d97700", "?")
im.save(OUT/"review_overlay.png")
vis = OUT/"_vis"/"input_census_table_ocr_res_img.png"
if vis.exists(): shutil.move(vis, OUT/"ocr_regions.png"); vis.parent.rmdir()

fmt = lambda v: "" if v is None else f"{v:,}"
L = ["# Table 1. 미국과 속령의 면적·인구 (1910)", "",
 "- 출처: 미국 인구조사국 1910 인구조사 보고서(1913년 발행), PDF 2쪽 · 인쇄 22쪽",
 "- 원문: https://www2.census.gov/library/publications/decennial/1910/volume-1/volume-1-p3.pdf",
 "- 출처와 쪽수는 이미지를 제공한 교안의 표기를 옮긴 것이며, 원문 PDF를 열어 확인하지는 않았습니다.", "",
 "## 표", "", "| " + " | ".join(H) + " | 비고 |", "|---|---:|---:|---|"]
for r in rows:
    n = ("&emsp;"*r["level"] if r["level"] == 2 else "") + (f"**{r['name']}**" if r["level"] == 0 else r["name"])
    L.append(f"| {n} | {fmt(r['area'])} | {fmt(r['pop'])}{f'<sup>{r['foot']}</sup>' if r['foot'] else ''} | {'확인 필요' if r['check'] else ''} |")
L += ["", "<sup>1</sup> Population in 1903.  ", "<sup>2</sup> Population in 1912. (확인 필요)", "",
 "## 원본과 대조", "",
 "번호는 `text_boxes.csv`의 id입니다. 파랑은 그대로 쓴 값, 빨강은 고친 값, 주황은 확인 필요입니다.", "",
 "![번호를 붙인 원본](review_overlay.png)", "",
 "### 확인 필요", "", "| 위치 | 상자 번호 | 현재 값 | 확인할 내용 | 확인 결과 | 확인자·날짜 |", "|---|---|---|---|---|---|"]
L += [f"| {n['where']} | {'?' if n['id'] is None else n['id']} | {n['current']} | {n['why']} |  |  |" for n in review["needs_check"]]
L += ["", "### 수정 내역", "", "| 위치 | 상자 번호 | 원시 인식 | 고친 값 | 이유 |", "|---|---|---|---|---|"]
L += [f"| {c['where']} | {c['id']} | `{c['raw']}` | {c['fixed'].replace(', ', ',')}{' + 각주 '+c['footnote'] if 'footnote' in c else ''} | {c['reason']} |" for c in review["corrections"]]
L += ["", "이 밖에 숫자 안의 공백과 잘못 찍힌 마침표(예: `1.15, 026` → 115,026, `1, 118, 01.2` → 1,118,012), 지역명 뒤의 점선은 규칙으로 지웠습니다. 원시 인식값은 `text_boxes.csv`에 그대로 있습니다.", "",
 "### 합계 검산", "", "| 검산 | 계산 | 표의 값 | 결과 |", "|---|---:|---:|---|"]
L += [f"| {a} | {b:,} | {c:,} | {'일치' if b == c else '**불일치**'} |" for a, b, c in checks]
L += ["", "### 검토자 추가 기록", "", "| 날짜 | 위치(행 / 열) | 이전 값 | 고친 값 | 근거 | 검토자 |", "|---|---|---|---|---|---|", "|  |  |  |  |  |  |", ""]
DOC.write_text("\n".join(L), encoding="utf-8")

sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
cache = Path(os.environ.get("PADDLE_PDX_CACHE_HOME", ROOT/".paddlex"))/"official_models"
model = lambda n: {"name": n, "weights_sha256": sha(cache/n/"inference.pdiparams")}
(OUT/"manifest.json").write_text(json.dumps({
 "created_at": datetime.now().astimezone().isoformat(timespec="seconds"),
 "source": {"title": "미국 인구조사국 1910 인구조사 보고서", "published": 1913, "table": "Table 1",
   "pdf_page": 2, "printed_page": 22,
   "url": "https://www2.census.gov/library/publications/decennial/1910/volume-1/volume-1-p3.pdf",
   "license": "퍼블릭 도메인(미국 연방정부 발행)",
   "basis": "교안 'AI가 문서와 사진에서 무엇을 꺼내는가.pdf' 11쪽의 표기. 원문 PDF와 직접 대조하지 않음"},
 "input": {"file": IMG.name, "sha256": sha(IMG), "size_px": list(Image.open(IMG).size), "dpi": 200,
   "original_location": "바탕화면/에이전트 교안/input_census_table.png"},
 "models": {"detection": model("PP-OCRv5_server_det"), "recognition": model("en_PP-OCRv5_mobile_rec")},
 "packages": {"python": platform.python_version(), **{p: version(p) for p in ("paddlepaddle", "paddleocr", "paddlex", "numpy", "opencv-contrib-python", "pillow")}},
 "execution": {"location": "로컬 PC", "os": platform.platform(), "device": "cpu", "load_seconds_including_model_download": run["load_seconds"], "predict_seconds": run["predict_seconds"]},
 "settings": {"paddleocr": run["settings"], "detection": raw["text_det_params"], "recognition_score_threshold": raw["text_rec_score_thresh"],
   "table_grid_px": {"column_borders_x": [X1, X2], "body_y": [TOP, BOTTOM]}},
 "review": {"corrections": len(fix), "needs_check": len(review["needs_check"]), "sums_match": all(b == c for _, b, c in checks),
   "reviewed_by": "Claude가 확대 이미지로 대조. 사람의 검토는 아직 없음"},
 "scripts": ["run_ocr.py", "build_table.py"],
 "outputs": sorted(p.name for p in OUT.iterdir() if p.is_file() and p.name != "manifest.json")
}, ensure_ascii=False, indent=2), encoding="utf-8")
