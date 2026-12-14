CAPTION_STYLES = {
    "CapCut Yellow": "FontName=Arial Black,FontSize=22,PrimaryColour=&H0000FFFF,OutlineColour=&H00000000,BorderStyle=1,Outline=2,Shadow=1,Alignment=2,MarginV=45",
    "Classic White": "FontName=Arial Black,FontSize=22,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BorderStyle=1,Outline=2,Shadow=1,Alignment=2,MarginV=45",
    "Neon Green": "FontName=Arial Black,FontSize=22,PrimaryColour=&H0039FF14,OutlineColour=&H00000000,BorderStyle=1,Outline=2,Shadow=1,Alignment=2,MarginV=45",
    "Cyber Cyan": "FontName=Arial Black,FontSize=22,PrimaryColour=&H00FFFF00,OutlineColour=&H00000000,BorderStyle=1,Outline=2,Shadow=1,Alignment=2,MarginV=45",
    "Hot Pink": "FontName=Arial Black,FontSize=22,PrimaryColour=&H00B469FF,OutlineColour=&H00000000,BorderStyle=1,Outline=2,Shadow=1,Alignment=2,MarginV=45",
    "Boxed Subtitle": "FontName=Arial Black,FontSize=20,PrimaryColour=&H00FFFFFF,BackColour=&H80000000,BorderStyle=3,Outline=1,Shadow=0,Alignment=2,MarginV=45",
}

def get_style(name):
    return CAPTION_STYLES.get(name, CAPTION_STYLES["CapCut Yellow"])
