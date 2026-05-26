"""
Template Engine — renders product data into styled HTML catalogues.
Three ultra-premium templates: modern (tech-corp grid), minimal (scandinavian sleek), premium (luxury dark/gold).
"""

from typing import List, Dict, Any
import html as html_escape_module


# ---------------------------------------------------------------------------
# Public dispatcher
# ---------------------------------------------------------------------------

def render_template(products: List[Dict], template: str, title: str, accent: str | None = None) -> str:
    """
    Render a full HTML catalogue document with highly professional aesthetics.

    Args:
        products: List of enriched product dicts.
        template: One of 'modern' | 'minimal' | 'premium' | 'geometric'.
        title: Catalogue title string.
        accent: Optional hex accent colour.

    Returns:
        Complete HTML document string.
    """
    renderers = {
        "modern": _render_modern,
        "minimal": _render_minimal,
        "premium": _render_premium,
        "geometric": _render_geometric,
    }
    renderer = renderers.get(template, _render_modern)
    return renderer(products, title, accent or _default_accent(template))


def _default_accent(template: str) -> str:
    defaults = {"modern": "#000000", "minimal": "#111111", "premium": "#dfb962", "geometric": "#FFC107"}
    return defaults.get(template, "#111111")


# ---------------------------------------------------------------------------
# Shared helpers
# ---------------------------------------------------------------------------

def _e(text: str) -> str:
    return html_escape_module.escape(str(text))


def _specs_html(specs: list, row_style: str = "", label_style: str = "", value_style: str = "") -> str:
    if not specs:
        return ""
    
    rows = "".join(
        f"<div style='display:flex;justify-content:space-between;{row_style}'>"
        f"<span style='{label_style}'>{_e(s['key'])}</span>"
        f"<span style='{value_style}'>{_e(s['value'])}</span>"
        f"</div>"
        for s in specs
    )
    return f"<div style='display:flex;flex-direction:column;gap:8px;margin-top:16px;'>{rows}</div>"


def _currency_symbol(currency: str) -> str:
    symbols = {"USD": "$", "EUR": "€", "GBP": "£", "INR": "₹", "JPY": "¥"}
    return symbols.get(currency.upper(), currency)


def _format_price(price: float, currency: str) -> str:
    sym = _currency_symbol(currency)
    return f"{sym}{price:,.2f}"


# ---------------------------------------------------------------------------
# Template 1 — Modern Grid (Apple Tech-Corporate Aesthetic)
# ---------------------------------------------------------------------------

def _render_modern(products: List[Dict], title: str, accent: str) -> str:
    cards = ""
    for idx, p in enumerate(products):
        specs = _specs_html(
            p.get("specifications", []), 
            row_style="padding:6px 0;border-bottom:1px solid #eaeaea;",
            label_style="color:#777;font-size:0.85rem;font-weight:600;",
            value_style="color:#111;font-size:0.85rem;font-weight:500;text-align:right;"
        )
        price = _format_price(p["price"], p.get("currency", "USD"))
        
        cards += f"""
        <div class="card" style="page-break-inside: avoid;">
          <div class="image-wrapper">
            <img src="{_e(p['image_url'])}" alt="{_e(p['name'])}"
                 referrerpolicy="no-referrer" crossorigin="anonymous"
                 onerror="this.src='https://placehold.co/800x800/f5f5f7/999?text=Image'"/>
          </div>
          <div class="card-content">
            <div class="top-row">
              <h3>{_e(p['name'])}</h3>
              <span class="price">{price}</span>
            </div>
            <p class="desc">{_e(p['description'])}</p>
            {specs}
          </div>
        </div>
        """

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8"/>
  <meta name="viewport" content="width=device-width,initial-scale=1"/>
  <title>{_e(title)}</title>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet"/>
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{ font-family: 'Inter', sans-serif; background: #f5f5f7; color: #1d1d1f; -webkit-font-smoothing: antialiased; }}
    
    .header {{ padding: 80px 40px 60px; text-align: center; background: #fff; border-bottom: 1px solid #e5e5ea; }}
    .header h1 {{ font-size: 3.5rem; font-weight: 700; letter-spacing: -1.2px; text-transform: capitalize; }}
    .header p {{ margin-top: 16px; color: #86868b; font-size: 1.1rem; letter-spacing: -0.2px; }}
    
    .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(340px, 1fr)); gap: 32px; padding: 60px 40px; max-width: 1400px; margin: 0 auto; }}
    
    .card {{ background: #fff; border-radius: 20px; overflow: hidden; box-shadow: 0 10px 40px rgba(0,0,0,0.04); transition: transform 0.3s ease; display: flex; flex-direction: column; border: 1px solid rgba(0,0,0,0.02); }}
    .image-wrapper {{ height: 320px; width: 100%; background: #fcfcfc; padding: 24px; }}
    .image-wrapper img {{ width: 100%; height: 100%; object-fit: contain; mix-blend-mode: multiply; }}
    
    .card-content {{ padding: 32px; flex: 1; display: flex; flex-direction: column; background: #fff; }}
    .top-row {{ display: flex; justify-content: space-between; align-items: flex-start; gap: 16px; margin-bottom: 12px; }}
    .top-row h3 {{ font-size: 1.4rem; font-weight: 600; letter-spacing: -0.5px; line-height: 1.2; color: #1d1d1f; }}
    .price {{ font-size: 1.3rem; font-weight: 700; color: {accent}; background: rgba(0,0,0,0.03); padding: 4px 12px; border-radius: 8px; }}
    
    .desc {{ color: #515154; font-size: 0.95rem; line-height: 1.6; flex: 1; letter-spacing: -0.1px; }}
    
    .footer {{ text-align: center; padding: 60px 20px 40px; color: #86868b; font-size: 0.9rem; letter-spacing: -0.2px; }}
  </style>
</head>
<body>
  <div class="header">
    <h1>{_e(title)}</h1>
    <p>A curated overview consisting of {len(products)} beautifully engineered items.</p>
  </div>
  <div class="grid">
    {cards}
  </div>
  <div class="footer">Professional Edition Catalogue</div>
</body>
</html>"""


# ---------------------------------------------------------------------------
# Template 2 — Minimal List (Scandinavian Clean)
# ---------------------------------------------------------------------------

def _render_minimal(products: List[Dict], title: str, accent: str) -> str:
    rows = ""
    for idx, p in enumerate(products):
        specs = _specs_html(
            p.get("specifications", []),
            row_style="padding:4px 0;",
            label_style="color:#999;font-size:0.8rem;text-transform:uppercase;letter-spacing:1px;",
            value_style="color:#333;font-size:0.9rem;font-weight:500;"
        )
        price = _format_price(p["price"], p.get("currency", "USD"))
        border = "border-top:1px solid #f0f0f0;" if idx > 0 else ""
        
        rows += f"""
        <div class="row" style="{border} page-break-inside: avoid;">
          <div class="img-container">
            <img src="{_e(p['image_url'])}" alt="{_e(p['name'])}"
                 referrerpolicy="no-referrer" crossorigin="anonymous"
                 onerror="this.src='https://placehold.co/400x400/fafafa/ccc?text=Item'"/>
          </div>
          <div class="info">
            <div class="title-wrap">
              <h2>{_e(p['name'])}</h2>
              <span class="price">{price}</span>
            </div>
            <p>{_e(p['description'])}</p>
            {specs}
          </div>
        </div>
        """

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8"/>
  <title>{_e(title)}</title>
  <link href="https://fonts.googleapis.com/css2?family=Roboto+Mono:wght@400;500&family=Inter:wght@300;400;600&display=swap" rel="stylesheet"/>
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{ font-family: 'Inter', sans-serif; background: #ffffff; color: #111; line-height: 1.7; }}
    
    .header {{ padding: 100px 80px 40px; max-width: 1200px; margin: 0 auto; display: flex; justify-content: space-between; align-items: flex-end; border-bottom: 2px solid #111; }}
    .header h1 {{ font-size: 2.2rem; font-weight: 300; letter-spacing: -0.5px; margin: 0; }}
    .header .meta {{ font-family: 'Roboto Mono', monospace; font-size: 0.85rem; color: #888; text-transform: uppercase; }}
    
    .content {{ max-width: 1000px; margin: 0 auto; padding: 20px 80px; }}
    
    .row {{ display: flex; gap: 60px; padding: 60px 0; align-items: stretch; }}
    .img-container {{ flex: 0 0 280px; height: 320px; background: #fafafa; }}
    .img-container img {{ width: 100%; height: 100%; object-fit: cover; filter: contrast(0.95); mix-blend-mode: multiply; }}
    
    .info {{ flex: 1; display: flex; flex-direction: column; justify-content: center; }}
    .title-wrap {{ display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 20px; }}
    .title-wrap h2 {{ font-size: 1.6rem; font-weight: 600; letter-spacing: -0.5px; }}
    .price {{ font-family: 'Roboto Mono', monospace; font-size: 1.2rem; font-weight: 500; color: {accent}; }}
    
    .info p {{ color: #555; font-size: 1rem; font-weight: 300; letter-spacing: 0.2px; max-width: 90%; }}
    
    .footer {{ text-align: center; padding: 80px; font-family: 'Roboto Mono', monospace; font-size: 0.7rem; color: #ccc; text-transform: uppercase; letter-spacing: 2px; }}
  </style>
</head>
<body>
  <div class="header">
    <h1>{_e(title)}</h1>
    <span class="meta">Vol. 1 &bull; {len(products)} Items</span>
  </div>
  <div class="content">
    {rows}
  </div>
  <div class="footer">Scandinavian Layout Collection</div>
</body>
</html>"""


# ---------------------------------------------------------------------------
# Template 3 — Premium Luxury (Dark/Gold Obsidian Aesthetic)
# ---------------------------------------------------------------------------

def _render_premium(products: List[Dict], title: str, accent: str) -> str:
    cards = ""
    for p in products:
        specs = _specs_html(
            p.get("specifications", []),
            row_style="padding:8px 0;border-bottom:1px solid rgba(223, 185, 98, 0.15);",
            label_style="color:#8e95a8;font-size:0.8rem;text-transform:uppercase;letter-spacing:1.5px;",
            value_style="color:#dfb962;font-size:0.9rem;font-family:'Cormorant Garamond', serif;font-style:italic;"
        )
        price = _format_price(p["price"], p.get("currency", "USD"))
        
        cards += f"""
        <div class="card" style="page-break-inside: avoid;">
          <div class="img-box">
            <img src="{_e(p['image_url'])}" alt="{_e(p['name'])}"
                 referrerpolicy="no-referrer" crossorigin="anonymous"
                 onerror="this.src='https://placehold.co/800x800/0a0a0f/dfb962?text=Luxury'"/>
            <div class="overlay"></div>
          </div>
          <div class="content">
            <div class="title-line">
              <h3>{_e(p['name'])}</h3>
              <span class="price">{price}</span>
            </div>
            <div class="divider"></div>
            <p>{_e(p['description'])}</p>
            {specs}
          </div>
        </div>
        """

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8"/>
  <title>{_e(title)}</title>
  <link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,400;0,600;1,400&family=Inter:wght@300;400;500&display=swap" rel="stylesheet"/>
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{ font-family: 'Inter', sans-serif; background: #07070b; color: #f0f0f4; -webkit-font-smoothing: antialiased; }}
    
    .header {{ padding: 120px 40px 80px; text-align: center; position: relative; overflow: hidden; }}
    .header::before {{ content: ''; position: absolute; top: -50%; left: 50%; transform: translateX(-50%); width: 800px; height: 800px; background: radial-gradient(circle, rgba(223,185,98,0.05) 0%, transparent 60%); z-index: -1; pointer-events: none; }}
    
    .header h1 {{ font-family: 'Cormorant Garamond', serif; font-size: 4.5rem; font-weight: 400; color: #dfb962; letter-spacing: 2px; text-transform: uppercase; line-height: 1; margin-bottom: 24px; }}
    .header p {{ color: #8e95a8; font-size: 0.95rem; letter-spacing: 4px; text-transform: uppercase; font-weight: 300; }}
    
    .main-divider {{ width: 120px; height: 1px; background: linear-gradient(90deg, transparent, #dfb962, transparent); margin: 40px auto 0; }}
    
    .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(380px, 1fr)); gap: 40px; padding: 60px 40px; max-width: 1300px; margin: 0 auto; }}
    
    .card {{ background: rgba(20, 20, 28, 0.4); border: 1px solid rgba(223, 185, 98, 0.1); border-radius: 2px; padding: 20px; display: flex; flex-direction: column; transition: all 0.4s ease; box-shadow: 0 10px 30px rgba(0,0,0,0.5); }}
    
    .img-box {{ position: relative; height: 380px; width: 100%; overflow: hidden; }}
    .img-box img {{ width: 100%; height: 100%; object-fit: cover; opacity: 0.85; filter: contrast(1.1) brightness(0.9); }}
    .overlay {{ position: absolute; inset: 0; background: inset 0 0 40px rgba(0,0,0,0.8); pointer-events: none; }}
    
    .content {{ padding: 32px 16px 16px; flex: 1; display: flex; flex-direction: column; }}
    
    .title-line {{ display: flex; justify-content: space-between; align-items: flex-end; margin-bottom: 24px; }}
    .title-line h3 {{ font-family: 'Cormorant Garamond', serif; font-size: 1.8rem; font-weight: 400; letter-spacing: 1px; color: #fff; margin: 0; }}
    .price {{ font-family: 'Cormorant Garamond', serif; font-size: 1.5rem; color: #dfb962; font-style: italic; }}
    
    .divider {{ width: 40px; height: 1px; background: #dfb962; margin-bottom: 24px; opacity: 0.5; }}
    
    .content p {{ color: #a0a0b0; font-size: 0.9rem; line-height: 1.8; font-weight: 300; flex: 1; margin-bottom: 20px; }}
    
    .footer {{ text-align: center; padding: 80px 20px; font-family: 'Cormorant Garamond', serif; font-size: 1.2rem; font-style: italic; color: #dfb962; opacity: 0.6; border-top: 1px solid rgba(223, 185, 98, 0.1); margin-top: 40px; }}
  </style>
</head>
<body>
  <div class="header">
    <h1>{_e(title)}</h1>
    <p>Exclusive Collection</p>
    <div class="main-divider"></div>
  </div>
  <div class="grid">
    {cards}
  </div>
  <div class="footer">A Signature Catalogue Generation</div>
</body>
</html>"""


# ---------------------------------------------------------------------------
# Template 4 — Geometric Brochure (Pixel-Perfect Professional Catalogue)
# ---------------------------------------------------------------------------

def _render_geometric(products: List[Dict], title: str, accent: str) -> str:
    """Professional printed-catalogue template inspired by editorial design.
    Each page is a shadow-box for printed-page feel.
    Alternating product layouts for visual variety.
    """
    if not products:
        return "<html><body><p>No products</p></body></html>"

    img1 = _e(products[0]["image_url"])
    img2 = _e(products[1]["image_url"]) if len(products) > 1 else img1
    fb = "this.onerror=null;this.src='https://placehold.co/400x300/f0f0f0/aaa?text=Product';"

    # ── Cover ──
    cover = f"""
    <div class="page-wrap">
      <div class="page cover">
        <div class="cv-grid-container">
          <div class="cv-grid">
            <div class="cv-photo cv-a"><img src="{img1}" onerror="{fb}" alt=""/></div>
            <div class="cv-block cv-b" style="background:{accent};"></div>
            <div class="cv-brand cv-c">
              <div class="cv-logo" style="border-color:{accent};"><span>📘</span></div>
              <p class="cv-brand-name">{_e(title).upper()}</p>
            </div>
            <div class="cv-photo cv-d"><img src="{img2}" onerror="{fb}" alt=""/></div>
            <div class="cv-block cv-e" style="background:{accent};"></div>
          </div>
        </div>
        <div class="cv-bottom">
          <div class="cv-bar" style="background:{accent};"></div>
          <h1 class="cv-title">CATALOG</h1>
          <p class="cv-subtitle">{_e(title)}</p>
          <p class="cv-credit">Presented by AI Catalogue Engine</p>
        </div>
      </div>
    </div>"""

    # ── Index / Contact page ──
    idx_rows = ""
    for n, p in enumerate(products, 1):
        pr = _format_price(p["price"], p.get("currency", "USD"))
        idx_rows += f'<tr><td class="idx-n" style="color:{accent};">0{n}</td><td class="idx-name">{_e(p["name"])}</td><td class="idx-price">{pr}</td></tr>'

    index_page = f"""
    <div class="page-wrap">
      <div class="page idx-page">
        <div class="idx-left" style="background:{accent};">
          <img src="{img1}" onerror="{fb}" alt="" class="idx-img"/>
          <p class="idx-tag">CONTACT US</p>
          <p class="idx-info">catalogue@engine.ai<br/>+1 800 000 0000</p>
        </div>
        <div class="idx-right">
          <div class="idx-hdr">
            <div class="idx-bar" style="background:{accent};"></div>
            <span>PRODUCT INDEX</span>
          </div>
          <table class="idx-table">{idx_rows}</table>
          <div class="idx-gallery">
            {"".join(f'<div class="idx-thumb"><img src="{_e(p["image_url"])}" onerror="{fb}" alt=""/></div>' for p in products[:6])}
          </div>
        </div>
      </div>
    </div>"""

    # ── Product pages — 2 products per page ──
    pages = ""
    for i in range(0, len(products), 2):
        p1 = products[i]
        p2 = products[i+1] if i+1 < len(products) else None

        def create_product_html(p, index):
            if not p: return ""
            specs = _specs_html(
                p.get("specifications", []),
                row_style="padding:4px 0;border-bottom:1px solid #eee;",
                label_style="font-size:0.65rem;color:#aaa;text-transform:uppercase;letter-spacing:1px;font-weight:600;",
                value_style="font-size:0.75rem;color:#333;font-weight:500;"
            )
            price = _format_price(p["price"], p.get("currency", "USD"))
            img = _e(p["image_url"])
            name = _e(p["name"])
            desc = _e(p["description"])
            num = f"0{index+1}" if index < 9 else str(index+1)

            return f"""
            <div class="prod-card">
              <div class="pc-top">
                <div class="pc-img"><img src="{img}" onerror="{fb}" alt="{name}"/></div>
                <div class="pc-accent" style="background:{accent};">
                  <span class="pc-num">{num}</span>
                </div>
              </div>
              <div class="pc-bottom">
                <h2 class="pc-name">{name}</h2>
                <p class="pc-price" style="color:{accent};">{price}</p>
                <div class="pc-bar" style="background:{accent};"></div>
                <p class="pc-desc">{desc}</p>
                <div class="pc-specs">{specs}</div>
              </div>
            </div>"""

        card1 = create_product_html(p1, i)
        card2 = create_product_html(p2, i+1)

        pages += f"""
    <div class="page-wrap">
      <div class="page prod-page">
        <div class="pp-header">
          <div class="pp-bar" style="background:{accent};"></div>
          <span>COLLECTION</span>
        </div>
        <div class="pp-grid">
          {card1}
          {card2}
        </div>
        <div class="pp-footer">
          <span>{_e(title)}</span>
          <span>Page {(i//2) + 3}</span>
        </div>
      </div>
    </div>"""

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<title>{_e(title)}</title>
<link href="https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700;800;900&display=swap" rel="stylesheet"/>
<style>
*{{box-sizing:border-box;margin:0;padding:0}}
body{{font-family:'Poppins',sans-serif;background:#e8e8e8;color:#222;padding:24px 0}}
img{{display:block;width:100%;height:100%;object-fit:cover}}

/* ── Page wrapper with shadow ── */
.page-wrap{{max-width:680px;margin:0 auto 32px;box-shadow:0 4px 24px rgba(0,0,0,0.12);border-radius:4px;overflow:hidden}}
.page{{background:#fff;min-height:960px;position:relative;page-break-after:always}}

/* ── COVER ── */
.cover{{display:flex;flex-direction:column;min-height:100%}}
.cv-grid-container{{flex:1;display:flex;align-items:center;justify-content:center;padding:40px}}
.cv-grid{{display:grid;grid-template-columns:1.2fr 0.5fr 1fr;grid-template-rows:1fr 0.35fr 0.8fr;gap:6px;width:100%;max-width:500px;max-height:420px;margin:0 auto;
          grid-template-areas:"a b c""a e c""d e c"}}
.cv-a{{grid-area:a}}.cv-b{{grid-area:b}}.cv-c{{grid-area:c}}.cv-d{{grid-area:d}}.cv-e{{grid-area:e}}
.cv-photo{{overflow:hidden;border-radius:4px}}
.cv-photo img{{width:100%;height:100%;object-fit:cover}}
.cv-block{{border-radius:4px}}
.cv-brand{{background:#f6f6f6;border-radius:4px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:12px;padding:16px;text-align:center}}
.cv-logo{{width:44px;height:44px;border:2.5px solid;border-radius:10px;display:flex;align-items:center;justify-content:center;font-size:1.2rem}}
.cv-brand-name{{font-size:0.6rem;font-weight:700;letter-spacing:2.5px;color:#555}}
.cv-bottom{{padding:20px 24px 28px}}
.cv-bar{{width:36px;height:3.5px;border-radius:2px;margin-bottom:10px}}
.cv-title{{font-size:2.6rem;font-weight:900;letter-spacing:2px;color:#111;line-height:1}}
.cv-subtitle{{font-size:0.72rem;color:#999;letter-spacing:3px;text-transform:uppercase;margin-top:3px}}
.cv-credit{{font-size:0.58rem;color:#bbb;margin-top:8px;letter-spacing:1px}}

/* ── INDEX ── */
.idx-page{{display:grid;grid-template-columns:1fr 1.2fr;min-height:960px}}
.idx-left{{padding:36px;display:flex;flex-direction:column;justify-content:center;align-items:center;gap:20px}}
.idx-img{{width:70%;border-radius:6px;max-height:260px;object-fit:cover}}
.idx-tag{{font-size:0.6rem;font-weight:700;color:#fff;letter-spacing:2px;opacity:0.85}}
.idx-info{{font-size:0.6rem;color:rgba(255,255,255,0.75);text-align:center;line-height:1.6}}
.idx-right{{padding:36px 30px;display:flex;flex-direction:column;justify-content:center}}
.idx-hdr{{display:flex;align-items:center;gap:8px;margin-bottom:20px}}
.idx-bar{{width:4px;height:20px;border-radius:2px}}
.idx-hdr span{{font-size:0.6rem;font-weight:700;letter-spacing:2.5px;color:#aaa}}
.idx-table{{width:100%;border-collapse:collapse;margin-bottom:20px}}
.idx-table tr{{border-bottom:1px solid #f0f0f0}}
.idx-n{{font-size:0.75rem;font-weight:700;padding:10px 8px 10px 0;width:30px}}
.idx-name{{font-size:0.82rem;font-weight:600;color:#222;padding:10px 0}}
.idx-price{{font-size:0.75rem;font-weight:600;color:#999;text-align:right;padding:10px 0}}
.idx-gallery{{display:grid;grid-template-columns:repeat(3,1fr);gap:6px;margin-top:8px}}
.idx-thumb{{height:72px;overflow:hidden;border-radius:4px;background:#f5f5f5}}

/* ── Product Collection Page ── */
.prod-page{{display:flex;flex-direction:column;padding:40px 40px 30px}}
.pp-header{{display:flex;align-items:center;gap:8px;margin-bottom:28px}}
.pp-bar{{width:4px;height:18px;border-radius:2px}}
.pp-header span{{font-size:0.6rem;font-weight:700;letter-spacing:2.5px;color:#bbb}}
.pp-grid{{display:grid;grid-template-columns:1fr 1fr;gap:36px;flex:1;align-items:start}}
.pp-footer{{display:flex;justify-content:space-between;font-size:0.55rem;color:#ccc;text-transform:uppercase;letter-spacing:1.5px;padding-top:16px;border-top:1px solid #f0f0f0;margin-top:auto}}

/* ── Product Card ── */
.prod-card{{display:flex;flex-direction:column;height:100%}}
.pc-top{{display:grid;grid-template-columns:1fr 60px;height:240px}}
.pc-img{{overflow:hidden;background:#f5f5f5}}
.pc-accent{{display:flex;align-items:flex-end;justify-content:center;padding-bottom:12px}}
.pc-num{{color:#fff;font-size:1.4rem;font-weight:800;opacity:0.5}}
.pc-bottom{{flex:1;display:flex;flex-direction:column;padding:16px 0 0}}
.pc-name{{font-size:1rem;font-weight:700;color:#111;margin-bottom:4px;line-height:1.3}}
.pc-price{{font-size:0.85rem;font-weight:700;margin-bottom:10px}}
.pc-bar{{width:28px;height:2.5px;border-radius:2px;margin-bottom:12px}}
.pc-desc{{font-size:0.72rem;color:#666;line-height:1.7;display:-webkit-box;-webkit-line-clamp:4;-webkit-box-orient:vertical;overflow:hidden;margin-bottom:12px}}
.pc-specs{{padding-top:4px;font-size:0.7rem}}
</style>
</head>
<body>
{cover}
{index_page}
{pages}
</body>
</html>"""




