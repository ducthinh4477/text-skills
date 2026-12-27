"""Tạo .docx nhỏ trong lúc kiểm thử, để kho không chứa bài làm thật."""
import zipfile

NS = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
KIEU = f"""<w:styles {NS}><w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="Times New Roman"/><w:sz w:val="26"/></w:rPr></w:rPrDefault></w:docDefaults>
<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:pPr><w:spacing w:line="360" w:lineRule="auto"/><w:jc w:val="both"/></w:pPr></w:style>
<w:style w:type="paragraph" w:styleId="H1"><w:name w:val="heading 1"/><w:basedOn w:val="Normal"/><w:pPr><w:jc w:val="center"/></w:pPr><w:rPr><w:b/><w:sz w:val="28"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="H2"><w:name w:val="heading 2"/><w:basedOn w:val="Normal"/><w:pPr><w:jc w:val="left"/></w:pPr><w:rPr><w:b/><w:caps/></w:rPr></w:style></w:styles>"""
SO = f"""<w:numbering {NS}><w:abstractNum w:abstractNumId="0"><w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="bullet"/><w:lvlText w:val="\uf0b7"/><w:rPr><w:rFonts w:ascii="Symbol" w:hAnsi="Symbol"/></w:rPr></w:lvl><w:lvl w:ilvl="1"><w:start w:val="1"/><w:numFmt w:val="bullet"/><w:lvlText w:val="o"/></w:lvl></w:abstractNum>
<w:abstractNum w:abstractNumId="1"><w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="decimal"/><w:lvlText w:val="[%1]"/></w:lvl></w:abstractNum>
<w:num w:numId="1"><w:abstractNumId w:val="0"/></w:num><w:num w:numId="2"><w:abstractNumId w:val="1"/></w:num></w:numbering>"""


def p(chu, kieu=None, so=None, rpr="", cap=0):
    k = f'<w:pStyle w:val="{kieu}"/>' if kieu else ""
    n = f'<w:numPr><w:ilvl w:val="{cap}"/><w:numId w:val="{so}"/></w:numPr>' if so else ""
    return f'<w:p><w:pPr>{k}{n}</w:pPr><w:r>{f"<w:rPr>{rpr}</w:rPr>" if rpr else ""}<w:t>{chu}</w:t></w:r></w:p>'


def bang(*hang):
    return "<w:tbl>" + "".join("<w:tr>" + "".join(f"<w:tc>{p(o)}</w:tc>" for o in h) + "</w:tr>" for h in hang) + "</w:tbl>"


def tao(duong_dan, *than, le=(1134, 1134, 1701, 1134), mo_ta="", truoc=""):
    t, d, tr, ph = le
    sect = f'<w:sectPr><w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="{t}" w:bottom="{d}" w:left="{tr}" w:right="{ph}"/></w:sectPr>'
    with zipfile.ZipFile(duong_dan, "w") as z:
        z.writestr("word/document.xml", f'{truoc}<w:document {NS}><w:body>{"".join(than)}{sect}</w:body></w:document>')
        z.writestr("word/styles.xml", KIEU)
        z.writestr("word/numbering.xml", SO)
        z.writestr("docProps/app.xml", "<Properties><Application>Microsoft Word</Application><TotalTime>5</TotalTime></Properties>")
        z.writestr("docProps/core.xml", f"<cp xmlns:dc='d'><dc:creator>Ten Rieng</dc:creator><dc:description>{mo_ta}</dc:description></cp>")
    return duong_dan
