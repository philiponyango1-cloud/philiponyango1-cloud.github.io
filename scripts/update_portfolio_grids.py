import os
import re
import requests

USERNAME = "philiponyango1-cloud"
README_PATH = "README.md"
IMG_EXTS = (".png", ".jpg", ".jpeg", ".webp",".gif")
PRIORITY_DIRS = ("figures", "reports", "images", "charts", "assets", "plots")

API_HOST = "https://" + "api." + "github.com"
RAW_HOST = "https://" + "raw." + "githubusercontent.com"

headers = {"Accept": "application/vnd.github.v3+json"}
token = os.getenv("GITHUB_TOKEN")
if token:
    headers["Authorization"] = f"token {token}"

def get_project_images(repo_name):
    for branch in ("main", "master"):
        api_url = f"{API_HOST}/repos/{USERNAME}/{repo_name}/git/trees/{branch}?recursive=1"
        resp = requests.get(api_url, headers=headers, timeout=15)
        if resp.status_code == 200:
            tree = resp.json().get("tree", [])
            imgs = [
                item["path"]
                for item in tree
                if item["type"] == "blob"
                and item["path"].lower().endswith(IMG_EXTS)
                and "logo" not in item["path"].lower()
                and "icon" not in item["path"].lower()
            ]
            imgs.sort(
                key=lambda p: (
                    0 if any(d in p.lower() for d in PRIORITY_DIRS) else 1,
                    p.lower(),
                )
            )
            return branch, imgs[:2]
    return "main", []

def build_table(repo_name, branch, img_paths):
    width = "50%" if len(img_paths) == 2 else "80%"
    cells = []
    for idx, path in enumerate(img_paths, start=1):
        raw_url = f"{RAW_HOST}/{USERNAME}/{repo_name}/{branch}/{path}"
        clean_title = (
            os.path.splitext(os.path.basename(path))[0]
            .replace("_", " ")
            .replace("-", " ")
            .lstrip("0123456789 ")
            .title()
        )
        cells.append(
            f'    <td width="{width}" align="center" valign="top">\n'
            f'      <img src="{raw_url}" alt="{clean_title}" width="100%">\n'
            f'      <br><sub><b>Figure {idx}:</b> {clean_title}</sub>\n'
            f'    </td>'
        )
    return (
        "<!-- AUTO-GRID-START -->\n"
        "<table>\n  <tr>\n" + "\n".join(cells) + "\n  </tr>\n</table>\n"
        "<!-- AUTO-GRID-END -->"
    )

with open(README_PATH, "r", encoding="utf-8") as f:
    content = f.read()

sections = re.split(r"(?=^### )", content, flags=re.MULTILINE)
updated_sections = []

for sec in sections:
    if not sec.startswith("### "):
        updated_sections.append(sec)
        continue

    sec_clean = re.sub(
        r"<!-- AUTO-GRID-START -->.*?<!-- AUTO-GRID-END -->\n?",
        "",
        sec,
        flags=re.DOTALL,
    )
    sec_clean = re.sub(r"<table>.*?</table>\n?", "", sec_clean, flags=re.DOTALL)
    sec_clean = re.sub(r"^!\[.*?\]\(.*?\)\n?", "", sec_clean, flags=re.MULTILINE)

    repo_match = re.search(rf"{USERNAME}/([a-zA-Z0-9._-]+)", sec_clean)
    if repo_match:
        repo_name = repo_match.group(1)
        branch, imgs = get_project_images(repo_name)
        print(f"Repo: {repo_name} -> found {len(imgs)} image(s): {imgs}")
        if imgs:
            grid_html = build_table(repo_name, branch, imgs)
            if "\n---" in sec_clean:
                sec_clean = sec_clean.replace("\n---", f"\n\n{grid_html}\n\n---", 1)
            else:
                sec_clean = sec_clean.rstrip() + f"\n\n{grid_html}\n\n"

    updated_sections.append(sec_clean)

with open(README_PATH, "w", encoding="utf-8") as f:
    f.write("".join(updated_sections))

print("Successfully formatted all project image grids in README.md.")
