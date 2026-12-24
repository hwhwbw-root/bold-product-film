import argparse, base64, html, json, pathlib, subprocess, tempfile

PAGE = """<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>__TITLE__</title><style>
*{box-sizing:border-box}body{margin:0;background:#faf7f2;color:#1c1a17;font:17px/1.45 "Hanken Grotesk",system-ui,sans-serif}main{max-width:900px;margin:auto;padding:24px 16px 40px}
h1{font-size:30px;margin:0 0 4px}p{margin:0 0 16px;color:#5f5a52}video{width:100%;display:block;background:#1c1a17;border-radius:8px}video.audio{height:64px}
#o{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:10px;margin:16px 0}button{font:inherit;text-align:left;padding:12px 14px;border:2px solid #d9d2c7;border-radius:8px;background:#fff;color:inherit;cursor:pointer}
button b{display:block}button small{color:#5f5a52}button[aria-pressed=true]{border-color:#b4441f;background:#ffe4d7}button:focus-visible,textarea:focus-visible{outline:3px solid #b4441f;outline-offset:2px}
textarea{width:100%;min-height:70px;font:inherit;padding:10px;border:2px solid #d9d2c7;border-radius:8px}#c{background:#b4441f;color:#fff;border-color:#b4441f;margin-top:10px}label{font-weight:600}
</style></head><body><main><h1>__TITLE__</h1><p>Same scenes, same loudness. Tap one to switch while it plays.</p><video id="v" controls playsinline class="__KIND__"></video><div id="o"></div>
<label for="n">Notes (optional)</label><textarea id="n" placeholder="Like: start of 2, end of 1"></textarea><button id="c">Copy my pick</button></main><script>
const T=__DATA__,v=document.getElementById("v"),o=document.getElementById("o"),n=document.getElementById("n"),c=document.getElementById("c");let k;
function pick(x,play){const t=v.currentTime||0;k=x;v.src=T[x].src;v.addEventListener("loadedmetadata",()=>{v.currentTime=t>=v.duration-.3?0:t;if(play)v.play()},{once:true});[...o.children].forEach((b,i)=>b.setAttribute("aria-pressed",i===x))}
T.forEach((q,i)=>{const b=document.createElement("button"),h=document.createElement("b"),s=document.createElement("small");h.textContent=(i+1)+". "+q.name;s.textContent=q.like;b.append(h,s);b.onclick=()=>pick(i,true);o.append(b)});
c.onclick=async()=>{const t="Music pick: "+(k+1)+". "+T[k].name+(n.value?". Notes: "+n.value:"");try{await navigator.clipboard.writeText(t)}catch{n.value=t;n.select();document.execCommand("copy")}c.textContent="Copied. Paste it in the chat"};pick(0,false)
</script></body></html>"""


def page(tunes, out, title="Which tune fits?", video=None):
    data = []
    with tempfile.TemporaryDirectory() as d:
        for i, (wav, name, like, *own) in enumerate(tunes):
            show = own[0] if own else video
            f = pathlib.Path(d) / f"{i}.mp4"
            picture = ["-i", str(show), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-shortest"] if show else []
            order = ["-i", str(wav)]
            cmd = ["ffmpeg", "-v", "error", "-y"] + (picture[:2] + order + picture[2:] if show else order)
            subprocess.run(cmd + ["-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(f)], check=True)
            data.append(dict(name=name, like=like, src="data:video/mp4;base64," + base64.b64encode(f.read_bytes()).decode()))
    text = PAGE.replace("__TITLE__", html.escape(title)).replace("__KIND__", "" if video else "audio").replace("__DATA__", json.dumps(data).replace("</", "<\\/"))
    pathlib.Path(out).write_text(text, encoding="utf-8")
    print("saved", out, round(len(text) / 1e6, 1), "MB")


if __name__ == "__main__":
    a = argparse.ArgumentParser(description="Tap-to-compare page")
    a.add_argument("tunes", nargs="+", help='each as "file.wav|Name|What it is like"')
    a.add_argument("--video", help="short silent clip to play under every tune")
    a.add_argument("--title", default="Which tune fits?")
    a.add_argument("--out", default="tunes.html")
    o = a.parse_args()
    page([t.split("|") for t in o.tunes], o.out, o.title, o.video)
