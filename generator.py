# -*- coding: utf-8 -*-
"""
Market Island Generator - Generates standalone 3D Marketing Island website
"""
import os
import re
import json
import base64
import shutil

def save_base64_image(data_url, dest_folder, prefix="img"):
    """Saves a base64 data URL into dest_folder and returns relative path."""
    try:
        match = re.match(r'^data:image/(\w+);base64,(.+)$', data_url)
        if not match:
            return data_url
        ext = match.group(1).lower()
        if ext == 'jpeg':
            ext = 'jpg'
        b64_data = match.group(2)
        import hashlib
        h = hashlib.md5(b64_data.encode('utf-8')).hexdigest()[:10]
        filename = f"{prefix}_{h}.{ext}"
        filepath = os.path.join(dest_folder, filename)
        with open(filepath, "wb") as f:
            f.write(base64.b64decode(b64_data))
        return f"assets/{filename}"
    except Exception as e:
        print(f"Error saving base64 image: {e}")
        return data_url

def generate_site(config, output_dir):
    """
    Takes project configuration dict and outputs standalone production-ready website
    to output_dir.
    """
    os.makedirs(output_dir, exist_ok=True)
    assets_dir = os.path.join(output_dir, "assets")
    os.makedirs(assets_dir, exist_ok=True)

    # Process images (Brand avatar and item images)
    cfg = json.loads(json.dumps(config))  # Deep copy

    if cfg.get("brand", {}).get("avatar"):
        av = cfg["brand"]["avatar"]
        if av.startswith("data:image"):
            cfg["brand"]["avatar"] = save_base64_image(av, assets_dir, "avatar")
        elif os.path.isfile(av):
            ext = os.path.splitext(av)[1]
            dest_name = f"avatar{ext}"
            shutil.copy(av, os.path.join(assets_dir, dest_name))
            cfg["brand"]["avatar"] = f"assets/{dest_name}"

    for isl in cfg.get("islands", []):
        for item in isl.get("items", []):
            if item.get("image"):
                im = item["image"]
                if im.startswith("data:image"):
                    item["image"] = save_base64_image(im, assets_dir, f"item_{isl.get('id', 'isl')}")
                elif os.path.isfile(im):
                    ext = os.path.splitext(im)[1]
                    import hashlib
                    h = hashlib.md5(im.encode('utf-8')).hexdigest()[:8]
                    dest_name = f"img_{h}{ext}"
                    shutil.copy(im, os.path.join(assets_dir, dest_name))
                    item["image"] = f"assets/{dest_name}"

    # Save project.json for re-editing
    with open(os.path.join(output_dir, "project.json"), "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)

    # Generate index.html
    html = build_html(cfg)
    with open(os.path.join(output_dir, "index.html"), "w", encoding="utf-8") as f:
        f.write(html)

    return True

def build_html(cfg):
    brand = cfg.get("brand", {})
    brand_name = brand.get("name", "我的行銷島")
    brand_slogan = brand.get("slogan", "歡迎來到我們的微縮世界")
    brand_avatar = brand.get("avatar", "")
    project_title = cfg.get("projectTitle", brand_name)

    islands_json = json.dumps(cfg.get("islands", []), ensure_ascii=False)
    brand_json = json.dumps(brand, ensure_ascii=False)

    return f'''<!doctype html>
<html lang="zh-Hant-TW">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="description" content="{brand_name} - {brand_slogan}">
<meta name="author" content="{brand_name}">
<meta property="og:title" content="{project_title}">
<meta property="og:description" content="{brand_slogan}">
<title>{project_title}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Huninn&family=Noto+Sans+TC:wght@400;500;700&display=swap">
<style>
:root {{
  --paper:#f7f9f8; --card:#ffffff; --ink:#1c3130; --muted:#5c706e; --line:#dae3e1;
  --peach:#e37f2a; --peach-soft:#faeedb; --teal:#2a7082; --teal-soft:#dceef2; --gold:#c98b1b;
  --shadow:0 10px 30px rgba(20,40,40,.15);
  --f-display:"Huninn","Noto Sans TC",system-ui,sans-serif;
  --f-body:"Noto Sans TC","Microsoft JhengHei",system-ui,sans-serif;
}}
@media (prefers-color-scheme: dark) {{
  :root:not([data-theme="light"]) {{
    --paper:#101a1a; --card:#182626; --ink:#e2eded; --muted:#9ab1ae; --line:#283d3b;
    --peach:#e89b4f; --peach-soft:#382b1b; --teal:#62b5c7; --teal-soft:#173138; --gold:#e2aa45;
    --shadow:0 10px 30px rgba(0,0,0,.45); color-scheme:dark;
  }}
}}
html,body{{height:100%}}
*{{box-sizing:border-box}}
body{{
  margin:0;background:var(--paper);color:var(--ink);font-family:var(--f-body);font-size:15px;line-height:1.6;overflow:hidden;
  padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px));
}}
button{{font:inherit;color:inherit;cursor:pointer}}
#stage{{position:fixed;inset:0;background:#9dd3de}}
#stage canvas{{display:block;touch-action:none}}
.hud{{position:fixed;z-index:5;pointer-events:none}}
.hud>*{{pointer-events:auto}}

/* Brand Card */
.brand{{
  top:calc(14px + env(safe-area-inset-top,0px));left:max(14px,env(safe-area-inset-left,0px));
  background:var(--card);border-radius:18px;padding:14px 18px;box-shadow:var(--shadow);max-width:min(340px,calc(100vw - 28px));
  display:flex;align-items:center;gap:12px;
}}
.brand .avatar{{width:44px;height:44px;border-radius:50%;object-fit:cover;border:2px solid var(--peach);flex-shrink:0;background:var(--peach-soft)}}
.brand .title-wrap h1{{margin:0;font-size:20px;line-height:1.2;font-family:var(--f-display)}}
.brand .title-wrap p{{margin:2px 0 0;font-size:12.5px;color:var(--muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}

/* Tools */
.tools{{top:calc(12px + env(safe-area-inset-top,0px));right:max(12px,env(safe-area-inset-right,0px));display:flex;flex-direction:column;gap:8px}}
.tools button{{background:var(--card);border:0;border-radius:12px;padding:8px 12px;box-shadow:var(--shadow);font-size:13.5px;font-weight:700;display:flex;align-items:center;gap:6px}}
.tools button.on{{background:var(--peach);color:#fff}}

/* Time of day */
.tod{{top:calc(14px + env(safe-area-inset-top,0px));left:50%;transform:translateX(-50%);display:flex;gap:4px;background:var(--card);border-radius:999px;padding:3px;box-shadow:var(--shadow)}}
.tod button{{background:transparent;border:0;border-radius:999px;width:32px;height:32px;display:grid;place-items:center;color:var(--muted)}}
.tod button.on{{background:var(--peach);color:#fff}}
.tod svg{{width:16px;height:16px}}

/* Toast */
.toast{{
  left:50%;transform:translateX(-50%);top:calc(74px + env(safe-area-inset-top,0px));background:var(--ink);color:var(--paper);
  border-radius:12px;padding:10px 18px;box-shadow:var(--shadow);font-size:14px;max-width:min(460px,calc(100vw - 32px));text-align:center;
}}

/* Touch & Keyboard */
#joy{{left:max(18px,env(safe-area-inset-left,0px));bottom:calc(70px + env(safe-area-inset-bottom,0px));width:110px;height:110px;border-radius:50%;background:rgba(255,255,255,.6);box-shadow:var(--shadow);touch-action:none}}
#joy i{{position:absolute;left:35px;top:35px;width:40px;height:40px;border-radius:50%;background:var(--teal);opacity:.9}}
@media (hover:hover) and (pointer:fine){{#joy{{display:none}}}}
.keys{{left:max(14px,env(safe-area-inset-left,0px));bottom:calc(14px + env(safe-area-inset-bottom,0px));font-size:12px;color:var(--muted);background:var(--card);border-radius:10px;padding:4px 10px;box-shadow:var(--shadow)}}
@media (hover:none),(pointer:coarse){{.keys{{display:none}}}}

/* 3D Floating Labels */
#labels{{position:fixed;inset:0;pointer-events:none;z-index:3;overflow:hidden}}
.zl{{
  position:absolute;transform:translate(-50%,-100%);background:var(--card);color:var(--ink);border-radius:12px;padding:4px 10px;
  font-size:13px;font-weight:700;white-space:nowrap;box-shadow:0 3px 12px rgba(0,0,0,.16);pointer-events:auto;cursor:pointer;border:0;
  transition:transform .15s ease, opacity .25s ease;
}}
.zl:hover{{transform:translate(-50%,-108%) scale(1.04)}}
.zl.isl{{font-size:16px;padding:6px 14px;border-radius:14px;border:2px solid var(--peach);z-index:2}}
.zl.center-isl{{font-size:17px;padding:6px 16px;border-radius:14px;border:2.5px solid var(--gold);z-index:2}}
.zl.sub{{font-size:12.5px;padding:4px 10px 4px 5px;border-radius:999px;background:rgba(255,255,255,.94)}}
.zl.sub .no{{display:inline-grid;place-items:center;width:18px;height:18px;border-radius:50%;background:var(--peach);color:#fff;font-size:11px;font-weight:700;margin-right:5px;vertical-align:-2px}}
.zl.sub.link .no{{background:var(--teal)}}
.zl.sub.img .no{{background:var(--gold)}}
.zl.far{{opacity:0;pointer-events:none}}

/* Sheet / Modal */
.sheet{{
  position:fixed;z-index:10;left:50%;transform:translateX(-50%);bottom:0;width:100%;max-width:580px;background:var(--card);
  border-radius:24px 24px 0 0;box-shadow:0 -10px 40px rgba(0,0,0,.25);max-height:86vh;overflow-y:auto;padding:24px;
}}
@media (min-width:1000px){{
  .sheet{{width:min(680px,calc(100vw - 400px));border-radius:24px;bottom:24px;max-height:82vh}}
}}
.sheet .x{{position:absolute;top:16px;right:18px;width:34px;height:34px;border:0;border-radius:50%;background:var(--paper);font-size:20px;display:grid;place-items:center;color:var(--muted)}}
.eyebrow{{font-size:12px;font-weight:700;letter-spacing:1px;color:var(--peach);text-transform:uppercase;margin-bottom:4px}}
.sheet h2{{margin:2px 0 8px;font-size:24px;line-height:1.3;font-family:var(--f-display)}}
.sheet .sum{{font-size:15px;color:var(--muted);margin:0 0 16px;line-height:1.6}}
.sheet .row{{display:flex;gap:10px;margin-top:18px;flex-wrap:wrap}}
.btn{{display:inline-flex;align-items:center;justify-content:center;gap:6px;padding:9px 16px;border-radius:12px;font-weight:700;font-size:14px;border:1px solid var(--line);background:var(--paper);color:var(--ink);text-decoration:none}}
.btn.pri{{background:var(--peach);color:#fff;border-color:var(--peach)}}
.modal-img{{width:100%;max-height:360px;object-fit:contain;border-radius:14px;margin:12px 0;background:#000}}

/* Island Index */
.idx{{display:flex;flex-direction:column;gap:8px;margin:12px 0}}
.idx button{{display:flex;align-items:center;justify-content:space-between;padding:12px 16px;background:var(--paper);border:1px solid var(--line);border-radius:14px;text-align:left}}
.idx button b{{font-size:16px;color:var(--peach);margin-right:10px}}
.idx button span{{flex:1;font-weight:700}}
</style>
</head>
<body>

<div id="stage"></div>
<div id="labels"></div>

<!-- Brand Header -->
<div class="hud brand">
  {f'<img src="{brand_avatar}" alt="Logo" class="avatar">' if brand_avatar else '<div class="avatar" style="display:grid;place-items:center;font-size:20px">🏝️</div>'}
  <div class="title-wrap">
    <h1>{brand_name}</h1>
    <p>{brand_slogan}</p>
  </div>
</div>

<!-- Time of Day -->
<div class="hud tod" id="tod">
  <button data-t="dawn" title="清晨"><svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M3 14h14M6 14a4 4 0 0 1 8 0M10 4v3M4.5 8l1.6 1.4M15.5 8l-1.6 1.4"/></svg></button>
  <button data-t="day" class="on" title="白天"><svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6"><circle cx="10" cy="10" r="3.4"/><path d="M10 2.5v2M10 15.5v2M2.5 10h2M15.5 10h2M4.7 4.7l1.4 1.4M13.9 13.9l1.4 1.4"/></svg></button>
  <button data-t="dusk" title="黃昏"><svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M3 13h14M5 16h10M6 13a4 4 0 0 1 8 0M10 4v2.5"/></svg></button>
  <button data-t="night" title="晚上"><svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M14.5 12.5A6 6 0 0 1 7.5 5.5a6 6 0 1 0 7 7z"/></svg></button>
</div>

<!-- Tools -->
<div class="hud tools">
  <button id="bOverview"><span id="bOvLbl">沙盤</span></button>
  <button id="bIndex">島嶼導覽 ⚡</button>
</div>

<div class="hud toast" id="toast" hidden></div>
<div class="hud" id="joy"><i></i></div>
<div class="hud keys">WASD 移動 · 左鍵拖曳旋轉 · 點地面漫遊</div>
<section class="sheet" id="sheet" hidden></section>

<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script>
const ISLANDS_DATA = {islands_json};
const BRAND_DATA = {brand_json};

/* ==================== 3D ENGINE ==================== */
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x9dd3de);
scene.fog = new THREE.FogExp2(0x9dd3de, 0.007);

const cam = new THREE.PerspectiveCamera(45, innerWidth / innerHeight, 0.1, 800);
const renderer = new THREE.WebGLRenderer({{ antialias: true, powerPreference: "high-performance" }});
renderer.setSize(innerWidth, innerHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.getElementById("stage").appendChild(renderer.domElement);

const hemi = new THREE.HemisphereLight(0xffffff, 0x446655, 0.75);
scene.add(hemi);
const sun = new THREE.DirectionalLight(0xfff5ea, 1.25);
sun.position.set(-25, 45, 25);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
scene.add(sun);

const mat = c => new THREE.MeshStandardMaterial({{ color: c, roughness: 0.85 }});
function box(w, h, d, c, x = 0, y = 0, z = 0, p = scene) {{
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), typeof c === "number" ? mat(c) : c);
  m.position.set(x, y + h / 2, z); m.castShadow = m.receiveShadow = true; p.add(m); return m;
}}
function cyl(rt, rb, h, c, x = 0, y = 0, z = 0, p = scene, s = 16) {{
  const m = new THREE.Mesh(new THREE.CylinderGeometry(rt, rb, h, s), typeof c === "number" ? mat(c) : c);
  m.position.set(x, y + h / 2, z); m.castShadow = m.receiveShadow = true; p.add(m); return m;
}}
function sph(r, c, x = 0, y = 0, z = 0, p = scene, s = 14) {{
  const m = new THREE.Mesh(new THREE.SphereGeometry(r, s, s), typeof c === "number" ? mat(c) : c);
  m.position.set(x, y, z); m.castShadow = m.receiveShadow = true; p.add(m); return m;
}}

/* Water */
const wg = new THREE.PlaneGeometry(600, 600, 60, 60);
const wpos = wg.attributes.position;
const wbase = Float32Array.from(wpos.array);
const water = new THREE.Mesh(wg, new THREE.MeshLambertMaterial({{ color: 0x367f94, flatShading: true }}));
water.rotation.x = -Math.PI / 2; water.position.y = -6; water.receiveShadow = true;
scene.add(water);

function waves(t) {{
  for (let i = 0; i < wpos.count; i++) {{
    const x = wbase[i * 3], y = wbase[i * 3 + 1];
    wpos.array[i * 3 + 2] = Math.sin(x * 0.08 + t * 0.9) * 0.35 + Math.cos(y * 0.1 + t * 1.1) * 0.3;
  }}
  wpos.needsUpdate = true; wg.computeVertexNormals();
}}

/* Islands coordinates & navigation */
const HUBS = [], BRIDGES = [];
const ISR = 10.5, GAP = 3.2, AP = ISR * Math.cos(Math.PI / 6), DD = 2 * AP + GAP;

const cellPos = ([q, r]) => [(q + r / 2) * DD, r * DD * Math.sin(Math.PI / 3)];

const HEX_PRESETS = [
  [0, 0],    // 0: Center
  [-1, 0],   // 1: Story / Left
  [1, 0],    // 2: Product / Right
  [0, -1],   // 3: Link / Top
  [0, 1],    // 4: Feedback / Bottom
  [-1, 1],   // 5: Ring 1 bottom-left
  [1, -1],   // 6: Ring 1 top-right
  // Ring 2
  [0, -2],   // 7
  [0, 2],    // 8
  [2, 0],    // 9
  [-2, 0],   // 10
  [1, -2],   // 11
  [-1, 2],   // 12
  [2, -1],   // 13
  [-2, 1],   // 14
  [1, 1],    // 15
  [-1, -1],  // 16
  [2, -2],   // 17
  [-2, 2],   // 18
  // Ring 3
  [0, -3], [0, 3], [3, 0], [-3, 0],
  [1, -3], [-1, 3], [2, -3], [-2, 3],
  [3, -1], [-3, 1], [3, -2], [-3, 2],
  [1, 2], [-1, -2], [2, 1], [-2, -1],
  [3, -3], [-3, 3]
];

function getIslandCell(idx) {{
  if (idx < HEX_PRESETS.length) return HEX_PRESETS[idx];
  const ring = Math.floor((Math.sqrt(idx) - 1) / 2) + 1;
  const a = (idx * 60) * Math.PI / 180;
  return [Math.round(ring * Math.cos(a)), Math.round(ring * Math.sin(a))];
}}

function hexIsland(x, z, r, topColor) {{
  const g = new THREE.Group(); g.position.set(x, 0, z); scene.add(g);
  const topCyl = new THREE.Mesh(new THREE.CylinderGeometry(r, r, 0.5, 6), mat(topColor));
  topCyl.position.y = -0.25; topCyl.receiveShadow = true; g.add(topCyl);
  cyl(r + 0.2, r + 0.2, 0.35, 0xc8dde2, 0, -0.65, 0, g, 6);
  cyl(r * 0.96, r * 0.78, 3.8, 0xd4c6a9, 0, -2.6, 0, g, 6);
  cyl(r * 0.78, r * 0.5, 1.8, 0xbaa889, 0, -5.2, 0, g, 6);
  const hub = {{ x, z, r, ap: r * Math.cos(Math.PI / 6), group: g }};
  HUBS.push(hub); return hub;
}}

function inHex(h, x, z, m = 0.15) {{
  const dx = x - h.x, dz = z - h.z;
  for (let k = 0; k < 6; k++) {{
    const a = (30 + k * 60) * Math.PI / 180;
    if (dx * Math.sin(a) + dz * Math.cos(a) > h.ap - m) return false;
  }}
  return true;
}}

function segD(px, pz, ax, az, bx, bz) {{
  const dx = bx - ax, dz = bz - az, t = Math.max(0, Math.min(1, ((px - ax) * dx + (pz - az) * dz) / (dx * dx + dz * dz)));
  return Math.hypot(px - ax - t * dx, pz - az - t * dz);
}}

function walkable(x, z) {{
  return HUBS.some(h => inHex(h, x, z, 0.15)) || BRIDGES.some(b => segD(x, z, b.ax, b.az, b.bx, b.bz) < 1.4);
}}

function heightAt(x, z) {{
  for (const b of BRIDGES) {{
    const dx = x - b.ax, dz = z - b.az;
    const d = dx * b.ux + dz * b.uz;
    if (d <= b.s || d >= b.e) continue;
    const lat = Math.abs(-dx * b.uz + dz * b.ux);
    if (lat < 1.4) {{
      return b.H * Math.sin(Math.PI * (d - b.s) / (b.e - b.s));
    }}
  }}
  return 0;
}}

function bridge(A, B) {{
  const dx = B.x - A.x, dz = B.z - A.z, L = Math.hypot(dx, dz), ux = dx / L, uz = dz / L;
  const s = A.ap - 1.2, e = L - B.ap + 1.2, len = e - s, H = 0.85;
  const g = new THREE.Group(); g.position.set(A.x + ux * s, 0, A.z + uz * s);
  g.rotation.y = Math.atan2(ux, uz); scene.add(g);

  const N = 12;
  for (let i = 0; i < N; i++) {{
    const t0 = i / N, t1 = (i + 1) / N;
    const z0 = t0 * len, z1 = t1 * len;
    const y0 = H * Math.sin(Math.PI * t0), y1 = H * Math.sin(Math.PI * t1);
    const zm = (z0 + z1) / 2, ym = (y0 + y1) / 2;
    const segL = Math.hypot(z1 - z0, y1 - y0);
    const ang = Math.atan2(y1 - y0, z1 - z0);

    const deck = box(2.4, 0.16, segL + 0.05, 0xdcc9a3, 0, ym - 0.08, zm, g);
    deck.rotation.x = -ang;

    [-1.25, 1.25].forEach(side => {{
      const rail = box(0.12, 0.65, segL + 0.04, 0xa88a65, side, ym + 0.3, zm, g);
      rail.rotation.x = -ang;
    }});
  }}
  BRIDGES.push({{ ax: A.x, az: A.z, bx: B.x, bz: B.z, ux, uz, s, e, H }});
}}

/* Build Scene Islands */
const ISLX = {{}};
const ANIM = [];
const LAB = [];
const labelsEl = document.getElementById("labels");

function addLabel(html, cls, anchor, onClick) {{
  const b = document.createElement("button");
  b.className = "zl " + cls; b.innerHTML = html;
  if (onClick) b.onclick = onClick;
  labelsEl.appendChild(b);
  const o = {{ el: b, anchor, cls }};
  LAB.push(o);
  return o;
}}

function C(X, deg, r) {{
  const a = (deg - 30) * Math.PI / 180;
  return [X.x + Math.cos(a) * r, X.z + Math.sin(a) * r];
}}

const islandNodes = ISLANDS_DATA.map((isl, idx) => {{
  const cell = getIslandCell(idx);
  const [x, z] = cellPos(cell);
  return {{ isl, id: isl.id, idx, cell, x, z }};
}});

const bridgeList = [];
for (let i = 0; i < islandNodes.length; i++) {{
  for (let j = i + 1; j < islandNodes.length; j++) {{
    const A = islandNodes[i], B = islandNodes[j];
    const dist = Math.hypot(A.x - B.x, A.z - B.z);
    if (Math.abs(dist - DD) < 1.0) {{
      bridgeList.push([A.id, B.id]);
    }}
  }}
}}

for (let i = 1; i < islandNodes.length; i++) {{
  const curr = islandNodes[i];
  const hasBridge = bridgeList.some(([a, b]) => a === curr.id || b === curr.id);
  if (!hasBridge) {{
    let bestDist = Infinity, bestId = null;
    for (let j = 0; j < islandNodes.length; j++) {{
      if (i === j) continue;
      const other = islandNodes[j];
      const dist = Math.hypot(curr.x - other.x, curr.z - other.z);
      if (dist < bestDist) {{
        bestDist = dist;
        bestId = other.id;
      }}
    }}
    if (bestId) {{
      bridgeList.push([curr.id, bestId]);
    }}
  }}
}}

islandNodes.forEach(({{ isl, idx, x, z }}) => {{
  const hub = hexIsland(x, z, ISR, isl.color ? parseInt(isl.color.replace("#","0x")) : 0xffffff);
  ISLX[isl.id] = {{ x, z, r: ISR, hub, isl }};
}});

bridgeList.forEach(([a, b]) => {{
  if (ISLX[a] && ISLX[b]) bridge(ISLX[a].hub, ISLX[b].hub);
}});

/* Build items for each island */
ISLANDS_DATA.forEach((isl, islIdx) => {{
  const X = ISLX[isl.id];
  const isCenter = isl.id === "center";

  // Island floating title
  const labelBadge = isCenter ? "★" : (islIdx < 10 ? "0" + islIdx : islIdx);
  addLabel(
    `<b>${{labelBadge}}</b>${{isl.name}}`,
    isCenter ? "center-isl" : "isl",
    new THREE.Vector3(X.x, 7.2, X.z),
    () => teleportToIsl(isl, true)
  );

  // If center island, add monument
  if (isCenter) {{
    const cg = new THREE.Group(); cg.position.set(X.x, 0, X.z); scene.add(cg);
    cyl(3.2, 3.4, 0.3, 0xe8e2d4, 0, 0, 0, cg, 16);
    cyl(2.6, 2.8, 0.25, 0xffffff, 0, 0.3, 0, cg, 16);
    const plinth = new THREE.Group(); plinth.position.y = 1.6; cg.add(plinth);
    box(2.2, 2.2, 0.35, 0xc98b1b, 0, 0, 0, plinth);
    if (BRAND_DATA.avatar) {{
      new THREE.TextureLoader().load(BRAND_DATA.avatar, tex => {{
        const avM = new THREE.Mesh(new THREE.PlaneGeometry(1.9, 1.9), new THREE.MeshBasicMaterial({{ map: tex }}));
        avM.position.z = 0.19; plinth.add(avM);
        const avB = avM.clone(); avB.rotation.y = Math.PI; avB.position.z = -0.19; plinth.add(avB);
      }});
    }}
    sph(0.28, 0xe37f2a, 0, 1.45, 0, plinth);
    ANIM.push(t => {{
      plinth.rotation.y = t * 0.45;
      plinth.position.y = 1.6 + Math.sin(t * 1.5) * 0.12;
    }});
  }}

  // Build items on the island
  const items = isl.items || [];
  const n = items.length;
  items.forEach((item, k) => {{
    const deg = (k / Math.max(1, n)) * 360 + (isCenter ? 45 : 0);
    const dist = isCenter ? 5.2 : 6.0;
    const [px, pz] = C(X, deg, dist);

    const g = new THREE.Group(); g.position.set(px, 0, pz); scene.add(g);
    cyl(1.15, 1.25, 0.35, 0xdceef2, 0, 0, 0, g, 16);
    cyl(1.2, 1.2, 0.06, 0xffffff, 0, 0.35, 0, g, 16);

    const itemG = new THREE.Group(); itemG.position.y = 0.38; g.add(itemG);

    if (item.type === "image") {{
      // Image Billboard Model
      box(1.4, 0.9, 0.1, 0x333333, 0, 0.5, 0, itemG);
      cyl(0.08, 0.08, 0.5, 0x8a6a4f, 0, 0, 0, itemG, 8);
      if (item.image) {{
        new THREE.TextureLoader().load(item.image, tex => {{
          const plane = new THREE.Mesh(new THREE.PlaneGeometry(1.3, 0.8), new THREE.MeshBasicMaterial({{ map: tex }}));
          plane.position.set(0, 0.5, 0.06); itemG.add(plane);
        }});
      }}
      addLabel(`<span class="no">🖼️</span>${{item.title}}`, "sub img", new THREE.Vector3(px, 2.7, pz), () => openItemModal(isl, item));
    }} else if (item.type === "link") {{
      // Teleport Portal Model
      const arch = new THREE.Mesh(new THREE.TorusGeometry(0.75, 0.1, 8, 20), mat(0x2a7082));
      arch.position.y = 0.9; itemG.add(arch);
      const orb = sph(0.2, 0x62b5c7, 0, 0.9, 0, itemG);
      ANIM.push(t => {{
        arch.rotation.y = t * 0.9;
        orb.position.y = 0.9 + Math.sin(t * 2 + k) * 0.12;
      }});
      addLabel(`<span class="no">🔗</span>${{item.title}}`, "sub link", new THREE.Vector3(px, 2.7, pz), () => openItemModal(isl, item));
    }} else {{
      // Text / Plaque Model
      box(1.2, 0.75, 0.12, 0xe37f2a, 0, 0.45, 0, itemG);
      box(1.0, 0.55, 0.14, 0xfffbf2, 0, 0.45, 0, itemG);
      cyl(0.08, 0.08, 0.45, 0x8a6a4f, 0, 0, 0, itemG, 8);
      addLabel(`<span class="no">📝</span>${{item.title}}`, "sub", new THREE.Vector3(px, 2.7, pz), () => openItemModal(isl, item));
    }}
  }});
}});

/* ==================== PLAYER & CONTROLS ==================== */
function createPlayer() {{
  const g = new THREE.Group();
  const body = new THREE.Group(); g.add(body);
  cyl(0.22, 0.22, 0.5, 0x1c3130, -0.15, 0, 0, g, 8);
  cyl(0.22, 0.22, 0.5, 0x1c3130, 0.15, 0, 0, g, 8);
  cyl(0.42, 0.36, 0.9, 0xe37f2a, 0, 0.45, 0, body, 12);
  const head = new THREE.Group(); head.position.y = 1.7; body.add(head);
  sph(0.36, 0xf6cfad, 0, 0, 0, head, 12);
  sph(0.05, 0x111111, -0.12, 0.05, 0.32, head);
  sph(0.05, 0x111111, 0.12, 0.05, 0.32, head);
  g.userData = {{ body }};
  scene.add(g);
  return g;
}}

const player = createPlayer();
player.position.set(ISLX.center.x, 0, ISLX.center.z);

let camPitch = 0.55, camYaw = 0, camDist = 22, sbMode = false;
const keys = {{}};
window.addEventListener("keydown", e => {{ keys[e.key.toLowerCase()] = true; }});
window.addEventListener("keyup", e => {{ keys[e.key.toLowerCase()] = false; }});

document.getElementById("bOverview").onclick = () => {{
  sbMode = !sbMode;
  document.getElementById("bOverview").classList.toggle("on", sbMode);
  document.getElementById("bOvLbl").textContent = sbMode ? "漫遊" : "沙盤";
}};

/* Teleport navigation */
function teleportToIsl(isl, openCardAfter = true) {{
  const X = ISLX[isl.id];
  const targetX = X.x, targetZ = X.z + (isl.id === "center" ? 0 : 2.0);
  player.position.set(targetX, heightAt(targetX, targetZ), targetZ);
  toast(`✨ 瞬移至【${{isl.name}}】！`);
  if (openCardAfter) {{
    setTimeout(() => openIslandCard(isl), 250);
  }}
}}

function toast(t, ms = 2200) {{
  const el = document.getElementById("toast"); el.textContent = t; el.hidden = false;
  setTimeout(() => el.hidden = true, ms);
}}

/* Sheet Modal */
const sheet = document.getElementById("sheet");
function closeSheet() {{ sheet.hidden = true; sheet.innerHTML = ""; }}
function openSheet(html) {{
  sheet.hidden = false;
  sheet.innerHTML = `<button class="x" onclick="closeSheet()">×</button>` + html;
}}

function openIslandCard(isl) {{
  let html = `<div class="eyebrow">${{isl.id === "center" ? "BRAND HUB" : "THEMED ISLAND"}}</div>
    <h2>${{isl.name}}</h2>
    <p class="sum">${{isl.description || "歡迎來到這座微縮島嶼，探索島上的精彩內容！"}}</p>`;

  if (isl.items && isl.items.length) {{
    html += `<h3>島上展示清單</h3><div style="display:flex;flex-direction:column;gap:8px">`;
    isl.items.forEach(it => {{
      html += `<div style="padding:10px 14px;background:var(--paper);border-radius:12px;border:1px solid var(--line)">
        <b>${{it.type === 'link' ? '🔗' : it.type === 'image' ? '🖼️' : '📝'}} ${{it.title}}</b>
        <p style="margin:4px 0 0;font-size:13px;color:var(--muted)">${{it.content || ""}}</p>
        ${{it.type === 'link' && it.url ? `<a class="btn pri" style="margin-top:6px;font-size:12px;padding:4px 10px" href="${{it.url}}" target="_blank">前往連結 ↗</a>` : ""}}
      </div>`;
    }});
    html += `</div>`;
  }}
  html += `<div class="row"><button class="btn pri" onclick="closeSheet()">關閉</button></div>`;
  openSheet(html);
}}

function openItemModal(isl, item) {{
  let html = `<div class="eyebrow">${{isl.name}} · ${{item.type.toUpperCase()}}</div>
    <h2>${{item.title}}</h2>`;
  if (item.image) {{
    html += `<img src="${{item.image}}" class="modal-img">`;
  }}
  if (item.content) {{
    html += `<p class="sum">${{item.content}}</p>`;
  }}
  html += `<div class="row">`;
  if (item.type === "link" && item.url) {{
    html += `<a class="btn pri" href="${{item.url}}" target="_blank">立即前往網頁 ↗</a>`;
  }}
  html += `<button class="btn" onclick="openIslandCard(ISLX['${{isl.id}}'].isl)">查看島嶼介紹</button>
    <button class="btn" onclick="closeSheet()">關閉</button></div>`;
  openSheet(html);
}}

document.getElementById("bIndex").onclick = () => {{
  let html = `<div class="eyebrow">ISLAND NAVIGATION</div>
    <h2>島嶼導覽（點擊直接瞬移）</h2>
    <p class="sum">點擊任意島嶼，角色將立刻瞬移至該島：</p>
    <div class="idx">`;
  ISLANDS_DATA.forEach((isl, idx) => {{
    html += `<button onclick="closeSheet(); teleportToIsl(ISLX['${{isl.id}}'].isl, true)">
      <b>${{isl.id === 'center' ? '★' : '0' + idx}}</b>
      <span>${{isl.name}} <small style="color:var(--muted)">(${{isl.items ? isl.items.length : 0}} 項內容)</small></span>
      <span style="color:var(--peach);font-weight:700">瞬移 ⚡</span>
    </button>`;
  }});
  html += `</div>`;
  openSheet(html);
}};

/* Pointer drag & click */
let isDragging = false, dragStart = {{ x: 0, y: 0 }};
window.addEventListener("pointerdown", e => {{
  if (e.target.closest(".hud") || e.target.closest(".sheet") || e.target.closest(".zl")) return;
  isDragging = true; dragStart = {{ x: e.clientX, y: e.clientY }};
}});
window.addEventListener("pointermove", e => {{
  if (!isDragging) return;
  camYaw += (e.clientX - dragStart.x) * 0.006;
  camPitch = Math.max(0.18, Math.min(1.35, camPitch - (e.clientY - dragStart.y) * 0.005));
  dragStart = {{ x: e.clientX, y: e.clientY }};
}});
window.addEventListener("pointerup", () => isDragging = false);
window.addEventListener("wheel", e => {{ camDist = Math.max(8, Math.min(65, camDist + e.deltaY * 0.02)); }});

/* Main loop */
const clock = new THREE.Clock();
function tick() {{
  requestAnimationFrame(tick);
  const dt = Math.min(clock.getDelta(), 0.1);
  const t = clock.getElapsedTime();
  waves(t);
  ANIM.forEach(fn => fn(t));

  let moveX = 0, moveZ = 0;
  if (keys["w"] || keys["arrowup"]) moveZ -= 1;
  if (keys["s"] || keys["arrowdown"]) moveZ += 1;
  if (keys["a"] || keys["arrowleft"]) moveX -= 1;
  if (keys["d"] || keys["arrowright"]) moveX += 1;

  if (Math.hypot(moveX, moveZ) > 0.08 && !sbMode) {{
    const sp = 9.5;
    const fwd = new THREE.Vector3(-Math.sin(camYaw), 0, -Math.cos(camYaw));
    const right = new THREE.Vector3(Math.cos(camYaw), 0, -Math.sin(camYaw));
    const dir = new THREE.Vector3().addScaledVector(right, moveX).addScaledVector(fwd, -moveZ).normalize();
    const vx = dir.x * sp * dt, vz = dir.z * sp * dt;
    const nx = player.position.x + vx, nz = player.position.z + vz;

    if (walkable(nx, nz)) {{
      player.position.x = nx; player.position.z = nz;
    }} else if (walkable(nx, player.position.z)) {{
      player.position.x = nx;
    }} else if (walkable(player.position.x, nz)) {{
      player.position.z = nz;
    }}
    player.position.y = heightAt(player.position.x, player.position.z);
    player.rotation.y += (Math.atan2(dir.x, dir.z) - player.rotation.y) * 0.2;
    player.userData.body.position.y = Math.abs(Math.sin(t * 12)) * 0.12;
  }} else {{
    player.position.y = heightAt(player.position.x, player.position.z);
    player.userData.body.position.y = 0;
  }}

  // Camera
  const px = player.position.x, pz = player.position.z, py = player.position.y;
  const targetCamDist = sbMode ? 52 : camDist;
  const targetCamPitch = sbMode ? 1.25 : camPitch;
  const cx = px + Math.sin(camYaw) * Math.cos(targetCamPitch) * targetCamDist;
  const cy = py + Math.sin(targetCamPitch) * targetCamDist + (sbMode ? 18 : 2.5);
  const cz = pz + Math.cos(camYaw) * Math.cos(targetCamPitch) * targetCamDist;
  cam.position.lerp(new THREE.Vector3(cx, cy, cz), 0.1);
  cam.lookAt(px, py + 1.2, pz);

  // Labels
  LAB.forEach(l => {{
    const p = l.anchor.clone().project(cam);
    const inFront = p.z < 1;
    l.el.style.left = `${{(p.x * 0.5 + 0.5) * innerWidth}}px`;
    l.el.style.top = `${{(-p.y * 0.5 + 0.5) * innerHeight}}px`;
    const distToCam = cam.position.distanceTo(l.anchor);
    l.el.classList.toggle("far", !(inFront && (sbMode ? distToCam < 95 : distToCam < 65)));
  }});

  renderer.render(scene, cam);
}}

window.addEventListener("resize", () => {{
  cam.aspect = innerWidth / innerHeight; cam.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
}});

tick();
</script>
</body>
</html>'''
