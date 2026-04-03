
import requests

API_KEY ="gtrVb1OF6uC7LYZUJoniIiO08JUuF89v"



def llm(prompt):
    url = "https://api.mistral.ai/v1/chat/completions"

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }

    data = {
    "model": "mistral-small",
    "messages": [{"role": "user", "content": prompt}],
    "temperature": 0.3,
    "max_tokens": 4000,
    "response_format": {"type": "json_object"}
}

    response = requests.post(url, headers=headers, json=data)

    # 🔥 DEBUG SAFE
    if response.status_code != 200:
        return f"Error: {response.text}"

    return response.json()["choices"][0]["message"]["content"]

def generate_full_patent(title, abstract, proposed, literature, figures):

   return llm(f"""
You are a patent drafting expert.

STRICT INSTRUCTIONS:
- Return ONLY valid JSON
- No extra text
- No markdown
- Ensure JSON is complete and properly closed

CRITICAL MAPPING RULES (STRICT):
- Background MUST be derived ONLY from Literature
- Detailed Description MUST be derived ONLY from Methodology
- Summary of the invention MUST be 2-3 paragraphs 
- Claims MUST be derived ONLY from Methodology
- Brief Description of Drawings MUST be derived ONLY from Figures
- Drawings MUST list ALL figures clearly

IMPORTANT FORMAT RULES (VERY STRICT):

1. Background MUST be STRUCTURED JSON:
   {{
     "prior_art": "",
     "problems_in_existing_systems": "",
     "limitations": "",
     "advantages":""
   }}

2. Field of Invention MUST be:
   - 1–2 lines
   - start with: "The present invention relates to..."

3. Brief Description of Drawings:
   - SINGLE paragraph
   - clean grouped explanation
   - NO bullet points
   - NO messy long explanations
4. Drawings:

- MUST be returned as a JSON ARRAY
- each figure as separate item
- format: "Figure X.X: description"

Example:
"drawings": [
  "Figure 3.1: ...",
  "Figure 4.1: ..."
]

5. Detailed Description:
   - ONLY from methodology
   - MUST include:
     • system architecture
     • components
     • working steps
     • communication flow
   - paragraph format only
   - DO NOT use word "claim"

6. Claims:

- Format MUST be EXACTLY like below:
CLAIMS
We claim:
1. A system for [title], comprising:
   a) component 1
   b) component 2
   c) component 3

2. The system of claim 1, wherein ...
3. The system of claim 1, wherein ...
4. The system of claim 1, wherein ...

- Use numbering: 1, 2, 3...
- Use sub-points: a), b), c)
- DO NOT generate "independent_system_claim", "independent_method_claim"
- Return as SINGLE STRING

7. Abstract:
- MUST reuse given Abstract input
- Only refine grammar
- Keep meaning SAME
- 150 words

8. Summary of the Invention (VERY STRICT):

- MUST be a SINGLE continuous paragraph string
- MUST contain content equivalent to 2–3 paragraphs
- DO NOT use "\n", "\n\n", or line breaks
- Maintain logical paragraph flow using sentences only
- Add a small indentation space between conceptual paragraphs if needed
- Entire summary MUST be in one single line string

FINAL OUTPUT FORMAT:

{{
  "title": "",
  "field_of_invention": "",
  "background_of_invention": {{
    "prior_art": "",
    "problems_in_existing_systems": "",
    "limitations": ""
  }},
  "objectives_of_invention": "",
  "summary_of_invention": "",
  "brief_description_of_drawings": "",
  "detailed_description_of_invention": "",
  "claims": "",
  "abstract": "",
  "Drawings": ""
}}

INPUT:
Title: {title}
Abstract: {abstract}
Methodology: {proposed}
Literature: {literature}
Figures: {figures}
""")

