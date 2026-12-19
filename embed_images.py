#!/usr/bin/env python3
"""사진 폴더의 그림을 보고서 HTML 한 파일 안에 넣는다.

쓰는 법:  python3 embed_images.py "보고서.html" 사진폴더

사진폴더의 home.webp 는 보고서에서 class="shot img-home" 으로 쓴다.
보고서 <style> 안의 /*IMAGES*/ 와 /*END IMAGES*/ 사이를 새로 채우므로 몇 번이든 다시 돌려도 된다.
보고서가 쓰는 img-이름 중 사진이 없는 것이 있으면 아무것도 바꾸지 않고 멈춘다.
"""
import base64
import pathlib
import re
import sys

MIME = {".webp": "image/webp", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png"}
SLOT = re.compile(r"/\*IMAGES\*/.*?/\*END IMAGES\*/", re.S)


def main(html_path, folder):
    html_file = pathlib.Path(html_path)
    html = html_file.read_text(encoding="utf-8")
    if not SLOT.search(html):
        sys.exit("보고서에 /*IMAGES*/ ... /*END IMAGES*/ 자리가 없다. example.html 의 <style> 끝부분을 그대로 둔다.")

    shots = {p.stem: p for p in sorted(pathlib.Path(folder).iterdir()) if p.suffix.lower() in MIME}
    bad = [n for n in shots if not re.fullmatch(r"[a-z0-9-]+", n)]
    if bad:
        sys.exit("사진 이름은 영어 소문자 · 숫자 · 하이픈만 쓴다: " + ", ".join(bad))

    used = set(re.findall(r'class="[^"]*\bimg-([a-z0-9-]+)', html))
    missing = sorted(used - shots.keys())
    if missing:
        sys.exit("보고서가 쓰는데 사진이 없다: " + ", ".join(missing))

    rules = [
        ".img-%s{background-image:url(data:%s;base64,%s)}"
        % (n, MIME[p.suffix.lower()], base64.b64encode(p.read_bytes()).decode())
        for n, p in shots.items()
        if n in used
    ]
    block = "/*IMAGES*/\n" + "\n".join(rules) + "\n/*END IMAGES*/"
    html_file.write_text(SLOT.sub(lambda _: block, html), encoding="utf-8")

    unused = sorted(shots.keys() - used)
    print("사진 %d장을 넣었다. 파일 크기 %dKB." % (len(rules), html_file.stat().st_size // 1024))
    if unused:
        print("쓰이지 않아 넣지 않은 사진: " + ", ".join(unused))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
