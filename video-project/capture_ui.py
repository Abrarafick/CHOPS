import io, os, subprocess

src = r"c:\Users\HP\Desktop\bracc\Chops-Full-Working-App-Simulator.html"
s = io.open(src, encoding="utf-8").read().replace('src="assets/', 'src="file:///C:/Users/HP/Desktop/bracc/assets/')
out = r"c:\Users\HP\Desktop\bracc\video-project\ui_screens"
os.makedirs(out, exist_ok=True)
chrome = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

for view in ["home", "scan", "crop", "weather", "officer"]:
    extra_css = "<style>body{padding:0!important;background:#102218!important}.editor,.simtop{display:none!important}.phone{box-shadow:none!important;margin:0!important}.view{transition:none!important}</style>"
    extra_js = f'go("{view}");clearTimeout(introTimer);'
    if view == "crop":
        extra_js += 'pickCrop("Potato");fillCrop();'
    html = s.replace("</head>", extra_css + "</head>").replace('go("intro");\n</script>', extra_js + '\n</script>')
    tp = os.path.join(out, f"tmp_{view}.html")
    io.open(tp, "w", encoding="utf-8").write(html)
    shot = os.path.join(out, f"ui_{view}.png")
    subprocess.run([chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--window-size=390,820", "--screenshot=" + shot, "file:///" + tp.replace("\\", "/")], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=40)
    os.remove(tp)
print("UI screens captured:", os.listdir(out))
