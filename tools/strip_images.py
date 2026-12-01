"""Git temizleme filtresi: notebook'tan yalnızca GÖRSEL çıktıları siler.

Ödev kuralı 18.5 gereği veri seti görüntüleri GitHub'a yüklenmez. Metin çıktıları
(tablolar, metrikler, print çıktıları) korunur; grafik ve görüntü çıktıları silinir.
Yerel notebook değişmez, yalnızca Git'e giden kopya temizlenir.
Kullanım: git config filter.stripimg.clean "<python> tools/strip_images.py"
"""
import json
import re
import sys

IMG_HTML = re.compile(r"<img|data:image", re.I)
FIG_TEXT = re.compile(r"^<Figure size .*>$")


def clean_output(out):
    if out.get("output_type") not in ("display_data", "execute_result"):
        return out                                   # stream, error: aynen kalır
    data = out.get("data", {})
    data = {k: v for k, v in data.items() if not k.startswith("image/")}
    html = data.get("text/html")
    if html and IMG_HTML.search("".join(html) if isinstance(html, list) else html):
        data.pop("text/html")
    text = data.get("text/plain")
    text = "".join(text) if isinstance(text, list) else (text or "")
    if not data or (set(data) == {"text/plain"} and FIG_TEXT.match(text.strip())):
        return None                                  # yalnızca grafikten oluşan çıktı
    out["data"] = data
    out.get("metadata", {}).pop("image/png", None)
    return out


nb = json.load(sys.stdin)
for cell in nb.get("cells", []):
    if cell.get("cell_type") == "code":
        cell["outputs"] = [o for o in map(clean_output, cell.get("outputs", [])) if o is not None]
json.dump(nb, sys.stdout, indent=1, ensure_ascii=False)
sys.stdout.write("\n")
