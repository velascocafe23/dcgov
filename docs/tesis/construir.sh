#!/bin/sh
# El informe se construye en un orden y no en otro: cada guion busca parrafos por
# su texto, de modo que uno que corra antes de tiempo no encuentra lo que viene a
# corregir. Las figuras van al final porque anclan en parrafos que las rondas
# anteriores reescriben.
set -e
V="$1"
rm -rf un && mkdir -p un && (cd un && unzip -q ../base.docx)
python texto.py   >/dev/null
python ronda3.py  >/dev/null
python ronda4.py  >/dev/null
python ronda5.py  >/dev/null
python figuras.py
rm -f "Informe_Final_MCD_UPB_Velasco_$V.docx" "Informe_Final_MCD_UPB_Velasco_$V.pdf"
(cd un && zip -q -r "../Informe_Final_MCD_UPB_Velasco_$V.docx" . -x '.*')
soffice --headless --convert-to pdf "Informe_Final_MCD_UPB_Velasco_$V.docx" >/dev/null 2>&1
/home/claude/dcgov/.venv/bin/python - "$V" <<'PY'
import html, pathlib, re, sys, zipfile
v = sys.argv[1]
x = zipfile.ZipFile(f"Informe_Final_MCD_UPB_Velasco_{v}.docx").read("word/document.xml").decode("utf8")
ps = ["".join(re.findall(r"<w:t[^>]*>([^<]*)", m.group(0))) for m in re.finditer(r"<w:p[ >].*?</w:p>", x, flags=re.S)]
destino = pathlib.Path(f"/home/claude/dcgov/docs/tesis/informe_{v.lower().replace('_','')}.md")
destino.write_text("\n\n".join(html.unescape(p).strip() for p in ps), encoding="utf8")
print(f"{len(ps)} parrafos -> {destino.name}")
PY
