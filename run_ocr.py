"""Table 1 이미지에 PaddleOCR(영어 인식 모델)을 실행하고 원시 결과를 저장한다."""
import json, os, sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)
os.environ.setdefault("PADDLE_PDX_CACHE_HOME", str(ROOT / ".paddlex"))
from paddleocr import PaddleOCR

OUT = ROOT / "outputs" / "ocr"
SETTINGS = dict(lang="en", ocr_version="PP-OCRv5", device="cpu", enable_mkldnn=False,
                use_doc_orientation_classify=False, use_doc_unwarping=False,
                use_textline_orientation=False, return_word_box=False)
t = time.time()
ocr = PaddleOCR(**SETTINGS)
t1 = time.time()
res = ocr.predict("outputs/ocr/input_census_table.png")
t2 = time.time()
assert len(res) == 1
res[0].save_to_json(str(OUT / "raw_ocr.json"))
res[0].save_to_img(str(OUT / "_vis"))
d = res[0].json["res"]
(OUT / "run_info.json").write_text(json.dumps(
    {"settings": SETTINGS, "load_seconds": round(t1-t, 1), "predict_seconds": round(t2-t1, 1)}, indent=2), encoding="utf-8")
for s, c, b in zip(d["rec_texts"], d["rec_scores"], d["rec_boxes"]):
    print(f"{c:.3f} {b} {s!r}")
