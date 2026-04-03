import fitz
import re
import pdfplumber
import os
import io

SECTION_PATTERNS = [
    "PROGRAM EDUCATIONAL OBJECTIVES",
    "PROGRAM OUTCOMES",
    "PROGRAM SPECIFIC OUTCOMES",
    "ABSTRACT",
    "TABLE OF CONTENTS",
    "LIST OF FIGURES",
    "REFERENCES"
]

# ----------------------------------------
# 🔍 HELPER: FLEXIBLE SECTION FINDER
# ----------------------------------------
def find_section(structured_data, keywords):
    for key, value in structured_data.items():
        for keyword in keywords:
            if keyword in key.upper():
                return value
    return ""


# ----------------------------------------
# 📄 MAIN EXTRACTION FUNCTION
# ----------------------------------------
async def extract_document(file):
    try:
        contents = await file.read()
        pdf = fitz.open(stream=contents, filetype="pdf")

        figure_captions = []

        # -----------------------------
        # FIGURE CAPTION EXTRACTION
        # -----------------------------
        for page_index in range(len(pdf)):
            page = pdf[page_index]
            text = page.get_text("text")

            matches = re.findall(
                r'(Fig(?:ure)?\s*\d+\.\d+[:\-\s].*)',
                text,
                re.IGNORECASE
            )

            for match in matches:
                figure_captions.append({
                    "page": page_index + 1,
                    "caption": match.strip()
                })

        # -----------------------------
        # FULL TEXT EXTRACTION
        # -----------------------------
        full_text = ""
        for page in pdf:
            full_text += page.get_text("text") + "\n"

        text = re.sub(r'\n(?=[a-z])', ' ', full_text)
        text = re.sub(r'\n\s*\n', '\n\n', text)
        text = re.sub(r' +', ' ', text).strip()

        structured_data = {}
        current_section = "FRONT PAGE"
        structured_data[current_section] = ""

        inside_toc = False
        lines = text.split("\n")

        for line in lines:
            line_clean = line.strip()
            upper_line = line_clean.upper()

            if "TABLE OF CONTENTS" in upper_line:
                current_section = "TABLE OF CONTENTS"
                structured_data[current_section] = ""
                inside_toc = True
                continue

            if inside_toc and "LIST OF FIGURES" in upper_line:
                inside_toc = False
                current_section = "LIST OF FIGURES"
                structured_data[current_section] = ""
                continue

            if not inside_toc and re.match(r"^CHAPTER\s+\d+\s*[:\-]?\s+[A-Z\s]+$", upper_line):
                current_section = line_clean
                structured_data[current_section] = ""
                continue

            if not inside_toc and re.match(r"^\d+\.\s+[A-Z\s]{3,}$", upper_line):
                current_section = line_clean
                structured_data[current_section] = ""
                continue

            if not inside_toc and any(keyword in upper_line for keyword in SECTION_PATTERNS):
                current_section = line_clean
                structured_data[current_section] = ""
                continue

            if re.fullmatch(r"[ivxIVX]+|\d+", line_clean):
                continue

            structured_data[current_section] += " " + line_clean

        for key in structured_data:
            structured_data[key] = structured_data[key].strip()

        # -----------------------------
        # SECTION MAPPING
        # -----------------------------
        sections = {
            "title": structured_data.get("FRONT PAGE", "")[:200],
            "abstract": find_section(structured_data, ["ABSTRACT"]),
            "literature": find_section(structured_data, ["LITERATURE", "REVIEW", "RELATED WORK"]),
            "proposed": find_section(structured_data, ["PROPOSED", "METHODOLOGY", "IMPLEMENTATION", "SYSTEM DESIGN"]),
            "figures": find_section(structured_data, ["LIST OF FIGURES"])
        }

        if not sections["proposed"]:
            sections["proposed"] = " ".join(structured_data.values())[:2000]

        if not sections["literature"]:
            sections["literature"] = " ".join(structured_data.values())[:2000]

        # -----------------------------
        # IMAGE EXTRACTION
        # -----------------------------
        image_dir = "extracted_images"
        os.makedirs(image_dir, exist_ok=True)

        images_list = []

        for page_index in range(len(pdf)):
            page = pdf[page_index]
            images = page.get_images(full=True)

            for img_index, img in enumerate(images):
                try:
                    xref = img[0]
                    base_image = pdf.extract_image(xref)

                    image_name = f"page{page_index+1}_img{img_index+1}.{base_image['ext']}"
                    image_path = os.path.join(image_dir, image_name)

                    # ✅ Avoid duplicate saving
                    if not os.path.exists(image_path):
                        with open(image_path, "wb") as f:
                            f.write(base_image["image"])

                    # ✅ Avoid duplicate entries in list
                    if not any(img["image_path"] == image_path for img in images_list):
                        images_list.append({
                            "page": page_index + 1,
                            "image_path": image_path
                        })

                except Exception as e:
                    print(f"Image extraction failed on page {page_index+1}: {e}")
                    continue

        # -----------------------------
        # TABLE EXTRACTION
        # -----------------------------
        tables_list = []

        with pdfplumber.open(io.BytesIO(contents)) as pdf_plumber:
            for page_number, page in enumerate(pdf_plumber.pages):
                tables = page.extract_tables()

                for table_index, table in enumerate(tables):
                    tables_list.append({
                        "page": page_number + 1,
                        "table_index": table_index + 1,
                        "data": table
                    })

        # -----------------------------
        # FINAL RETURN (ONLY ONCE)
        # -----------------------------
        return {
            "sections": sections,
            "structured_text": structured_data,
            "images": images_list,
            "tables": tables_list,
            "figure_captions": figure_captions
        }

    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }