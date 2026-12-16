import os
import sys
import docx
import pptx

def inspect_report():
    print("=== INSPECTING REPORT DOCX ===")
    doc = docx.Document("docs/GeneCopilot_AI_Research_Report.docx")
    print(f"Total paragraphs: {len(doc.paragraphs)}")
    print(f"Total tables: {len(doc.tables)}")
    
    # Check tables
    for t_idx, table in enumerate(doc.tables):
        print(f"\n--- Table {t_idx+1} ({len(table.rows)} rows, {len(table.columns)} cols) ---")
        for r_idx, row in enumerate(table.rows[:3]):
            row_txt = [c.text.replace("\n", " ").strip() for c in row.cells]
            print(f"  Row {r_idx}: {row_txt[:4]}")

    # Check references
    print("\n--- REFERENCES IN REPORT ---")
    in_refs = False
    ref_list = []
    for p in doc.paragraphs:
        if "18. References" in p.text:
            in_refs = True
            continue
        if in_refs:
            if p.text.strip():
                ref_list.append(p.text.strip())
    print(f"Found {len(ref_list)} references:")
    for idx, r in enumerate(ref_list):
        print(f"  [{idx+1}] {r[:100]}...")
    return ref_list

def inspect_slides():
    print("\n=== INSPECTING DEFENSE PPTX ===")
    prs = pptx.Presentation("docs/GeneCopilot_AI_Project_Defense.pptx")
    print(f"Total slides: {len(prs.slides)}")
    for s_idx, slide in enumerate(prs.slides):
        print(f"\n--- Slide {s_idx+1} ---")
        texts = []
        for shape in slide.shapes:
            if shape.has_text_frame:
                for p in shape.text_frame.paragraphs:
                    if p.text.strip():
                        texts.append(p.text.strip())
        print(f"  Title/Header: {texts[0] if texts else 'No text'}")
        for t in texts[1:4]:
            print(f"    - {t[:80]}")

if __name__ == "__main__":
    refs = inspect_report()
    inspect_slides()
