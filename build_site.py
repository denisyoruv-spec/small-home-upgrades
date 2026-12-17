#!/usr/bin/env python3
"""Build the Small Home Upgrades static site from markdown article drafts."""
import html
import os
import re
import shutil

BASE = os.path.expanduser("~/workspace/affiliate-pinterest")
ART_DIR = os.path.join(BASE, "articles")
SITE = os.path.join(BASE, "site")
SITE_URL = "https://denisyoruv-spec.github.io/small-home-upgrades"
UPDATED = "December 17, 2026"

DISCLOSURE_ARTICLE = (
    "Disclosure: This post contains affiliate links. As an Amazon Associate I "
    "earn from qualifying purchases. If you buy through a link on this page, "
    "I may earn a commission at no extra cost to you."
)

# Related-article links: only targets that exist as pages. Draft references to
# not-yet-written articles are substituted with existing topical neighbours.
RELATED = {
    "small-kitchen-storage-ideas": [
        "small-pantry-organization",
        "under-sink-organization-ideas",
        "small-space-organization",
    ],
    "small-pantry-organization": [
        "small-kitchen-storage-ideas",
        "kitchen-gadgets-that-save-time",
        "small-space-organization",
    ],
    "kitchen-gadgets-that-save-time": [
        "small-kitchen-storage-ideas",
        "small-pantry-organization",
        "small-space-organization",
    ],
    "under-sink-organization-ideas": [
        "small-kitchen-storage-ideas",
        "small-space-organization",
        "small-bathroom-storage-ideas",
    ],
    "small-space-organization": [
        "small-kitchen-storage-ideas",
        "small-pantry-organization",
        "under-sink-organization-ideas",
        "small-bathroom-storage-ideas",
    ],
    "best-air-fryer-for-small-kitchen": [
        "kitchen-gadgets-that-save-time",
        "small-kitchen-storage-ideas",
        "small-space-organization",
    ],
    "small-kitchen-appliances-home-electronics": [
        "best-air-fryer-for-small-kitchen",
        "kitchen-gadgets-that-save-time",
        "home-coffee-station-ideas",
    ],
    "home-coffee-station-ideas": [
        "small-kitchen-appliances-home-electronics",
        "kitchen-gadgets-that-save-time",
        "small-kitchen-storage-ideas",
    ],
    "holiday-hosting-small-kitchen": [
        "home-coffee-station-ideas",
        "small-kitchen-storage-ideas",
        "small-pantry-organization",
    ],
    "viral-kitchen-gadgets-everyday": [
        "kitchen-gadgets-that-save-time",
        "best-air-fryer-for-small-kitchen",
        "small-kitchen-appliances-home-electronics",
    ],
    "fridge-organization-ideas": [
        "small-pantry-organization",
        "small-kitchen-storage-ideas",
        "kitchen-gadgets-that-save-time",
    ],
    "small-bathroom-storage-ideas": [
        "under-sink-organization-ideas",
        "small-space-organization",
        "small-kitchen-storage-ideas",
    ],
    "meal-prep-for-beginners": [
        "fridge-organization-ideas",
        "kitchen-gadgets-that-save-time",
        "best-air-fryer-for-small-kitchen",
    ],
    "entryway-organization-ideas": [
        "small-space-organization",
        "holiday-hosting-small-kitchen",
        "small-kitchen-storage-ideas",
    ],
    "desk-organization-ideas": [
        "small-space-organization",
        "small-kitchen-appliances-home-electronics",
        "entryway-organization-ideas",
    ],
    "january-reset-organization-ideas": [
        "small-pantry-organization",
        "fridge-organization-ideas",
        "small-space-organization",
    ],
    "laundry-room-organization-ideas": [
        "january-reset-organization-ideas",
        "small-bathroom-storage-ideas",
        "small-space-organization",
    ],
    "closet-and-drawer-organizers": [
        "january-reset-organization-ideas",
        "small-space-organization",
        "laundry-room-organization-ideas",
    ],
    "small-kitchen-organization-ideas": [
        "fridge-organization-ideas",
        "meal-prep-for-beginners",
        "small-kitchen-storage-ideas",
    ],
    "bathroom-organization-reset-ideas": [
        "small-bathroom-storage-ideas",
        "under-sink-organization-ideas",
        "january-reset-organization-ideas",
    ],
    "small-entryway-ideas": [
        "entryway-organization-ideas",
        "small-space-organization",
        "january-reset-organization-ideas",
    ],
}

TITLES = {}  # slug -> title, filled during parse

# Conversion copy per product (ASIN -> short name, benefit line, best-for,
# two "why we picked it" bullets). Generic product-type language only:
# no prices, no ratings, no testing claims.
PRODUCT_INFO = {
    "B0DSJWQJFG": ("Under-Shelf Basket", "Instant extra shelf, no drilling",
                   "Renters and tiny cabinets",
                   "Slides onto an existing shelf — no tools or drilling",
                   "Turns dead air under shelves into storage"),
    "B0F8J2ZTQ9": ("Lazy Susan Turntable", "Spin to reach the back of the cabinet",
                   "Deep cabinets and fridges",
                   "Turntable brings back-row jars to the front",
                   "Two-pack covers a cabinet and the fridge"),
    "B0BLZ9S52N": ("Roll-Up Dish Rack", "Rolls away when counter space matters",
                   "Small counters by the sink",
                   "Rolls up and stores in a drawer",
                   "Frees the counter beside the sink"),
    "B07PX4DDT8": ("Bamboo Drawer Dividers", "Dividers that adjust to your drawer",
                   "Messy utensil drawers",
                   "Adjustable bamboo dividers fit most drawers",
                   "Keeps utensils sorted instead of rattling loose"),
    "B0DLFMDSHB": ("Pantry Container Set", "See every staple at a glance",
                   "Tiny pantries and decanting",
                   "Clear airtight containers with labels included",
                   "See what you have before you shop"),
    "B0BR9DFWLG": ("Magnetic Spice Rack", "Spices visible, counter clear",
                   "Cooks short on counter space",
                   "Magnetic rack keeps spices off the counter",
                   "Every jar visible at cooking time"),
    "B0764HS4SL": ("Vegetable Chopper", "5-minute veggie prep",
                   "Weeknight meal prep",
                   "Grid chopper dices straight into its container",
                   "Turns onion-and-pepper prep into minutes"),
    "B0CSZ7WBYW": ("Compact Air Fryer", "Crisps without heating the whole oven",
                   "Crispy dinners in small kitchens",
                   "Basket-style 4–6 qt size suits small counters",
                   "Crisps family-size batches without the big oven"),
    "B09VX33S94": ("Air Fryer Accessory Kit", "Liners and racks for easier cleanup",
                   "Easier air fryer cleanup",
                   "Liners, racks and tongs in one kit",
                   "Makes air fryer cleanup much faster"),
    "B0113UZJE2": ("Digital Kitchen Scale", "Slim scale that slides into a drawer",
                   "Baking and portion control",
                   "Slim stainless scale stores in a drawer",
                   "Accurate portions for baking and meal prep"),
    "B07XXSYLL8": ("Instant-Read Thermometer", "Know it's done, no guessing",
                   "Perfectly cooked meat, every time",
                   "Folding probe reads in seconds",
                   "No more guessing if dinner is done"),
    "B0777JD5DD": ("Glass Meal Prep Containers", "Five weekday lunches, stacked and sealed",
                   "Sunday batch-cooking beginners",
                   "Three compartments keep a full lunch separate",
                   "Glass bases reheat in the same box, no staining"),
    "B0C5DBMYZF": ("Pull-Out Under-Sink Organizer", "Pull-out tiers for the dark cabinet",
                   "Dark, pipe-filled cabinets",
                   "Two sliding tiers fit around the pipes",
                   "Pulls everything out into the light"),
    "B0CDH69W38": ("Electric Spin Scrubber", "Scrubbing power without the elbow grease",
                   "Grout, tubs and tile",
                   "Cordless spinning brush does the scrubbing",
                   "Extendable handle reaches grout and tubs"),
    "B09L8BR9FP": ("Under-Bed Storage Bins", "Low bins that slide under the bed",
                   "Bedrooms with no closet space",
                   "Low-profile bins with lids slide under beds",
                   "Uses the biggest empty space in the room"),
    "B07Q2SK4JQ": ("Cable Management Box", "Hide the cord tangle in one box",
                   "Desk and TV cord tangles",
                   "One box hides chargers and power strips",
                   "Wood lid doubles as a small desk tray"),
    "B0DM8YCZG1": ("Rolling Storage Cart", "Extra storage that rolls where you need it",
                   "Narrow gaps and rentals",
                   "Slim 3-tier cart fits narrow gaps",
                   "Rolls storage to where you need it"),
    "B0C32RTFLT": ("Gooseneck Kettle", "Precise pours for pour-over coffee",
                   "Pour-over coffee lovers",
                   "Gooseneck spout for controlled pours",
                   "Compact 0.8L size suits small counters"),
    "B01FHOWYA2": ("Personal Blender", "Smoothies in the cup you drink from",
                   "Daily smoothies",
                   "Blends right in the smoothie cup",
                   "Small footprint, easy rinse-clean"),
    "B0B5WWKFGT": ("Electric Milk Frother", "Cafe foam at home in seconds",
                   "Home coffee stations",
                   "4-in-1 frother for hot and cold foam",
                   "Cafe-style drinks without a cafe trip"),
    "B07RCNB2L3": ("Smart Plugs", "Control lamps and appliances from your phone",
                   "Lamps, fans and routines",
                   "App and voice control for lamps and appliances",
                   "Multi-pack covers several rooms"),
    "B0BDF8CVBN": ("Under-Cabinet LED Lights", "Motion-sensor light for dark counters",
                   "Dark counters and cabinets",
                   "Rechargeable bars — no wiring needed",
                   "Motion sensor lights dark counters automatically"),
    "B0CJF94M8J": ("Glass Olive Oil Sprayer", "Even mist for crispy air fryer food",
                   "Air fryer fries and roasting",
                   "Fine mist coats food evenly, no oil puddles",
                   "Sprays and pours from one glass bottle"),
    "B07P6G5L35": ("Rotary Cheese Grater", "A whole block shredded in seconds",
                   "Pasta, pizza and taco nights",
                   "Crank handle keeps fingers away from blades",
                   "Suction base holds steady while you shred"),
    "B00DDXWFY0": ("Electric Egg Cooker", "Perfect eggs, zero pot-watching",
                   "Breakfast and meal prep",
                   "Steam cooks eggs to the doneness you set",
                   "Auto shut-off and shells that peel cleanly"),
    "B0BZ7ZDVRW": ("Candle Warmer Lamp", "Candle scent without the flame",
                   "Cozy corners and gifting",
                   "Melts wax evenly for longer-lasting scent",
                   "Dimmer and timer for safe, flameless glow"),
    "B0C2F8TBG8": ("Cordless Portable Blender", "Smoothies anywhere, no cord",
                   "Gym, desk and travel smoothies",
                   "Blends ice and frozen fruit in seconds",
                   "Leakproof sip lid, charges over USB-C"),
    "B0C81622D1": ("Clear Fridge Bins", "See everything, waste less food",
                   "Holiday fridges and weekly resets",
                   "Clear stackable bins with handles and lids",
                   "One bin per category ends the fridge hunt"),
    "B08BS7RYM8": ("Glass Meal Prep Containers", "Leftovers you can actually see",
                   "Meal prep and holiday leftovers",
                   "Borosilicate glass with locking leak-proof lids",
                   "Stacks into one calm tower in the fridge"),
    "B0CYZW6NZJ": ("Over-Toilet Storage Shelf", "Four tiers from the wall nobody uses",
                   "Small bathrooms short on storage",
                   "Freestanding frame — no drilling or wall anchors",
                   "Adjustable shelves fit towels and tall bottles"),
    "B0875SB5XM": ("Adhesive Shower Caddies", "Bottles off the tub edge, no drilling",
                   "Renters and small showers",
                   "Adhesive shelves bond to tile, glass or marble",
                   "Clear acrylic resists rust and wipes clean"),
    "B0D2XP1BLB": ("Countertop Organizer", "One home for every daily bottle",
                   "Crowded vanity counters",
                   "Two tiers plus drawers for small items",
                   "Keeps daily bottles visible, clutter hidden"),
    "B0C3R76MWB": ("Bamboo Shoe Rack", "Daily shoes in one pair's footprint",
                   "Small entryways with a floor pile",
                   "Narrow 3-tier bamboo rack fits beside the door",
                   "Stackable tiers hold the daily rotation"),
    "B07NTF5N9Q": ("5-Hook Coat Rack", "Coats off the chair, by the door",
                   "Entryways short on coat space",
                   "Five flip-down pegs fold flat when empty",
                   "Rated for daily coats, bags and guest coats"),
    "B0B715XDG1": ("Key & Mail Holder", "Keys and mail land in ten seconds",
                   "Lost keys and scattered mail",
                   "Six hooks plus a storage drawer in one unit",
                   "One landing spot for keys, mail and sunglasses"),
    "B01D58DRVC": ("Over-Door Organizer", "Free storage on the back of a door",
                   "Renters and tiny entryways",
                   "24 clear pockets, no drilling needed",
                   "Gloves, leashes and bags visible at a glance"),
    "B08YX4FBN3": ("Monitor Stand Riser", "A second floor for a small desk",
                   "Small desks and laptop setups",
                   "Raises the screen toward eye level",
                   "Organizer tray and side caddies hold daily tools"),
    "B08KXKVT4K": ("Clear Drawer Organizers", "Sort the drawer you can see into",
                   "Desk, bathroom and kitchen drawers",
                   "25 clear trays in four sizes mix and match",
                   "See every supply before you buy duplicates"),
}

# Homepage card benefit subtitles + article hero alt text.
CARD_BENEFIT = {
    "small-kitchen-storage-ideas": "Double your space without a remodel",
    "small-pantry-organization": "9 fixes for a tiny pantry",
    "kitchen-gadgets-that-save-time": "Worth the drawer space",
    "under-sink-organization-ideas": "Tame the messiest cabinet",
    "small-space-organization": "12 upgrades for under-500-sq-ft living",
    "best-air-fryer-for-small-kitchen": "Crispy meals, counter space saved",
    "small-kitchen-appliances-home-electronics": "Small appliances, big jobs",
    "home-coffee-station-ideas": "A café corner in one counter",
    "holiday-hosting-small-kitchen": "6 space-saving moves for party week",
    "viral-kitchen-gadgets-everyday": "Craze gadgets that earn daily use",
    "fridge-organization-ideas": "Bins and zones that end the hunt",
    "small-bathroom-storage-ideas": "Double your bathroom storage, no remodel",
    "meal-prep-for-beginners": "Five weekday lunches, one Sunday session",
    "entryway-organization-ideas": "A drop zone that ends shoe chaos",
    "desk-organization-ideas": "Cable chaos to calm in 15 minutes",
    "january-reset-organization-ideas": "Declutter one space a day",
    "laundry-room-organization-ideas": "Sort first, wash faster",
    "closet-and-drawer-organizers": "The January reset starts in one drawer",
    "small-kitchen-organization-ideas": "The fridge and counter reset checklist",
    "bathroom-organization-reset-ideas": "Use the wall, not the floor",
    "small-entryway-ideas": "A landing zone that stops the pile",
}

HERO_ALT = {
    "small-kitchen-storage-ideas": "Small kitchen storage ideas: baskets and shelves using vertical wall space",
    "small-pantry-organization": "Small pantry organization with clear labeled containers for staples",
    "kitchen-gadgets-that-save-time": "Time-saving kitchen gadgets laid out for small kitchen meal prep",
    "under-sink-organization-ideas": "Under-sink organization with a two-tier pull-out organizer",
    "small-space-organization": "Small space organization in a cozy studio apartment corner",
    "best-air-fryer-for-small-kitchen": "Compact air fryer for a small kitchen with crispy fries",
    "small-kitchen-appliances-home-electronics": "Small kitchen appliances and home electronics for small spaces",
    "home-coffee-station-ideas": "Home coffee station ideas: a small coffee bar corner with frother, kettle, canisters and hanging mugs",
    "holiday-hosting-small-kitchen": "Holiday hosting in a small kitchen: clear counters, a serving board with snacks and glasses, and a garland over the backsplash",
    "viral-kitchen-gadgets-everyday": "Viral kitchen gadgets in daily use: an olive oil sprayer misting air fryer fries, a rotary cheese grater and a steaming egg cooker on a bright small kitchen counter",
    "fridge-organization-ideas": "Fridge organization ideas: clear bins, a lazy susan turntable and stacked glass meal prep containers inside an open refrigerator",
    "small-bathroom-storage-ideas": "Small bathroom storage ideas: an over-toilet shelf with towels and baskets, a countertop organizer by the sink and clear shower caddy shelves",
    "meal-prep-for-beginners": "Meal prep for beginners: stacked glass meal prep containers with chicken, rice and vegetables beside a vegetable chopper and kitchen scale",
    "entryway-organization-ideas": "Entryway organization ideas: a wall hook rail with coats, a slim shoe cabinet and a catchall tray in a small bright entryway",
    "desk-organization-ideas": "Desk organization ideas: a tidy small desk with a cable management box hiding the power strip, a monitor riser with storage underneath and clear drawer trays",
    "january-reset-organization-ideas": "January reset organization ideas: clear pantry containers with labels on wooden shelves, pasta being decanted into a glass jar",
    "laundry-room-organization-ideas": "Laundry room organization ideas: a three-section laundry basket sorter beside a washing machine in a small laundry corner",
    "closet-and-drawer-organizers": "Closet and drawer organizers: clear trays and dividers in a tidy closet drawer with folded clothes",
    "small-kitchen-organization-ideas": "Small kitchen organization: clear fridge bins, a lazy susan turntable and meal prep containers in an open refrigerator beside a tidy counter",
    "bathroom-organization-reset-ideas": "Bathroom organization reset: an over-toilet shelf with towels and baskets and a hand placing a basket in a bright small bathroom",
    "small-entryway-ideas": "Small entryway ideas: a wall hook rail with coats above a slim bamboo shoe rack and key bowl in a bright small entryway",
}

TRUST_ROW = ("Real products checked on Amazon &bull; Updated December 2026 "
             "&bull; No sponsored placements")
AFFILIATE_NOTE = "Affiliate links — we may earn a commission at no extra cost to you."


def inline(text):
    """Escape HTML then apply **bold**."""
    text = html.escape(text.strip())
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    return text


def parse_article(path):
    with open(path, encoding="utf-8") as f:
        lines = f.read().splitlines()
    slug, meta, title = None, None, None
    blocks = []  # (kind, payload)
    para = []
    pending_amazon = None
    in_faq = False
    skip_related = False

    def flush_para():
        nonlocal para
        if para:
            blocks.append(("p", " ".join(para)))
            para = []

    for raw in lines:
        line = raw.rstrip()
        if line.startswith("Slug:"):
            slug = line.split(":", 1)[1].strip()
            continue
        if line.startswith("Meta description:"):
            meta = line.split(":", 1)[1].strip()
            continue
        if line.startswith("> Disclosure:"):
            continue  # replaced with verbatim §8 box
        if line.startswith("# "):
            flush_para()
            title = line[2:].strip()
            continue
        if line.startswith("## "):
            flush_para()
            heading = line[3:].strip()
            if heading == "Related Upgrades":
                skip_related = True
                continue
            in_faq = heading == "Frequently Asked Questions"
            blocks.append(("h2", heading))
            continue
        if skip_related:
            continue
        m = re.match(r"\[AMAZON LINK:\s*(.+)\]\s*$", line.strip())
        if m:
            flush_para()
            pending_amazon = m.group(1).strip()
            continue
        if pending_amazon is not None:
            if line.strip() == "":
                continue
            # the "Check price on Amazon" line
            blocks.append(("amazon", pending_amazon))
            pending_amazon = None
            continue
        if line.strip() == "":
            flush_para()
            continue
        if in_faq and re.match(r"\*\*.+\*\*\s*$", line.strip()):
            flush_para()
            blocks.append(("h3", line.strip().strip("*")))
            continue
        para.append(line.strip())
    flush_para()
    return slug, meta, title, blocks


def parse_amazon(payload):
    """Return (product_type, url, asin) for an amazon block payload."""
    if " | http" in payload:
        ptype, url = payload.rsplit(" | ", 1)
        url = url.strip()
    else:
        ptype, url = payload, "#"
    m = re.search(r"/dp/([A-Z0-9]{10})", url)
    return ptype.strip(), url, (m.group(1) if m else None)


def price_button(url, label="Check Price on Amazon"):
    return (f'<a class="btn-price" href="{html.escape(url, quote=True)}" '
            'target="_blank" rel="nofollow sponsored noopener">'
            f"{label}</a>")


def product_card(payload, is_top_pick):
    ptype, url, asin = parse_amazon(payload)
    info = PRODUCT_INFO.get(asin)
    esc_url = html.escape(url, quote=True)
    out = [f"      <!-- AMAZON LINK: {html.escape(ptype)} -->"]
    if info is None:  # fallback: plain button (should not happen)
        out.append(f'      <p class="amazon-link">{price_button(url)}</p>')
        return "\n".join(out)
    short, benefit, _best_for, why1, why2 = info
    img = f"assets/product-{asin}.jpg"
    alt = html.escape(f"{short} for small homes: {benefit.lower()}", quote=True)
    ribbon = ('<span class="ribbon" aria-label="Top pick">&#9733; Top Pick</span>'
              if is_top_pick else "")
    note = (f'\n          <p class="affiliate-note">{AFFILIATE_NOTE}</p>'
            if is_top_pick else "")
    out.append(f"""      <div class="product-card">
        <a class="product-media" href="{esc_url}" target="_blank" rel="nofollow sponsored noopener" aria-label="{html.escape(short, quote=True)} on Amazon">
          {ribbon}<img src="{img}" alt="{alt}" width="800" height="600" loading="lazy">
        </a>
        <div class="product-body">
          <p class="product-benefit">{html.escape(benefit)}</p>
          <p class="why-label">Why we picked it</p>
          <ul class="why-list">
            <li>{html.escape(why1)}</li>
            <li>{html.escape(why2)}</li>
          </ul>
          {price_button(url)}{note}
        </div>
      </div>""")
    return "\n".join(out)


def quick_pick_table(blocks):
    """Quick-pick comparison near the top: product, best for, price link."""
    rows = []
    for kind, payload in blocks:
        if kind != "amazon":
            continue
        _ptype, url, asin = parse_amazon(payload)
        info = PRODUCT_INFO.get(asin)
        if info is None:
            continue
        short, _benefit, best_for, _w1, _w2 = info
        esc_url = html.escape(url, quote=True)
        alt = html.escape(short, quote=True)
        rows.append(f"""        <div class="qp-row">
          <a class="qp-thumb" href="{esc_url}" target="_blank" rel="nofollow sponsored noopener"><img src="assets/product-{asin}.jpg" alt="{alt}" width="800" height="600" loading="lazy"></a>
          <div class="qp-text">
            <span class="qp-name">{html.escape(short)}</span>
            <span class="qp-best">Best for: {html.escape(best_for)}</span>
          </div>
          {price_button(url, "Check Price")}
        </div>""")
    if not rows:
        return ""
    return f"""      <section class="quick-picks" aria-label="Quick picks">
        <h2>Quick Picks</h2>
{chr(10).join(rows)}
        <p class="affiliate-note">{AFFILIATE_NOTE}</p>
      </section>"""


def sticky_bar(blocks, slug):
    """Mobile sticky bar for the article's top product (dismissible)."""
    for kind, payload in blocks:
        if kind != "amazon":
            continue
        _ptype, url, asin = parse_amazon(payload)
        info = PRODUCT_INFO.get(asin)
        if info is None:
            return ""
        short, benefit, _bf, _w1, _w2 = info
        esc_url = html.escape(url, quote=True)
        return f"""      <div class="sticky-bar" id="sticky-bar" role="complementary" aria-label="Top pick">
        <a class="sticky-thumb" href="{esc_url}" target="_blank" rel="nofollow sponsored noopener"><img src="assets/product-{asin}.jpg" alt="{html.escape(short, quote=True)}" width="800" height="600" loading="lazy"></a>
        <span class="sticky-text"><strong>{html.escape(short)}</strong><small>{html.escape(benefit)}</small></span>
        {price_button(url, "Check Price")}
        <button class="sticky-close" type="button" aria-label="Dismiss">&times;</button>
      </div>
      <script>
      (function() {{
        var bar = document.getElementById('sticky-bar');
        var key = 'shu-bar-{slug}';
        try {{ if (sessionStorage.getItem(key)) {{ bar.remove(); return; }} }} catch (e) {{}}
        document.body.classList.add('has-sticky-bar');
        bar.querySelector('.sticky-close').addEventListener('click', function() {{
          bar.remove();
          document.body.classList.remove('has-sticky-bar');
          try {{ sessionStorage.setItem(key, '1'); }} catch (e) {{}}
        }});
      }})();
      </script>"""
    return ""


def render_blocks(blocks):
    out = []
    seen_amazon = 0
    for kind, payload in blocks:
        if kind == "h2":
            out.append(f"      <h2>{inline(payload)}</h2>")
        elif kind == "h3":
            out.append(f"      <h3>{inline(payload)}</h3>")
        elif kind == "amazon":
            out.append(product_card(payload, is_top_pick=(seen_amazon == 0)))
            seen_amazon += 1
        else:
            out.append(f"      <p>{inline(payload)}</p>")
    return "\n".join(out)


def render_article_body(blocks):
    """Body blocks with the quick-pick table after the first paragraph."""
    parts = []
    seen_amazon = 0
    inserted = False
    for kind, payload in blocks:
        if kind == "h2":
            parts.append(f"      <h2>{inline(payload)}</h2>")
        elif kind == "h3":
            parts.append(f"      <h3>{inline(payload)}</h3>")
        elif kind == "amazon":
            parts.append(product_card(payload, is_top_pick=(seen_amazon == 0)))
            seen_amazon += 1
        else:
            parts.append(f"      <p>{inline(payload)}</p>")
            if not inserted:
                qp = quick_pick_table(blocks)
                if qp:
                    parts.append(qp)
                inserted = True
    return "\n".join(parts)


def page_shell(title, meta, body_html, active=""):
    nav_home = ' class="active"' if active == "home" else ""
    nav_about = ' class="active"' if active == "about" else ""
    nav_contact = ' class="active"' if active == "contact" else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="p:domain_verify" content="f03f49ab9e8401f1290d82fda34c5ca6"/>
  <title>{html.escape(title)} | Small Home Upgrades</title>
  <meta name="description" content="{html.escape(meta)}">
  <link rel="stylesheet" href="style.css">
  <link rel="icon" type="image/png" href="assets/logo.png">
</head>
<body>
  <header class="site-header">
    <a class="brand" href="index.html">
      <img src="assets/logo.png" alt="Small Home Upgrades logo" width="44" height="44">
      <span>Small Home Upgrades</span>
    </a>
    <nav class="site-nav" aria-label="Main">
      <a href="index.html"{nav_home}>Home</a>
      <a href="about.html"{nav_about}>About</a>
      <a href="disclosure.html">Disclosure</a>
      <a href="contact.html"{nav_contact}>Contact</a>
    </nav>
  </header>
  <main class="content">
{body_html}
  </main>
  <footer class="site-footer">
    <p>Small Home Upgrades shares practical ideas for small kitchens and small homes.</p>
    <p>As an Amazon Associate I earn from qualifying purchases. See our
      <a href="disclosure.html">affiliate disclosure</a> for details.</p>
    <p><a href="about.html">About</a> · <a href="disclosure.html">Disclosure</a> · <a href="contact.html">Contact</a></p>
    <p class="copyright">&copy; 2026 Small Home Upgrades</p>
  </footer>
</body>
</html>
"""


def build():
    os.makedirs(os.path.join(SITE, "assets"), exist_ok=True)
    shutil.copy(os.path.join(BASE, "profile-logo.png"),
                os.path.join(SITE, "assets", "logo.png"))

    articles = []
    for i in range(1, 22):
        path = os.path.join(ART_DIR, f"article-{i:02d}.md")
        slug, meta, title, blocks = parse_article(path)
        TITLES[slug] = title
        articles.append((slug, meta, title, blocks))

    pages = []
    for slug, meta, title, blocks in articles:
        related_items = "\n".join(
            f'        <li><a href="{r}.html">{html.escape(TITLES[r])}</a></li>'
            for r in RELATED[slug]
        )
        body = f"""    <article>
      <h1>{html.escape(title)}</h1>
      <p class="updated">Last updated: {UPDATED}</p>
      <p class="disclosure">{DISCLOSURE_ARTICLE}</p>
      <figure class="article-hero">
        <img src="assets/hero-{slug}.jpg" alt="{html.escape(HERO_ALT.get(slug, title), quote=True)}" width="1200" height="675" fetchpriority="high">
      </figure>
      <p class="trust-row">{TRUST_ROW}</p>
{render_article_body(blocks)}
      <h2>Related Upgrades</h2>
      <ul class="related">
{related_items}
      </ul>
{sticky_bar(blocks, slug)}
    </article>"""
        with open(os.path.join(SITE, f"{slug}.html"), "w", encoding="utf-8") as f:
            f.write(page_shell(title, meta, body))
        pages.append(f"{slug}.html")

    # Homepage
    cards = "\n".join(
        f"""      <article class="card">
        <a class="card-media" href="{slug}.html" aria-label="{html.escape(title, quote=True)}">
          <img src="assets/hero-{slug}.jpg" alt="{html.escape(HERO_ALT.get(slug, title), quote=True)}" width="1200" height="675" loading="lazy">
        </a>
        <div class="card-body">
          <h2><a href="{slug}.html">{html.escape(title)}</a></h2>
          <p class="card-benefit">{html.escape(CARD_BENEFIT.get(slug, ""))}</p>
          <p>{html.escape(meta)}</p>
          <p><a class="read-more" href="{slug}.html">Read more &rarr;</a></p>
        </div>
      </article>"""
        for slug, meta, title, _ in articles
    )
    home_body = f"""    <section class="hero">
      <figure class="hero-banner">
        <img src="assets/hero-home.jpg" alt="Warm small kitchen with organized shelves, pantry jars and compact appliances" width="1600" height="900" fetchpriority="high">
      </figure>
      <h1>Small Home Upgrades</h1>
      <p>Practical ideas for small kitchens and small homes: storage that
      creates space from thin air, gadgets that earn their drawer space, and
      budget upgrades that make tiny homes work harder — no remodel required.</p>
      <p class="hero-cta"><a class="btn-hero" href="#top-picks">Start with the top picks</a></p>
      <p class="trust-row">{TRUST_ROW}</p>
    </section>
    <section class="cards" id="top-picks">
{cards}
    </section>"""
    with open(os.path.join(SITE, "index.html"), "w", encoding="utf-8") as f:
        f.write(page_shell(
            "Small Kitchen & Small Home Ideas That Actually Work",
            "Small Home Upgrades: small kitchen storage ideas, time-saving kitchen "
            "gadgets, pantry organization and small-space upgrades for tiny homes.",
            home_body, active="home"))
    pages.append("index.html")

    # Disclosure page (convert the markdown draft)
    with open(os.path.join(ART_DIR, "DISCLOSURE-PAGE.md"), encoding="utf-8") as f:
        dlines = f.read().splitlines()
    d_meta = ""
    d_blocks = []
    para = []
    quote = []

    def dflush():
        nonlocal para
        if para:
            d_blocks.append(("p", " ".join(para)))
            para = []

    for raw in dlines:
        line = raw.rstrip()
        if line.startswith("Slug:"):
            continue
        if line.startswith("Meta description:"):
            d_meta = line.split(":", 1)[1].strip()
            continue
        if line.startswith("# "):
            continue
        if line.startswith("## "):
            dflush()
            d_blocks.append(("h2", line[3:].strip()))
            continue
        if line.startswith("> "):
            quote.append(line[2:].strip())
            continue
        if quote and line.strip() == "":
            d_blocks.append(("quote", " ".join(quote)))
            quote = []
            continue
        if line.strip() == "":
            dflush()
            continue
        para.append(line.strip())
    dflush()
    if quote:
        d_blocks.append(("quote", " ".join(quote)))

    d_html = []
    for kind, payload in d_blocks:
        if kind == "h2":
            d_html.append(f"      <h2>{inline(payload)}</h2>")
        elif kind == "quote":
            d_html.append(f'      <blockquote class="disclosure">{inline(payload)}</blockquote>')
        else:
            d_html.append(f"      <p>{inline(payload)}</p>")
    d_body = "    <article>\n      <h1>Affiliate Disclosure</h1>\n" + "\n".join(d_html) + "\n    </article>"
    with open(os.path.join(SITE, "disclosure.html"), "w", encoding="utf-8") as f:
        f.write(page_shell("Affiliate Disclosure", d_meta, d_body))
    pages.append("disclosure.html")

    # About page
    about_body = """    <article>
      <h1>About Small Home Upgrades</h1>
      <p>Small Home Upgrades is an independent site about one thing: making
      small kitchens and small homes work better without a remodel. We focus
      on the fixes that matter most in tight spaces — storage that uses
      vertical and hidden space, gadgets that save real minutes every week,
      and organization systems simple enough to maintain.</p>
      <h2>How We Choose What to Recommend</h2>
      <p>Our picks are curated recommendations, chosen against published
      criteria: usefulness in small kitchens and small homes, compact storage,
      easy cleanup, and strong, plentiful customer reviews on Amazon at the
      time of selection. We write our own descriptions based on product
      features and specifications, and we explain the criteria behind every
      pick so you can judge any listing against them. We do not claim
      hands-on testing we have not done.</p>
      <h2>How This Site Earns Money</h2>
      <p>Some links on this site are affiliate links. As an Amazon Associate
      I earn from qualifying purchases — if you buy through a link on this
      site, we may earn a small commission at no extra cost to you.
      Commissions never decide which products appear; a product earns its
      place by solving a real small-space problem well. The full details are
      on our <a href="disclosure.html">affiliate disclosure page</a>.</p>
      <h2>Start Here</h2>
      <p>New to small-space organizing? Start with our guide to
      <a href="small-kitchen-storage-ideas.html">small kitchen storage
      ideas</a>, then work through the
      <a href="small-pantry-organization.html">pantry fixes</a> and the
      <a href="small-space-organization.html">whole-home small-space
      system</a>.</p>
    </article>"""
    with open(os.path.join(SITE, "about.html"), "w", encoding="utf-8") as f:
        f.write(page_shell(
            "About",
            "About Small Home Upgrades: how our small kitchen and small home "
            "picks are chosen, and how affiliate links on this site work.",
            about_body, active="about"))
    pages.append("about.html")

    # Contact page (the disclosure page refers readers here)
    contact_body = """    <article>
      <h1>Contact Small Home Upgrades</h1>
      <p>Questions about a guide, a product pick, or how this site works?
      We are happy to explain how any recommendation was chosen.</p>
      <h2>Fastest Way to Reach Us</h2>
      <p>Message us on Pinterest: find <strong>Small Home Upgrades</strong>
      on Pinterest and send a message from any pin or from our profile.
      Pinterest is where we publish every guide first, so it is the inbox
      we check most often.</p>
      <h2>What to Include</h2>
      <p>To help us answer quickly, mention the guide or product you are
      asking about and what you would like to know — for example, whether a
      pick suits a rental kitchen, a very small counter, or a tight budget.</p>
      <h2>About Affiliate Links</h2>
      <p>If your question is about how this site earns money, our
      <a href="disclosure.html">affiliate disclosure page</a> explains it in
      full. In short: as an Amazon Associate I earn from qualifying
      purchases, at no extra cost to you, and commissions never decide
      which products appear on this site.</p>
      <h2>Product Questions</h2>
      <p>For questions about an order, delivery, or a product you bought,
      please contact Amazon or the seller directly — we do not sell
      products or handle orders on this site.</p>
    </article>"""
    with open(os.path.join(SITE, "contact.html"), "w", encoding="utf-8") as f:
        f.write(page_shell(
            "Contact",
            "Contact Small Home Upgrades: questions about our small kitchen "
            "guides, product picks, or affiliate disclosure.",
            contact_body, active="contact"))
    pages.append("contact.html")

    # sitemap + robots (placeholder domain; update at deploy)
    urls = ["", "about.html", "disclosure.html", "contact.html"] + [f"{s}.html" for s, _, _, _ in articles]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u in urls:
        sm.append(f"  <url><loc>{SITE_URL}/{u}</loc><lastmod>2026-12-03</lastmod></url>")
    sm.append("</urlset>")
    with open(os.path.join(SITE, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write("\n".join(sm) + "\n")
    with open(os.path.join(SITE, "robots.txt"), "w", encoding="utf-8") as f:
        f.write(f"User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}/sitemap.xml\n")

    print("Built pages:", ", ".join(sorted(pages)))
    for slug, meta, title, blocks in articles:
        n_amazon = sum(1 for k, _ in blocks if k == "amazon")
        print(f"  {slug}: {n_amazon} amazon slots, {len(blocks)} blocks")


if __name__ == "__main__":
    build()
