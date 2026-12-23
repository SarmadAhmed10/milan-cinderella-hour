"""Step 15. What does a screen reader receive from the PDF?

A screen reader does not see the page: it reads the tags of the file, in their order. This script reads the
same tags and writes them down, page by page, so that the order, the headings and the alternative texts can be
checked by eye.   ->  exercises/ex11-accessibility/what-a-screen-reader-gets.md
"""
import ctypes
import pathlib
import re

import pypdf
import pypdfium2
import pypdfium2.raw as c

ROOT = pathlib.Path(__file__).resolve().parents[1]
PDF = ROOT / "report/milan-cinderella-hour.pdf"
OUT = ROOT / "exercises/ex11-accessibility/what-a-screen-reader-gets.md"


def words(function, *arguments):
    """Ask PDFium for a text: first its length, then the text itself."""
    size = function(*arguments, None, 0)
    if size <= 2:
        return ""
    buffer = ctypes.create_string_buffer(size)
    function(*arguments, ctypes.cast(buffer, ctypes.POINTER(ctypes.c_ushort)) if function is c.FPDFTextObj_GetText else buffer, size)
    return re.sub(r"\s+", " ", buffer.raw[:size - 2].decode("utf-16-le"))


def read(page):
    """The tags of one page, in order: (kind, text) for headings, paragraphs, table rows and pictures."""
    text_page, pieces, lines, before = c.FPDFText_LoadPage(page), {}, [], None
    place = c.FS_MATRIX()
    for k in range(c.FPDFPage_CountObjects(page)):
        thing = c.FPDFPage_GetObject(page, k)
        if c.FPDFPageObj_GetType(thing) == c.FPDF_PAGEOBJ_TEXT:
            c.FPDFPageObj_GetMatrix(thing, place)
            tag, height = c.FPDFPageObj_GetMarkedContentID(thing), place.f                # the height of the line on the page
            new_line = before is not None and abs(height - before) > 1
            pieces.setdefault(tag, []).append((" " if new_line else "") + words(c.FPDFTextObj_GetText, thing, text_page))
            before = height
    pieces.pop(-1, None)                                         # words without a tag: a screen reader skips them

    def inside(element):
        """All the text under one tag."""
        parts = []
        for k in range(max(0, c.FPDF_StructElement_CountChildren(element))):
            child = c.FPDF_StructElement_GetChildAtIndex(element, k)
            if child:
                parts.append(inside(child))
            else:
                parts.append("".join(pieces.get(c.FPDF_StructElement_GetChildMarkedContentID(element, k), [])))
        return " ".join(p for p in parts if p.strip())

    def walk(element):
        kind = words(c.FPDF_StructElement_GetType, element)
        alternative = words(c.FPDF_StructElement_GetAltText, element)
        if kind == "Figure" or alternative:
            lines.append(("Picture", alternative or "NO ALTERNATIVE TEXT"))
        elif kind in ("H1", "H2", "H3", "P", "Caption"):
            lines.append((kind, inside(element)))
        elif kind == "TR":
            cells = [c.FPDF_StructElement_GetChildAtIndex(element, k) for k in range(c.FPDF_StructElement_CountChildren(element))]
            lines.append(("Row", " | ".join(inside(cell) for cell in cells if cell)))
        else:                                                    # a container: read what is inside, in order
            for k in range(max(0, c.FPDF_StructElement_CountChildren(element))):
                child = c.FPDF_StructElement_GetChildAtIndex(element, k)
                if child:
                    walk(child)
                else:
                    lines.append(("Text", "".join(pieces.get(c.FPDF_StructElement_GetChildMarkedContentID(element, k), []))))

    tree = c.FPDF_StructTree_GetForPage(page)
    for k in range(c.FPDF_StructTree_CountChildren(tree)):
        walk(c.FPDF_StructTree_GetChildAtIndex(tree, k))
    c.FPDF_StructTree_Close(tree)
    joined = []
    for kind, text in lines:
        text = re.sub(r"\s+", " ", text).strip()
        if text and kind == "Text" and joined and joined[-1][0] == "Text":
            joined[-1] = ("Text", joined[-1][1] + " " + text)
        elif text:
            joined.append((kind, text))
    return joined


info = pypdf.PdfReader(PDF)
document = pypdfium2.PdfDocument(PDF)
sheets = [document[k] for k in range(len(document))]                # kept in memory while PDFium reads them
found = [read(sheet.raw) for sheet in sheets]
pictures = [text for page in found for kind, text in page if kind == "Picture"]
missing = sum(text == "NO ALTERNATIVE TEXT" for text in pictures)
language, tagged = info.trailer["/Root"].get("/Lang"), bool(info.trailer["/Root"].get("/MarkInfo", {}).get("/Marked"))
print("tagged:", tagged, "| language:", language, "| pictures:", len(pictures), "| without alternative text:", missing)
print("sections:", [text for page in found for kind, text in page if kind == "H1"])
out = ["# What a screen reader gets from the PDF", "",
       f"Written by [`15_screen_reader.py`](../../scripts/15_screen_reader.py) from the tags of [the report](../../report/milan-cinderella-hour.pdf), in the order of the file. "
       f"Language of the file: {language}. Pictures: {len(pictures)}, all with an alternative text." if not missing else "", ""]
for number, page in enumerate(found, 1):
    out += [f"## Page {number}", ""] + [f"- **{kind}** {text}" for kind, text in page] + [""]
OUT.write_text("\n".join(out), encoding="utf-8")
