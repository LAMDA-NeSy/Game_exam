"""Render a PTCG observation sequence into a self-contained HTML board with card images.

Kept inside the benchmark so the sim can emit it directly; the card image mapping is
loaded from card_images.json (zjunet/PTCG-Bench's cache, TCGDEX image URLs).
"""
import html
import json
from pathlib import Path

CSS = """
body{font-family:system-ui,sans-serif;background:#1e293b;color:#e2e8f0;margin:0;padding:16px}
.board{max-width:1000px;margin:0 auto}
h1{font-size:20px;margin:4px 0} .meta{color:#94a3b8;font-size:13px;margin-bottom:12px}
.controls{position:sticky;top:0;background:#0f172a;border:1px solid #334155;border-radius:8px;padding:10px 14px;display:flex;align-items:center;gap:12px;z-index:10;margin-bottom:12px}
.controls button{background:#334155;color:#e2e8f0;border:none;border-radius:6px;padding:6px 12px;font-size:15px;cursor:pointer;min-width:40px}
.controls button:hover{background:#475569}
.controls #counter{font-size:13px;color:#94a3b8;min-width:80px;text-align:center}
.controls input[type=range]{flex:1;accent-color:#38bdf8}
.controls label{font-size:12px;color:#94a3b8}
.frame{display:none} .frame.active{display:block}
.side{margin:14px 0} .side h2{font-size:14px;border-left:4px solid #38bdf8;padding-left:8px;margin:0 0 6px}
.zone{display:flex;flex-wrap:wrap;gap:8px;margin:6px 0}
.card{width:120px;background:#0f172a;border:1px solid #334155;border-radius:8px;padding:4px;text-align:center}
.card img{width:110px;height:150px;object-fit:contain;border-radius:4px;background:#fff}
.card .nm{font-size:11px;font-weight:600;margin-top:2px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.card .sub{font-size:10px;color:#94a3b8}
.nocard{width:120px;height:150px;border:1px dashed #475569;border-radius:8px;display:flex;align-items:center;justify-content:center;font-size:11px;color:#64748b;text-align:center;padding:4px;box-sizing:border-box}
.hp{font-size:11px;color:#fca5a5} .energy{font-size:10px;color:#fde68a}
.e{display:inline-block;font-size:9px;color:#0f172a;padding:1px 5px;border-radius:3px;margin:0 1px;font-weight:600}
.events{background:#0f172a;border:1px solid #334155;border-radius:8px;padding:8px 12px;margin:10px 0;font-size:13px}
.events div{margin:2px 0} .summary{color:#94a3b8;font-size:12px;margin:2px 0}
"""

JS = """
const frames = [...document.querySelectorAll('.frame')];
const slider = document.getElementById('slider');
const counter = document.getElementById('counter');
const playBtn = document.getElementById('play');
let cur = 0, playing = false, timer = null;
function speed() { return parseInt(document.getElementById('speed').value, 10); }
function show(i) {
  cur = Math.max(0, Math.min(frames.length - 1, i));
  frames.forEach((f, j) => f.classList.toggle('active', j === cur));
  slider.value = cur; counter.textContent = (cur + 1) + ' / ' + frames.length;
  playBtn.textContent = playing ? '\\u23F8' : '\\u25B6';
}
function playPause() {
  playing = !playing;
  if (playing) { timer = setInterval(() => { if (cur >= frames.length - 1) { playing = false; clearInterval(timer); show(cur); } else show(cur + 1); }, speed()); }
  else clearInterval(timer);
  show(cur);
}
document.getElementById('prev').onclick = () => { playing = false; clearInterval(timer); show(cur - 1); };
document.getElementById('next').onclick = () => { playing = false; clearInterval(timer); show(cur + 1); };
playBtn.onclick = playPause;
slider.oninput = () => { playing = false; clearInterval(timer); show(parseInt(slider.value, 10)); };
show(0);
"""


def load_images(cache_path):
    cache = json.loads(Path(cache_path).read_text(encoding="utf-8"))
    name_to_img = {}
    for card in cache.values():
        name, img = card.get("name"), card.get("img")
        if name and img:
            name_to_img[name] = img
    return name_to_img


ENERGY_COLORS = {
    "fire": "#f97316", "water": "#38bdf8", "grass": "#22c55e", "lightning": "#eab308",
    "psychic": "#a855f7", "fighting": "#b45309", "darkness": "#334155", "metal": "#94a3b8",
    "colorless": "#cbd5e1", "rainbow": "#f472b6",
}


def energy_badges(energy):
    badges = []
    for e in energy:
        c = ENERGY_COLORS.get(e.lower(), "#64748b")
        badges.append(f'<span class="e" style="background:{c}">{html.escape(e)}</span>')
    return "".join(badges)


def card_html(card, images):
    if not isinstance(card, dict):
        return '<div class="nocard">hidden</div>'
    name = card.get("name", "?")
    img = images.get(name)
    hp = card.get("hp")
    energy = card.get("energy") or []
    tool = ",".join(card.get("tool") or [])
    if img:
        body = f'<img src="{html.escape(img)}" alt="{html.escape(name)}">'
    else:
        body = f'<div class="nocard">{html.escape(name)}</div>'
    sub = []
    if hp is not None:
        sub.append(f'<span class="hp">HP {hp}</span>')
    if energy:
        sub.append(energy_badges(energy))
    if tool:
        sub.append(f'<span class="energy">T:{html.escape(tool)}</span>')
    attach = [a for a in (card.get("attachment") or []) if a != name]
    if attach:
        sub.append(f'<span class="energy">+{html.escape(",".join(attach))}</span>')
    return (f'<div class="card">{body}<div class="nm">{html.escape(name)}</div>'
            f'<div class="sub">{" ".join(sub)}</div></div>')


def side_html(label, side, images):
    out = [f'<div class="side"><h2>{label} · {html.escape(str(side.get("id", "?"))).upper()}</h2>']
    out.append(f'<div class="summary">Prize {side.get("prize_count", 0)} · Hand {side.get("hand_count", 0)} · '
               f'Deck {side.get("deck_count", 0)} · Discard {len(side.get("discard") or [])}</div>')
    out.append('<div class="zone">')
    for card in (side.get("active") or []) + (side.get("bench") or []):
        out.append(card_html(card, images))
    out.append("</div></div>")
    return "\n".join(out)


def obs_html(obs, images):
    parts = [f'<h1>PTCG 对局 · Turn {obs.get("turn_number")} · Decision {obs.get("timestep")}</h1>']
    events = obs.get("auto_events") or []
    if events:
        parts.append('<div class="events">' + "\n".join(
            f"<div>{html.escape(str(e))}</div>" for e in events[-6:]) + "</div>")
    parts.append(side_html("OPPONENT", obs.get("opponent", {}), images))
    if obs.get("stadium"):
        parts.append('<div class="summary">STADIUM: ' +
                     html.escape(", ".join(c.get("name", "?") for c in obs["stadium"])) + "</div>")
    parts.append(side_html("YOU", obs.get("self", {}), images))
    hand = (obs.get("self", {}) or {}).get("hand") or []
    parts.append('<div class="side"><h2>YOUR HAND</h2><div class="zone">')
    parts += [card_html(c, images) for c in hand]
    parts.append("</div></div>")
    return "\n".join(parts)


def render(observations, cache_path):
    images = load_images(cache_path)
    frames = []
    for i, obs in enumerate(observations):
        frames.append(f"<div class='frame' id='frame-{i}'>{obs_html(obs, images)}</div>")
    controls = (
        "<div class='controls'>"
        "<button id='prev'>&#9664;</button>"
        "<button id='play'>&#9654;</button>"
        "<button id='next'>&#9654;</button>"
        "<span id='counter'></span>"
        "<input type='range' id='slider' min='0' max='{max_i}' value='0'>"
        "<label>speed <select id='speed'>"
        "<option value='1200'>slow</option><option value='700' selected>normal</option>"
        "<option value='350'>fast</option></select></label>"
        "</div>"
    ).format(max_i=len(frames) - 1)
    return ("<!doctype html><meta charset='utf-8'><title>PTCG 观战</title>"
            f"<style>{CSS}</style><div class='board'>{controls}"
            + "\n".join(frames) + f"</div><script>{JS}</script>")
