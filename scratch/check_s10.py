import pptx
prs = pptx.Presentation('docs/GeneCopilot_AI_Project_Defense.pptx')
slide10 = prs.slides[9]
for shape in slide10.shapes:
    if shape.has_text_frame:
        for p in shape.text_frame.paragraphs:
            print(p.text)
