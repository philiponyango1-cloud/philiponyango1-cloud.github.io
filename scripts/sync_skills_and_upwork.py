import os
import re
import requests

README_PATH = "README.md"
OUT_DIR = "upwork_portfolio_pack"
IMG_DIR = os.path.join(OUT_DIR, "images")
os.makedirs(IMG_DIR, exist_ok=True)

CATEGORY_MAP = {
    "Languages & Data Wrangling": {"python", "r", "sql", "pandas", "numpy", "excel", "openpyxl"},
    "Statistical Modeling & ML": {"statsmodels", "scipy", "scikit-learn", "regression", "clustering", "k-means", "nlp"},
    "Data Visualization & BI": {"matplotlib", "seaborn", "tableau", "power bi", "plotly", "ggplot2"},
    "Survey Engineering & Automation": {"kobotoolbox", "xlsform", "odk", "github actions", "github pages", "git", "html", "css"},
}

with open(README_PATH, "r", encoding="utf-8") as f:
    content = f.read()

sections = re.split(r"(?=^### )", content, flags=re.MULTILINE)

all_skills = []
seen_lower = set()
upwork_entries = [
    "# Upwork Portfolio Alignment Pack\n",
    "Copy each project below into **Upwork Profile -> Portfolio -> Add Project**.\n\n---\n",
]

project_count = 0
for sec in sections:
    if not sec.startswith("### "):
        continue
    project_count += 1

    lines = [line.strip() for line in sec.strip().splitlines() if line.strip()]
    raw_title = re.sub(r"^###\s*\d+\.\s*", "", lines[0])

    # Collect tech-stack badges from this project
    project_skills = re.findall(r"`([^`]+)`", sec)
    for sk in project_skills:
        sk_clean = sk.strip()
        if not sk_clean.isdigit() and len(sk_clean) > 1 and sk_clean.lower() not in seen_lower:
            seen_lower.add(sk_clean.lower())
            all_skills.append(sk_clean)

    skills_str = ", ".join(project_skills) if project_skills else "Python, Data Analysis, Statistical Modeling"

    desc_lines = []
    for line in lines[1:]:
        if line.startswith("`") or line.startswith("<") or line.startswith("![") or line == "---":
            continue
        if any(k in line for k in ("View GitHub", "View Interactive", "View Repository", "Inspect Cleaned")):
            continue
        desc_lines.append(line.replace("**", ""))

    description = "\n".join(desc_lines).strip()
    links = re.findall(r"\[([^\]]+)\]\((https?://[^\)]+)\)", sec)
    link_block = "\n".join([f"- {label.replace(' ->', '').replace(' \u2192', '')}: {url}" for label, url in links])

    # Extract up to 4 image URLs from 2-column HTML tables or Markdown
    img_urls = re.findall(r'src="(https?://[^"]+)"', sec)
    if not img_urls:
        img_urls = re.findall(r"!\[[^\]]*\]\((https?://[^\)]+)\)", sec)

    saved_imgs = []
    for idx, img_url in enumerate(img_urls[:4], start=1):
        ext = os.path.splitext(img_url)[1] or ".png"
        img_name = f"project_{project_count:02d}_fig_{idx}{ext}"
        img_path = os.path.join(IMG_DIR, img_name)
        try:
            r = requests.get(img_url, timeout=15)
            if r.status_code == 200:
                with open(img_path, "wb") as img_f:
                    img_f.write(r.content)
                saved_imgs.append(img_name)
        except Exception:
            pass

    upwork_entries.append(f"""## Upwork Portfolio Project #{project_count}

* **Project Title (70-char max):** `{raw_title[:70]}`
* **Skills & Deliverables:** `{skills_str}`
* **Chart Files to Attach (`upwork_portfolio_pack/images/`):** `{', '.join(saved_imgs) if saved_imgs else 'Upload chart from repo'}`

**Client-Ready Description (Paste into Upwork):**
```text
{description}

Live Code & Interactive Deliverables:
{link_block}
```

---
""")

# Categorize all unique skills automatically
grouped = {cat: [] for cat in CATEGORY_MAP}
grouped["Additional Domain & Analytical Tools"] = []

for sk in all_skills:
    placed = False
    for cat, keywords in CATEGORY_MAP.items():
        if any(kw in sk.lower() for kw in keywords):
            grouped[cat].append(f"`{sk}`")
            placed = True
            break
    if not placed:
        grouped["Additional Domain & Analytical Tools"].append(f"`{sk}`")

skills_md_lines = ["<!-- AUTO-SKILLS-START -->"]
for cat, items in grouped.items():
    if items:
        skills_md_lines.append(f"* **{cat}:** {' '.join(items)}")
skills_md_lines.append("<!-- AUTO-SKILLS-END -->")
skills_block = "\n".join(skills_md_lines)

if "<!-- AUTO-SKILLS-START -->" in content and "<!-- AUTO-SKILLS-END -->" in content:
    content = re.sub(
        r"<!-- AUTO-SKILLS-START -->.*?<!-- AUTO-SKILLS-END -->",
        skills_block,
        content,
        flags=re.DOTALL,
    )
    with open(README_PATH, "w", encoding="utf-8") as f:
        f.write(content)

# Write Upwork master skills list at the top of UPWORK_READY.md
upwork_entries.insert(
    2,
    f"### Master Upwork Profile Skills Tags ({len(all_skills)} Auto-Synced Tools)\n`{', '.join(all_skills)}`\n\n---\n",
)
with open(os.path.join(OUT_DIR, "UPWORK_READY.md"), "w", encoding="utf-8") as f:
    f.write("\n".join(upwork_entries))

print(f"Synced {len(all_skills)} unique skills across {project_count} projects.")
