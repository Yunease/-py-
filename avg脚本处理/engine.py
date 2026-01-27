import sys
from docx import Document
import re

def clean_speaker(text):
    return re.sub(r"[（(].*?[）)]", "", text).strip()

def split_lines(text):
    return [l.strip() for l in re.split(r"\r?\n", text) if l.strip()]

def convert(docx_path, out_path):
    CHAPTER = "第三章"
    doc = Document(docx_path)

    tianqing = 0
    xiyue = 0
    lines = []

    for table in doc.tables:
        for row in table.rows:
            col1 = row.cells[0].text.strip()
            col2 = row.cells[1].text.strip()
            col3 = row.cells[2].text.strip()
            col4 = row.cells[3].text.strip()

            if col1:
                lines.append("changeBg: 选择背景图片;")

            speaker = clean_speaker(col2)
            if speaker == "玩家":
                speaker = "{pname}"

            for text in split_lines(col3):
                suffix = ""
                if speaker == "天晴":
                    tianqing += 1
                    suffix = f" -dubbing/{CHAPTER}/天晴/{tianqing}.mp3"
                elif speaker == "希夜":
                    xiyue += 1
                    suffix = f" -dubbing/{CHAPTER}/希夜/{xiyue}.mp3"

                lines.append(f"{speaker}:{text}{suffix};")

            if col4:
                lines += ["——————————","-","-","-","-","-","——————————"]

    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

if __name__ == "__main__":
    convert(sys.argv[1], sys.argv[2])
