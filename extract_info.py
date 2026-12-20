import os
import re

base_dir = r"c:\projects\papers\zenodo\physics\volumetric-superfluid-dynamics-v0.1"

# Ordered list of directories to process
dirs = [
    ("VSV", "vsv_foundations_extended.tex"),
    ("M00", None),
    ("M01", "M01_exclusion_floor.tex"),
    ("M02", "M02_dimensional_screening.tex"),
    ("M03", "M03_kepler_void_fraction.tex"),
    ("M04", "M04_diophantine-vortex-nonresonance.tex"),
    ("M05", "M05_hollow_core_spectral.tex"),
    ("M06", "M06_pressure_interaction_law.tex"),
    ("M07", "M07_regularized_pressure_potential.tex"),
    ("M08", "M08_polytropic_perihelion.tex"),
    ("M09", "M09_transverse_maxwell_recovery.tex"),
    ("M10", "M10_acoustic_metric_lensing.tex"),
    ("M11", "M11_gravitational_memory.tex"),
    ("M12", "LIGHT.tex"),
    ("M13", "M13_emergent_quantization.tex")
]

def extract_info(filepath):
    if not os.path.exists(filepath):
        return "File not found.", "No content."
        
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    # Extract title
    title_match = re.search(r'\\title\{([^}]+)\}', content)
    title = title_match.group(1).strip() if title_match else "No Title Found"

    # Extract abstract
    abstract_match = re.search(r'\\begin\{abstract\}(.*?)\\end\{abstract\}', content, re.DOTALL)
    abstract = abstract_match.group(1).strip() if abstract_match else "No Abstract Found"
    
    # Try alternate abstract format if none found
    if abstract == "No Abstract Found":
        # Sometimes there's no begin{abstract} block but just plain text after title/author before sections?
        # Or maybe it's just not there. Let's just return what we have.
        pass

    # Clean up latex formatting a bit for markdown
    title = re.sub(r'\\vspace\{[^}]+\}', '', title)
    title = re.sub(r'\\Large', '', title)
    title = re.sub(r'\\textbf\{([^}]+)\}', r'**\1**', title)
    title = title.replace('\n', ' ').strip()
    
    abstract = abstract.replace('\n', ' ')
    abstract = re.sub(r'\s+', ' ', abstract)

    return title, abstract

new_content = []

for d, filename in dirs:
    new_content.append(f"## {d}")
    if filename is None:
        new_content.append("**Title**: Folder pending / empty\n")
        new_content.append("**Content**: No paper available yet.\n")
    else:
        filepath = os.path.join(base_dir, d, filename)
        title, abstract = extract_info(filepath)
        new_content.append(f"**Title**: {title}\n")
        new_content.append(f"**Content**: {abstract}\n")

output_file = os.path.join(base_dir, "index.md")
with open(output_file, 'w', encoding='utf-8') as f:
    f.write("\n".join(new_content))

print("index.md updated successfully")
