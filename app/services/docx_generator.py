from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from PIL import Image 
import re
import os


# ----------------------------------------
# 🔧 TABLE BORDER
# ----------------------------------------
def set_table_border(table):
    tbl = table._element
    tblPr = tbl.tblPr

    borders = OxmlElement('w:tblBorders')

    for border_name in ['top', 'left', 'bottom', 'right', 'insideH', 'insideV']:
        border = OxmlElement(f'w:{border_name}')
        border.set(qn('w:val'), 'single')
        border.set(qn('w:sz'), '12')
        border.set(qn('w:space'), '0')
        border.set(qn('w:color'), '000000')
        borders.append(border)

    tblPr.append(borders)


# ----------------------------------------
# 🔤 FONT SETTER
# ----------------------------------------
def set_font(paragraph):
    for run in paragraph.runs:
        run.font.name = "Times New Roman"
        run._element.rPr.rFonts.set(qn('w:eastAsia'), 'Times New Roman')
        run.font.size = Pt(12)


# ----------------------------------------
# 👤 EXTRACT APPLICANTS
# ----------------------------------------
def extract_applicants(front_text):
    return re.findall(r'[A-Z]\.[A-Z]+\s[A-Z]+', front_text)


# ----------------------------------------
# 📄 FRONT PAGE
# ----------------------------------------
def generate_front_page(doc, data, front_text):

    section = doc.sections[0]
    section.top_margin = Inches(0.5)
    section.bottom_margin = Inches(0.5)
    section.left_margin = Inches(0.5)
    section.right_margin = Inches(0.5)

    table = doc.add_table(rows=8, cols=1)
    table.autofit = False
    table.columns[0].width = Inches(7.3)

    set_table_border(table)

    # HEADER
    cell = table.cell(0, 0)
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER

    run = p.add_run(
        "FORM 2\nTHE PATENT ACT 1970\n(39 of 1970)\n&\n"
        "The Patents Rules, 2003\n\n"
        "PROVISIONAL/COMPLETE SPECIFICATION\n"
        "(See Section 10 and rule 13)"
    )
    run.bold = True
    set_font(p)

    # TITLE
    cell = table.cell(1, 0)
    p = cell.paragraphs[0]
    run = p.add_run("1. TITLE OF THE INVENTION:\n\n")
    run.bold = True
    p.add_run(data.get("title", ""))
    set_font(p)

    # APPLICANTS
    applicants = extract_applicants(front_text)

    cell = table.cell(2, 0)
    p = cell.paragraphs[0]
    run = p.add_run("2. APPLICANT(S)\n\n")
    run.bold = True

    for i, name in enumerate(applicants):
        p.add_run(f"{chr(97+i)}. NAME: {name}\n")

    p.add_run("NATIONALITY: Indian\nADDRESS: ________")
    set_font(p)

    # PREAMBLE
    cell = table.cell(3, 0)
    p = cell.paragraphs[0]
    run = p.add_run("3. PREAMBLE OF THE DESCRIPTION\n")
    run.bold = True

    inner_table = cell.add_table(rows=2, cols=2)
    inner_table.autofit = False
    inner_table.columns[0].width = Inches(3.65)
    inner_table.columns[1].width = Inches(3.65)

    inner_table.cell(0, 0).text = "PROVISIONAL"
    inner_table.cell(0, 1).text = "COMPLETE"

    inner_table.cell(1, 0).text = "The following specification describes the invention."
    inner_table.cell(1, 1).text = (
        "The following specification particularly describes the invention "
        "and the manner in which it is to be performed."
    )

    set_table_border(inner_table)

    # DESCRIPTION NOTE
    cell = table.cell(4, 0)
    p = cell.paragraphs[0]
    run = p.add_run("4. DESCRIPTION")
    run.bold = True
    p.add_run("(Description shall start from the next page.)")

    # CLAIMS NOTE
    cell = table.cell(5, 0)
    p = cell.paragraphs[0]
    run = p.add_run("5. CLAIMS ")
    run.bold = True
    p.add_run("(Start on separate page)")

    # DATE
    cell = table.cell(6, 0)
    p = cell.paragraphs[0]
    run = p.add_run("6. DATE AND SIGNATURE ")
    run.bold = True

    # ABSTRACT NOTE
    cell = table.cell(7, 0)
    p = cell.paragraphs[0]
    run = p.add_run("7. ABSTRACT OF THE INVENTION ")
    run.bold = True


# ----------------------------------------
# 🧠 ADD SECTION HELPER
# ----------------------------------------
def add_section(doc, title, content):
    doc.add_heading(title, level=1)
    para = doc.add_paragraph(content)
    para.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

def fix_image(path):
    try:
        img = Image.open(path)
        rgb_img = img.convert("RGB")

        base, ext = os.path.splitext(path)
        fixed_path = f"{base}_fixed.jpg" 

        rgb_img.save(fixed_path, "JPEG")

        return fixed_path
    except:
        return path
# ----------------------------------------
# 📄 MAIN DOC GENERATOR
# ----------------------------------------
def generate_patent_docx(data, front_text, figures):

    doc = Document()

    # FRONT PAGE
    generate_front_page(doc, data, front_text)

    # ----------------------------------------
    # 📄 MAIN CONTENT
    # ----------------------------------------
    doc.add_page_break()

    # FIELD
    add_section(doc, "FIELD OF THE INVENTION:", data.get("field_of_invention", ""))

    # BACKGROUND
    bg = data.get("background_of_invention", {})
    background_text = " ".join([
        bg.get("prior_art", "").strip(),
        bg.get("problems_in_existing_systems", "").strip(),
        bg.get("limitations", "").strip()
    ]).strip()
    add_section(doc, "BACKGROUND OF THE INVENTION:", background_text)

    # OBJECTIVES
    add_section(doc, "OBJECT OF THE INVENTION:", data.get("objectives_of_invention", ""))

    # SUMMARY
    add_section(doc, "SUMMARY OF THE INVENTION:", data.get("summary_of_invention", ""))

    # DRAWING DESCRIPTION
    add_section(doc, "BRIEF DESCRIPTION OF THE DRAWINGS:", data.get("brief_description_of_drawings", ""))

    # DETAILED
    add_section(doc, "DETAILED DESCRIPTION OF THE INVENTION:", data.get("detailed_description_of_invention", ""))

    # ----------------------------------------
    # 📄 CLAIMS
    # ----------------------------------------
    doc.add_page_break()
    doc.add_heading("CLAIMS", 1)
    doc.add_paragraph(data.get("claims", ""))

    # ----------------------------------------
    # 📄 ABSTRACT
    # ----------------------------------------
    doc.add_page_break()
    doc.add_heading("ABSTRACT", 1)
    doc.add_paragraph(data.get("abstract", ""))

    # ----------------------------------------
    # 📄 DRAWINGS (IMAGES)
    # ----------------------------------------
    doc.add_page_break()
    doc.add_heading("DRAWINGS", 0)

    for fig in figures:
        
        try:
            raw_path = fig.get("image_path")

        # 🔥 STEP 1: normalize path
            if raw_path:
                path = os.path.normpath(raw_path)
                path = fix_image(path)   # 🔥 IMPORTANT
            else:
                path = None

            print("Trying image:", path)

            # 🔥 STEP 2: insert image
            if path and os.path.exists(path):
                p = doc.add_paragraph()
                run = p.add_run()
                run.add_picture(path, width=Inches(4.5))
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            else:
                print("❌ Missing:", path)
                doc.add_paragraph("[Missing Image]")
            
            caption = fig.get("caption", "")
            if caption:
                cap_para = doc.add_paragraph(caption)
                cap_para.alignment = WD_ALIGN_PARAGRAPH.CENTER

        except Exception as e:
            print("❌ ERROR:", path, str(e))
            doc.add_paragraph("[Image Error]")

    file_path = "patent_output.docx"
    doc.save(file_path)

    return file_path