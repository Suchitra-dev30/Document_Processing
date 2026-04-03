from app.services.patent_generator import generate_full_patent
from app.services.docx_generator import generate_patent_docx
import json
import re
def extract_json(text):
    match = re.search(r"\{.*\}", text, re.DOTALL)
    return match.group(0) if match else text


def fix_json(text):
    # remove trailing junk
    text = text.strip()
    # fix unclosed braces
    open_braces = text.count("{")
    close_braces = text.count("}")
    if close_braces < open_braces:
        text += "}" * (open_braces - close_braces)

    return text

def build_patent(extracted):

    try:
        sections = extracted.get("sections", {})
        structured_text = extracted.get("structured_text", {})
        images = extracted.get("images", [])
        figure_captions = extracted.get("figure_captions", [])

        # 🔥 NEW: map figures
        mapped_figures = map_figures(images, figure_captions)

        title = sections.get("title", "")
        abstract = sections.get("abstract", "")
        proposed = sections.get("proposed", "")
        literature = sections.get("literature", "")
        figures = sections.get("figures", "")

        if not proposed:
            proposed = " ".join([str(v) for v in structured_text.values() if v])

        if not literature:
            literature = " ".join([str(v) for v in structured_text.values() if v])

        # 🤖 LLM
        llm_output = generate_full_patent(
            title, abstract, proposed, literature, figures
        )

        patent_json = json.loads(llm_output)

        # 📄 DOCX (UPDATED)
        docx_path = generate_patent_docx(
            data=patent_json,
            front_text=structured_text.get("FRONT PAGE", ""),
            figures=mapped_figures   # 🔥 PASS MAPPED FIGURES
        )

        return {
            "generated_patent": patent_json,
            "docx_file": docx_path
        }

    except Exception as e:
        return {"error": str(e)}

def map_figures(images, captions):
    """
    Maps figure captions to images using page + order logic
    """

    mapped_figures = []

    images_by_page = {}
    for img in images:
        images_by_page.setdefault(img["page"], []).append(img)

    captions_by_page = {}
    for cap in captions:
        captions_by_page.setdefault(cap["page"], []).append(cap)

    for page in captions_by_page:
        # ✅ Sort to align order better
        page_captions = sorted(captions_by_page.get(page, []), key=lambda x: x["caption"])
        page_images = sorted(images_by_page.get(page, []), key=lambda x: x["image_path"])

        for i, caption in enumerate(page_captions):
            if i < len(page_images):
                mapped_figures.append({
                    "caption": caption["caption"],
                    "image_path": page_images[i]["image_path"],
                    "page": page
                })
            else:
                mapped_figures.append({
                    "caption": caption["caption"],
                    "image_path": None,
                    "page": page
                })

    return mapped_figures