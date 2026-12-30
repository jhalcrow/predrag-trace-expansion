"""
Generate crisp, publication-quality SVG figures for Predrag Cvitanovic's
2026-12-30 "Walkabout on square lattice" trace-expansion notes (Pages 1-4),
plus a companion mathematical verification figure comparing infinite Z^2,
finite [2x1]_0 torus, and finite [2x1]_1 checkerboard torus.
"""
import math
import os

OUT_DIR = r"C:\Users\jonat\.gemini\antigravity\scratch\predrag-trace-expansion\figs"
os.makedirs(OUT_DIR, exist_ok=True)

# ChaosBook-inspired clean publication palette
INK = "#1b1f24"
MUTED = "#57606a"
GOLD = "#dfc774"       # Root / site 00 (matches Predrag's warm olive-gold shading)
GOLD_STROKE = "#1b1f24"
BLUE = "#d6e6f5"       # Site 10 in companion verification diagram
BLUE_STROKE = "#1f4e79"
RED = "#c62828"        # Temporal step U (-r_2), matches Predrag's crimson pencil
PANEL_BG = "#fafbfc"
PANEL_BORDER = "#d0d7de"

FONT_SERIF = "'STIX Two Text', 'Cambria Math', 'Times New Roman', Georgia, serif"
FONT_SANS = "'Segoe UI', 'Helvetica Neue', Arial, sans-serif"


def svg_header(w, h, desc=""):
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{desc}">
  <defs>
    <!-- Crisp open-chevron / dart arrowheads placed mid-edge or at endpoints -->
    <pattern id="rootHatch" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(28)">
      <rect width="5" height="5" fill="{GOLD}"/>
      <line x1="0" y1="0" x2="0" y2="5" stroke="#b59a3e" stroke-width="1.1" stroke-opacity="0.55"/>
    </pattern>
  </defs>
'''


def arrow_head(cx, cy, angle_deg, color=INK, size=10.5):
    """Draw a sleek, filled dart arrowhead centered at (cx, cy) pointing along angle_deg."""
    rad = math.radians(angle_deg)
    # Tip forward by 0.55*size, wings back by 0.55*size and out by 0.42*size, notch back by 0.25*size
    pts = [
        (0.60 * size, 0.0),
        (-0.52 * size, -0.44 * size),
        (-0.26 * size, 0.0),
        (-0.52 * size, 0.44 * size),
    ]
    c, s = math.cos(rad), math.sin(rad)
    transformed = [f"{cx + x * c - y * s:.2f},{cy + x * s + y * c:.2f}" for x, y in pts]
    return f'  <polygon points="{" ".join(transformed)}" fill="{color}"/>\n'


def straight_edge(x1, y1, x2, y2, r1=20, r2=20, color=INK, dashed=False,
                  arrow_dir="forward", arrow_pos=0.52, stroke_w=2.2, arrow_size=11.0):
    """Draw a straight line between two circles of radii r1, r2 with a mid-edge arrowhead."""
    dx, dy = x2 - x1, y2 - y1
    dist = math.hypot(dx, dy)
    ux, uy = dx / dist, dy / dist
    sx, sy = x1 + ux * r1, y1 + uy * r1
    ex, ey = x2 - ux * r2, y2 - uy * r2
    dash_attr = ' stroke-dasharray="6.5,5.0" stroke-linecap="round"' if dashed else ' stroke-linecap="round"'
    out = f'  <line x1="{sx:.2f}" y1="{sy:.2f}" x2="{ex:.2f}" y2="{ey:.2f}" stroke="{color}" stroke-width="{stroke_w}"{dash_attr}/>\n'
    if arrow_dir is not None:
        mx = sx + (ex - sx) * arrow_pos
        my = sy + (ey - sy) * arrow_pos
        ang = math.degrees(math.atan2(dy, dx))
        if arrow_dir == "reverse":
            ang += 180.0
        out += arrow_head(mx, my, ang, color=color, size=arrow_size)
    return out


def quad_arc(x1, y1, cx, cy, x2, y2, color=INK, dashed=False,
             arrow_dir="forward", arrow_t=0.5, stroke_w=2.2, arrow_size=11.0):
    """Draw a quadratic Bezier arc M(x1,y1) Q(cx,cy) (x2,y2) with mid-curve arrowhead."""
    dash_attr = ' stroke-dasharray="6.5,4.8" stroke-linecap="round"' if dashed else ' stroke-linecap="round"'
    out = f'  <path d="M {x1:.2f} {y1:.2f} Q {cx:.2f} {cy:.2f} {x2:.2f} {y2:.2f}" fill="none" stroke="{color}" stroke-width="{stroke_w}"{dash_attr}/>\n'
    if arrow_dir is not None:
        t = arrow_t
        mt = 1.0 - t
        px = mt * mt * x1 + 2 * mt * t * cx + t * t * x2
        py = mt * mt * y1 + 2 * mt * t * cy + t * t * y2
        tx = 2 * mt * (cx - x1) + 2 * t * (x2 - cx)
        ty = 2 * mt * (cy - y1) + 2 * t * (y2 - cy)
        ang = math.degrees(math.atan2(ty, tx))
        if arrow_dir == "reverse":
            ang += 180.0
        out += arrow_head(px, py, ang, color=color, size=arrow_size)
    return out


def circle_node(cx, cy, r=20, label="", fill="#ffffff", stroke=INK, stroke_w=2.2,
                font_size=19, italic=True, hatched=False):
    fill_val = "url(#rootHatch)" if hatched else fill
    out = f'  <circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" fill="{fill_val}" stroke="{stroke}" stroke-width="{stroke_w}"/>\n'
    if label:
        style = "italic" if italic else "normal"
        out += (f'  <text x="{cx:.2f}" y="{cy + font_size * 0.34:.2f}" text-anchor="middle" '
                f'font-family="{FONT_SERIF}" font-size="{font_size}" font-style="{style}" fill="{INK}">{label}</text>\n')
    return out


def ellipse_node(cx, cy, rx=25, ry=19, label="", fill="#ffffff", stroke=INK, stroke_w=2.1,
                 font_size=17, italic=True):
    out = f'  <ellipse cx="{cx:.2f}" cy="{cy:.2f}" rx="{rx:.2f}" ry="{ry:.2f}" fill="{fill}" stroke="{stroke}" stroke-width="{stroke_w}"/>\n'
    if label:
        style = "italic" if italic else "normal"
        out += (f'  <text x="{cx:.2f}" y="{cy + font_size * 0.34:.2f}" text-anchor="middle" '
                f'font-family="{FONT_SERIF}" font-size="{font_size}" font-style="{style}" fill="{INK}">{label}</text>\n')
    return out


def self_loop(cx, cy, r=19, loop_h=54, loop_w=34, direction="down", color=RED,
              dashed=True, stroke_w=2.2, arrow_size=10.5, clockwise=True):
    """Draw a smooth teardrop self-loop attached to a node of radius r."""
    dash_attr = ' stroke-dasharray="6.0,4.5" stroke-linecap="round"' if dashed else ' stroke-linecap="round"'
    if direction == "down":
        ang1, ang2 = math.radians(62), math.radians(118)
        sx, sy = cx + r * math.cos(ang1), cy + r * math.sin(ang1)
        ex, ey = cx + r * math.cos(ang2), cy + r * math.sin(ang2)
        c1x, c1y = cx + loop_w, cy + r + loop_h
        c2x, c2y = cx - loop_w, cy + r + loop_h
        # At t=0.5 on symmetric cubic: bottom apex
        bx = 0.125 * sx + 0.375 * c1x + 0.375 * c2x + 0.125 * ex
        by = 0.125 * sy + 0.375 * c1y + 0.375 * c2y + 0.125 * ey
        ang = 180.0 if clockwise else 0.0
    else:  # up
        ang1, ang2 = math.radians(-118), math.radians(-62)
        sx, sy = cx + r * math.cos(ang1), cy + r * math.sin(ang1)
        ex, ey = cx + r * math.cos(ang2), cy + r * math.sin(ang2)
        c1x, c1y = cx - loop_w, cy - r - loop_h
        c2x, c2y = cx + loop_w, cy - r - loop_h
        bx = 0.125 * sx + 0.375 * c1x + 0.375 * c2x + 0.125 * ex
        by = 0.125 * sy + 0.375 * c1y + 0.375 * c2y + 0.125 * ey
        ang = 0.0 if clockwise else 180.0
    out = (f'  <path d="M {sx:.2f} {sy:.2f} C {c1x:.2f} {c1y:.2f}, {c2x:.2f} {c2y:.2f}, {ex:.2f} {ey:.2f}" '
           f'fill="none" stroke="{color}" stroke-width="{stroke_w}"{dash_attr}/>\n')
    out += arrow_head(bx, by, ang, color=color, size=arrow_size)
    return out


# =====================================================================
# FIGURE 1: Page 1 - Reaction-diffusion hopping vertex K
# =====================================================================
def make_fig1():
    w, h = 640, 275
    s = svg_header(w, h, "Reaction-diffusion hopping vertex K: hop left L, hop right R, step up in time U")

    cx, cy = 330, 88
    lx, ly = 190, 88
    rx, ry = 470, 88
    ux, uy = 330, 200

    # K = label (calligraphic script K matching ChaosBook \Hops = \mathcal{K})
    s += (f'  <text x="92" y="{cy + 10}" text-anchor="middle" font-family="{FONT_SERIF}" '
          f'font-size="31" fill="{INK}">&#x1D4A6;</text>\n')
    s += (f'  <text x="130" y="{cy + 8}" text-anchor="middle" font-family="{FONT_SERIF}" '
          f'font-size="26" fill="{INK}">=</text>\n')

    # Edges
    s += straight_edge(cx, cy, lx, ly, r1=21, r2=21, color=INK, dashed=False, arrow_dir="forward", arrow_pos=0.50, stroke_w=2.4, arrow_size=12)
    s += straight_edge(cx, cy, rx, ry, r1=21, r2=21, color=INK, dashed=False, arrow_dir="forward", arrow_pos=0.50, stroke_w=2.4, arrow_size=12)
    s += straight_edge(cx, cy, ux, uy, r1=21, r2=21, color=RED, dashed=True, arrow_dir="forward", arrow_pos=0.52, stroke_w=2.4, arrow_size=12)

    # Nodes
    s += circle_node(cx, cy, r=21, label="", hatched=True, stroke_w=2.4)
    s += circle_node(lx, ly, r=21, label="L", stroke_w=2.3, font_size=21)
    s += circle_node(rx, ry, r=21, label="R", stroke_w=2.3, font_size=21)
    s += circle_node(ux, uy, r=21, label="U", stroke_w=2.3, font_size=21)

    # Annotations (matching Predrag's Page 1 labels + subtle operator weights)
    s += (f'  <text x="{lx}" y="{ly + 48}" text-anchor="middle" font-family="{FONT_SERIF}" '
          f'font-size="19" fill="{INK}">hop left</text>\n')
    s += (f'  <text x="{lx}" y="{ly + 70}" text-anchor="middle" font-family="{FONT_SERIF}" '
          f'font-size="15" fill="{MUTED}">(<tspan font-style="italic">a</tspan>/2)&#x2009;'
          f'<tspan font-family="{FONT_SANS}" font-weight="600">r</tspan>'
          f'<tspan dy="4" font-size="11">1</tspan><tspan dy="-9" dx="-4" font-size="11">&#x2212;1</tspan></text>\n')

    s += (f'  <text x="{rx + 85}" y="{ry + 6}" text-anchor="middle" font-family="{FONT_SERIF}" '
          f'font-size="19" fill="{INK}">hop right</text>\n')
    s += (f'  <text x="{rx + 85}" y="{ry + 28}" text-anchor="middle" font-family="{FONT_SERIF}" '
          f'font-size="15" fill="{MUTED}">(<tspan font-style="italic">a</tspan>/2)&#x2009;'
          f'<tspan font-family="{FONT_SANS}" font-weight="600">r</tspan>'
          f'<tspan dy="4" font-size="11">1</tspan></text>\n')

    s += (f'  <text x="{ux}" y="{uy + 48}" text-anchor="middle" font-family="{FONT_SERIF}" '
          f'font-size="19" fill="{INK}">step up in time</text>\n')
    s += (f'  <text x="{ux + 24}" y="{(cy + uy) / 2 + 5}" text-anchor="start" font-family="{FONT_SERIF}" '
          f'font-size="16" fill="{RED}">&#x2212;&#x2009;'
          f'<tspan font-family="{FONT_SANS}" font-weight="600">r</tspan>'
          f'<tspan dy="4" font-size="11">2</tspan></text>\n')

    # Root site subtle label
    s += (f'  <text x="{cx}" y="{cy - 32}" text-anchor="middle" font-family="{FONT_SERIF}" '
          f'font-size="15" fill="{MUTED}"><tspan font-style="italic">z</tspan> = 00</text>\n')

    s += "</svg>\n"
    with open(os.path.join(OUT_DIR, "fig1_vertex.svg"), "w", encoding="utf-8") as f:
        f.write(s)


# =====================================================================
# FIGURE 2: Page 2 - Rooted directed ternary walk tree
# =====================================================================
def make_fig2():
    w, h = 880, 475
    s = svg_header(w, h, "Rooted directed ternary tree generating all 3^h lattice walks")

    rx, ry = 425, 68
    y1 = 182
    y2 = 322
    l1_xs = [165, 425, 685]
    l1_labels = ["L", "U", "R"]
    l2_offsets = [-82, 0, 82]
    l2_prefixes = ["L", "U", "R"]  # prepended on the left: LL, UL, RL, ...

    # Top annotations
    s += (f'  <text x="150" y="54" text-anchor="middle" font-family="{FONT_SERIF}" '
          f'font-size="16" font-style="italic" fill="{MUTED}">(root at <tspan font-style="italic">z</tspan> = 00; sum over <tspan font-style="italic">z</tspan>&#x2080; &#x2208; &#x1D538;)</text>\n')
    # Curved pointer from d_00^{-1} to root
    s += (f'  <path d="M 505 48 C 488 42, 474 62, 456 58" fill="none" stroke="{INK}" stroke-width="1.6"/>\n')
    s += arrow_head(454, 58, 192, color=INK, size=8.5)
    s += (f'  <text x="515" y="54" text-anchor="start" font-family="{FONT_SERIF}" '
          f'font-size="21" fill="{INK}"><tspan font-style="italic">d</tspan>'
          f'<tspan dy="6" dx="1" font-size="13">00</tspan><tspan dy="-15" dx="-12" font-size="13">&#x2212;1</tspan></text>\n')
    s += (f'  <text x="745" y="54" text-anchor="middle" font-family="{FONT_SERIF}" '
          f'font-size="21" fill="{INK}"># walks = 3<tspan dy="-8" font-size="14" font-style="italic">h</tspan></text>\n')

    # Right-margin level counts
    s += f'  <text x="838" y="{ry + 7}" text-anchor="middle" font-family="{FONT_SERIF}" font-size="19" fill="{MUTED}">1</text>\n'
    s += f'  <text x="838" y="{y1 + 7}" text-anchor="middle" font-family="{FONT_SERIF}" font-size="20" fill="{INK}">3</text>\n'
    s += f'  <text x="838" y="{y2 + 7}" text-anchor="middle" font-family="{FONT_SERIF}" font-size="20" fill="{INK}">9</text>\n'
    for dy_dot in [365, 381, 397]:
        s += f'  <circle cx="838" cy="{dy_dot}" r="2.2" fill="{INK}"/>\n'

    # Draw Level 0 -> Level 1 edges
    for i, x1 in enumerate(l1_xs):
        if i == 0:  # Left branch: reversed black arrow (r_1^{-1})
            s += straight_edge(rx, ry, x1, y1, r1=20, r2=20, color=INK, dashed=False, arrow_dir="reverse", arrow_pos=0.48, stroke_w=2.2, arrow_size=11.5)
        elif i == 1:  # Middle branch: crimson dashed downward (-r_2)
            s += straight_edge(rx, ry, x1, y1, r1=20, r2=20, color=RED, dashed=True, arrow_dir="forward", arrow_pos=0.52, stroke_w=2.2, arrow_size=11.5)
        else:  # Right branch: forward black arrow (r_1)
            s += straight_edge(rx, ry, x1, y1, r1=20, r2=20, color=INK, dashed=False, arrow_dir="forward", arrow_pos=0.52, stroke_w=2.2, arrow_size=11.5)

    # Draw Level 1 -> Level 2 edges and Level 2 -> Level 3 stubs
    l2_nodes = []
    for p_idx, x1 in enumerate(l1_xs):
        p_lbl = l1_labels[p_idx]
        for c_idx, dx in enumerate(l2_offsets):
            x2 = x1 + dx
            lbl = l2_prefixes[c_idx] + p_lbl
            l2_nodes.append((x2, y2, lbl))
            if c_idx == 0:
                s += straight_edge(x1, y1, x2, y2, r1=20, r2=21, color=INK, dashed=False, arrow_dir="reverse", arrow_pos=0.48, stroke_w=2.0, arrow_size=10.5)
            elif c_idx == 1:
                s += straight_edge(x1, y1, x2, y2, r1=20, r2=19, color=RED, dashed=True, arrow_dir="forward", arrow_pos=0.52, stroke_w=2.0, arrow_size=10.5)
            else:
                s += straight_edge(x1, y1, x2, y2, r1=20, r2=21, color=INK, dashed=False, arrow_dir="forward", arrow_pos=0.52, stroke_w=2.0, arrow_size=10.5)

            # Level 3 stubs below (x2, y2)
            stub_y = y2 + 64
            # left stub
            s += straight_edge(x2, y2, x2 - 22, stub_y, r1=21, r2=0, color=INK, dashed=False, arrow_dir="reverse", arrow_pos=0.55, stroke_w=1.6, arrow_size=8.0)
            # middle red stub
            s += straight_edge(x2, y2, x2, stub_y + 4, r1=19, r2=0, color=RED, dashed=True, arrow_dir="forward", arrow_pos=0.58, stroke_w=1.6, arrow_size=8.0)
            # right stub
            s += straight_edge(x2, y2, x2 + 22, stub_y, r1=21, r2=0, color=INK, dashed=False, arrow_dir="forward", arrow_pos=0.55, stroke_w=1.6, arrow_size=8.0)

    # Draw Nodes on top of edges
    s += circle_node(rx, ry, r=20, label="", hatched=True, stroke_w=2.3)
    for x1, lbl in zip(l1_xs, l1_labels):
        s += circle_node(x1, y1, r=20, label=lbl, stroke_w=2.2, font_size=20)
    for x2, y2_n, lbl in l2_nodes:
        s += ellipse_node(x2, y2_n, rx=25, ry=19, label=lbl, stroke_w=2.0, font_size=17)

    # Clean bottom legend bar
    ly = 444
    s += f'  <line x1="75" y1="418" x2="790" y2="418" stroke="{PANEL_BORDER}" stroke-width="1.1"/>\n'
    # Legend item 1: L
    s += straight_edge(125, ly, 185, ly, r1=0, r2=0, color=INK, dashed=False, arrow_dir="reverse", arrow_pos=0.5, stroke_w=2.0, arrow_size=9.5)
    s += (f'  <text x="195" y="{ly + 5}" font-family="{FONT_SERIF}" font-size="15.5" fill="{INK}">'
          f'<tspan font-style="italic">L</tspan>: (<tspan font-style="italic">a</tspan>/2)&#x2009;'
          f'<tspan font-family="{FONT_SANS}" font-weight="600">r</tspan><tspan dy="4" font-size="11">1</tspan>'
          f'<tspan dy="-9" dx="-4" font-size="11">&#x2212;1</tspan></text>\n')
    # Legend item 2: U
    s += straight_edge(360, ly, 420, ly, r1=0, r2=0, color=RED, dashed=True, arrow_dir="forward", arrow_pos=0.5, stroke_w=2.0, arrow_size=9.5)
    s += (f'  <text x="430" y="{ly + 5}" font-family="{FONT_SERIF}" font-size="15.5" fill="{INK}">'
          f'<tspan font-style="italic">U</tspan>: &#x2212;&#x2009;'
          f'<tspan font-family="{FONT_SANS}" font-weight="600" fill="{RED}">r</tspan>'
          f'<tspan dy="3" font-size="11" fill="{RED}">2</tspan></text>\n')
    # Legend item 3: R
    s += straight_edge(565, ly, 625, ly, r1=0, r2=0, color=INK, dashed=False, arrow_dir="forward", arrow_pos=0.5, stroke_w=2.0, arrow_size=9.5)
    s += (f'  <text x="635" y="{ly + 5}" font-family="{FONT_SERIF}" font-size="15.5" fill="{INK}">'
          f'<tspan font-style="italic">R</tspan>: (<tspan font-style="italic">a</tspan>/2)&#x2009;'
          f'<tspan font-family="{FONT_SANS}" font-weight="600">r</tspan><tspan dy="3" font-size="11">1</tspan></text>\n')

    s += "</svg>\n"
    with open(os.path.join(OUT_DIR, "fig2_rooted_tree.svg"), "w", encoding="utf-8") as f:
        f.write(s)


# =====================================================================
# FIGURE 2b: Page 2 bottom - Diagrammatic rules (vertices & links)
# =====================================================================
def make_fig2b():
    w, h = 720, 230
    s = svg_header(w, h, "Diagrammatic rules for vertices and hopping links")

    # Section title labels
    s += f'  <text x="24" y="30" font-family="{FONT_SERIF}" font-size="17" font-style="italic" fill="{MUTED}">Vertices (diagonal factors):</text>\n'

    # Vertex 1: origin d_{00}^{-1}
    vx1, vy1 = 120, 74
    s += straight_edge(vx1 - 54, vy1, vx1, vy1, r1=0, r2=18, color=INK, arrow_dir="forward", arrow_pos=0.52, stroke_w=2.0, arrow_size=9.5)
    s += straight_edge(vx1, vy1, vx1 + 54, vy1, r1=18, r2=0, color=INK, arrow_dir="forward", arrow_pos=0.55, stroke_w=2.0, arrow_size=9.5)
    s += straight_edge(vx1, vy1, vx1, vy1 + 48, r1=18, r2=0, color=RED, dashed=True, arrow_dir="forward", arrow_pos=0.58, stroke_w=2.0, arrow_size=9.5)
    s += circle_node(vx1, vy1, r=18, label="", hatched=True, stroke_w=2.1)
    s += (f'  <text x="{vx1 + 72}" y="{vy1 + 7}" font-family="{FONT_SERIF}" font-size="22" fill="{INK}">'
          f'=&#x2009;<tspan font-style="italic">d</tspan><tspan dy="6" dx="1" font-size="13">00</tspan>'
          f'<tspan dy="-16" dx="-12" font-size="13">&#x2212;1</tspan><tspan dy="10" dx="8">,</tspan></text>\n')

    # Vertex 2: UL -> d_{-1,1}^{-1}
    vx2, vy2 = 415, 74
    s += straight_edge(vx2 - 58, vy2, vx2, vy2, r1=0, r2=23, color=INK, arrow_dir="forward", arrow_pos=0.50, stroke_w=2.0, arrow_size=9.5)
    s += straight_edge(vx2, vy2, vx2 + 58, vy2, r1=23, r2=0, color=INK, arrow_dir="forward", arrow_pos=0.56, stroke_w=2.0, arrow_size=9.5)
    s += straight_edge(vx2, vy2, vx2, vy2 + 48, r1=19, r2=0, color=RED, dashed=True, arrow_dir="forward", arrow_pos=0.58, stroke_w=2.0, arrow_size=9.5)
    s += ellipse_node(vx2, vy2, rx=23, ry=18, label="UL", stroke_w=2.1, font_size=17)
    s += (f'  <text x="{vx2 + 76}" y="{vy2 + 7}" font-family="{FONT_SERIF}" font-size="22" fill="{INK}">'
          f'=&#x2009;<tspan font-style="italic">d</tspan><tspan dy="6" dx="1" font-size="13">&#x2212;1,1</tspan>'
          f'<tspan dy="-16" dx="-23" font-size="13">&#x2212;1</tspan><tspan dy="10" dx="16">,&#x2003;&#x2026;</tspan></text>\n')

    # Separator
    s += f'  <line x1="24" y1="142" x2="696" y2="142" stroke="{PANEL_BORDER}" stroke-width="1.0"/>\n'
    s += f'  <text x="24" y="168" font-family="{FONT_SERIF}" font-size="17" font-style="italic" fill="{MUTED}">Links (lattice hops):</text>\n'

    # Link 1: ) -> ( = (a/2) r_1
    lx1, ly1 = 96, 198
    s += f'  <path d="M {lx1 - 8} {ly1 - 15} A 16 16 0 0 1 {lx1 - 8} {ly1 + 15}" fill="none" stroke="{INK}" stroke-width="2.0" stroke-linecap="round"/>\n'
    s += f'  <path d="M {lx1 + 78} {ly1 - 15} A 16 16 0 0 0 {lx1 + 78} {ly1 + 15}" fill="none" stroke="{INK}" stroke-width="2.0" stroke-linecap="round"/>\n'
    s += straight_edge(lx1, ly1, lx1 + 70, ly1, r1=0, r2=0, color=INK, dashed=False, arrow_dir="forward", arrow_pos=0.52, stroke_w=2.1, arrow_size=10.5)
    # Fraction (a/2) r_1
    s += f'  <text x="{lx1 + 98}" y="{ly1 + 6}" font-family="{FONT_SERIF}" font-size="22" fill="{INK}">=</text>\n'
    s += f'  <text x="{lx1 + 132}" y="{ly1 - 5}" text-anchor="middle" font-family="{FONT_SERIF}" font-size="18" font-style="italic" fill="{INK}">a</text>\n'
    s += f'  <line x1="{lx1 + 123}" y1="{ly1 + 1}" x2="{lx1 + 141}" y2="{ly1 + 1}" stroke="{INK}" stroke-width="1.3"/>\n'
    s += f'  <text x="{lx1 + 132}" y="{ly1 + 18}" text-anchor="middle" font-family="{FONT_SERIF}" font-size="18" fill="{INK}">2</text>\n'
    s += (f'  <text x="{lx1 + 150}" y="{ly1 + 6}" font-family="{FONT_SANS}" font-weight="600" font-size="21" fill="{INK}">'
          f'r<tspan dy="5" font-family="{FONT_SERIF}" font-weight="400" font-size="13">1</tspan>'
          f'<tspan dy="-5" dx="10" font-family="{FONT_SERIF}" font-weight="400">,</tspan></text>\n')

    # Link 2: ) - - > - - ( = -r_2
    lx2, ly2 = 385, 198
    s += f'  <path d="M {lx2 - 8} {ly2 - 15} A 16 16 0 0 1 {lx2 - 8} {ly2 + 15}" fill="none" stroke="{INK}" stroke-width="2.0" stroke-linecap="round"/>\n'
    s += f'  <path d="M {lx2 + 78} {ly2 - 15} A 16 16 0 0 0 {lx2 + 78} {ly2 + 15}" fill="none" stroke="{INK}" stroke-width="2.0" stroke-linecap="round"/>\n'
    s += straight_edge(lx2, ly2, lx2 + 70, ly2, r1=0, r2=0, color=RED, dashed=True, arrow_dir="forward", arrow_pos=0.52, stroke_w=2.1, arrow_size=10.5)
    s += (f'  <text x="{lx2 + 98}" y="{ly2 + 6}" font-family="{FONT_SERIF}" font-size="22" fill="{INK}">'
          f'=&#x2009;&#x2212;&#x2009;<tspan font-family="{FONT_SANS}" font-weight="600" fill="{RED}">r</tspan>'
          f'<tspan dy="5" font-size="13" fill="{RED}">2</tspan></text>\n')

    s += "</svg>\n"
    with open(os.path.join(OUT_DIR, "fig2b_feynman_rules.svg"), "w", encoding="utf-8") as f:
        f.write(s)


# =====================================================================
# FIGURE 3a: Page 3 - Folded graph sketch (L -- 00 -- R + self-loop)
# =====================================================================
def make_fig3a():
    w, h = 540, 210
    s = svg_header(w, h, "Folded directed graph sketched on Page 3")

    lx, cx, rx = 95, 270, 445
    y = 92
    r = 21

    # Top curved black arcs: 00 -> L (left) and R -> 00 (left)
    s += quad_arc(cx - 12, y - 17, (cx + lx) / 2, y - 78, lx + 12, y - 17, color=INK, dashed=False, arrow_dir="forward", arrow_t=0.5, stroke_w=2.3, arrow_size=11.5)
    s += quad_arc(rx - 12, y - 17, (rx + cx) / 2, y - 78, cx + 12, y - 17, color=INK, dashed=False, arrow_dir="forward", arrow_t=0.5, stroke_w=2.3, arrow_size=11.5)

    # Middle straight black arrows: L -> 00 (right) and 00 -> R (right)
    s += straight_edge(lx, y, cx, y, r1=r, r2=r, color=INK, dashed=False, arrow_dir="forward", arrow_pos=0.50, stroke_w=2.3, arrow_size=11.5)
    s += straight_edge(cx, y, rx, y, r1=r, r2=r, color=INK, dashed=False, arrow_dir="forward", arrow_pos=0.50, stroke_w=2.3, arrow_size=11.5)

    # Bottom crimson dashed curved arcs: L -> 00 (right) and R -> 00 (left)
    s += quad_arc(lx + 12, y + 17, (lx + cx) / 2, y + 78, cx - 12, y + 17, color=RED, dashed=True, arrow_dir="forward", arrow_t=0.5, stroke_w=2.2, arrow_size=11.5)
    s += quad_arc(rx - 12, y + 17, (rx + cx) / 2, y + 78, cx + 12, y + 17, color=RED, dashed=True, arrow_dir="forward", arrow_t=0.5, stroke_w=2.2, arrow_size=11.5)

    # Self-loop at center 00
    s += self_loop(cx, y, r=r, loop_h=64, loop_w=38, direction="down", color=RED, dashed=True, stroke_w=2.2, arrow_size=11.0, clockwise=True)

    # Nodes
    s += circle_node(lx, y, r=r, label="L", stroke_w=2.3, font_size=21)
    s += circle_node(cx, y, r=r, label="", hatched=True, stroke_w=2.4)
    s += circle_node(rx, y, r=r, label="R", stroke_w=2.3, font_size=21)

    s += "</svg>\n"
    with open(os.path.join(OUT_DIR, "fig3a_folded_sketch.svg"), "w", encoding="utf-8") as f:
        f.write(s)


# =====================================================================
# FIGURE 3b: Page 3 bottom - Single time-like 1-hop loop
# =====================================================================
def make_fig3b():
    w, h = 110, 115
    s = svg_header(w, h, "Single time-like one-hop closed walk at site 00")
    cx, cy = 55, 32
    s += self_loop(cx, cy, r=19, loop_h=56, loop_w=35, direction="down", color=RED, dashed=True, stroke_w=2.3, arrow_size=10.5, clockwise=True)
    s += circle_node(cx, cy, r=19, label="", hatched=True, stroke_w=2.3)
    s += "</svg>\n"
    with open(os.path.join(OUT_DIR, "fig3b_one_hop.svg"), "w", encoding="utf-8") as f:
        f.write(s)


# =====================================================================
# FIGURE 4: Page 4 - The 6 two-hop walk diagrams (exact Page 4 layout)
# =====================================================================
def draw_two_node_loop(x_left, x_right, y, left_type, right_type,
                       top_color, top_dir, top_straight,
                       bot_color, bot_dir, bot_dashed=False):
    """Draw one 2-node loop diagram between x_left and x_right at vertical center y."""
    r = 16
    out = ""
    if top_straight:
        if top_dir == "right":
            out += straight_edge(x_left, y, x_right, y, r1=r, r2=r, color=top_color, dashed=False, arrow_dir="forward", arrow_pos=0.52, stroke_w=2.1, arrow_size=9.5)
        else:
            out += straight_edge(x_right, y, x_left, y, r1=r, r2=r, color=top_color, dashed=False, arrow_dir="forward", arrow_pos=0.52, stroke_w=2.1, arrow_size=9.5)
    else:
        if top_dir == "left":
            out += quad_arc(x_right - 9, y - 13, (x_left + x_right) / 2, y - 42, x_left + 9, y - 13, color=top_color, dashed=False, arrow_dir="forward", arrow_t=0.5, stroke_w=2.1, arrow_size=9.5)
        else:
            out += quad_arc(x_left + 9, y - 13, (x_left + x_right) / 2, y - 42, x_right - 9, y - 13, color=top_color, dashed=False, arrow_dir="forward", arrow_t=0.5, stroke_w=2.1, arrow_size=9.5)

    # Bottom curved arc
    if bot_dir == "right":
        out += quad_arc(x_left + 9, y + 13, (x_left + x_right) / 2, y + 46, x_right - 9, y + 13, color=bot_color, dashed=bot_dashed, arrow_dir="forward", arrow_t=0.5, stroke_w=2.1, arrow_size=9.5)
    else:
        out += quad_arc(x_right - 9, y + 13, (x_left + x_right) / 2, y + 46, x_left + 9, y + 13, color=bot_color, dashed=bot_dashed, arrow_dir="forward", arrow_t=0.5, stroke_w=2.1, arrow_size=9.5)

    # Nodes
    if left_type == "root":
        out += circle_node(x_left, y, r=r, label="", hatched=True, stroke_w=2.2)
    else:
        out += circle_node(x_left, y, r=r, label=left_type, stroke_w=2.1, font_size=17)

    if right_type == "root":
        out += circle_node(x_right, y, r=r, label="", hatched=True, stroke_w=2.2)
    else:
        out += circle_node(x_right, y, r=r, label=right_type, stroke_w=2.1, font_size=17)
    return out


def make_fig4():
    w, h = 680, 295
    s = svg_header(w, h, "Six two-hop walk diagrams sketched on Page 4")

    # Left-hand side: Tr (D^{-1} K)^2 = (using calligraphic D, K)
    s += (f'  <text x="108" y="152" text-anchor="middle" font-family="{FONT_SERIF}" font-size="25" fill="{INK}">'
          f'Tr&#x2009;(&#x1D49F;<tspan dy="-9" dx="1" font-size="14">&#x2212;1</tspan>'
          f'<tspan dy="9" dx="1">&#x1D4A6;</tspan>)<tspan dy="-9" font-size="14">2</tspan>'
          f'<tspan dy="9">&#x2009;=</tspan></text>\n')

    rows_y = [54, 148, 240]
    col1_l, col1_r = 250, 385
    plus_mid_x = 435
    col2_l, col2_r = 485, 620
    plus_left_x = 205

    # Row 1: spatial-spatial (RL and LR)
    s += draw_two_node_loop(col1_l, col1_r, rows_y[0], "L", "root", INK, "left", False, INK, "right", False)
    s += f'  <text x="{plus_mid_x}" y="{rows_y[0] + 8}" text-anchor="middle" font-family="{FONT_SERIF}" font-size="24" fill="{INK}">+</text>\n'
    s += draw_two_node_loop(col2_l, col2_r, rows_y[0], "root", "R", INK, "left", False, INK, "right", False)

    # Row 2: top curved black left + bottom crimson dashed (right on L, left on R)
    s += f'  <text x="{plus_left_x}" y="{rows_y[1] + 8}" text-anchor="middle" font-family="{FONT_SERIF}" font-size="24" fill="{INK}">+</text>\n'
    s += draw_two_node_loop(col1_l, col1_r, rows_y[1], "L", "root", INK, "left", False, RED, "right", True)
    s += f'  <text x="{plus_mid_x}" y="{rows_y[1] + 8}" text-anchor="middle" font-family="{FONT_SERIF}" font-size="24" fill="{INK}">+</text>\n'
    s += draw_two_node_loop(col2_l, col2_r, rows_y[1], "root", "R", INK, "left", False, RED, "left", True)

    # Row 3: top straight black right + bottom crimson dashed (right on L, left on R)
    s += f'  <text x="{plus_left_x}" y="{rows_y[2] + 8}" text-anchor="middle" font-family="{FONT_SERIF}" font-size="24" fill="{INK}">+</text>\n'
    s += draw_two_node_loop(col1_l, col1_r, rows_y[2], "L", "root", INK, "right", True, RED, "right", True)
    s += f'  <text x="{plus_mid_x}" y="{rows_y[2] + 8}" text-anchor="middle" font-family="{FONT_SERIF}" font-size="24" fill="{INK}">+</text>\n'
    s += draw_two_node_loop(col2_l, col2_r, rows_y[2], "root", "R", INK, "right", True, RED, "left", True)

    s += "</svg>\n"
    with open(os.path.join(OUT_DIR, "fig4_two_hop_walks.svg"), "w", encoding="utf-8") as f:
        f.write(s)


# =====================================================================
# FIGURE 5: Companion verification - Infinite Z^2 vs [2x1]_0 vs [2x1]_1
# =====================================================================
def make_fig5():
    w, h = 960, 445
    s = svg_header(w, h, "Comparison of closed lattice walks on infinite Z^2, finite [2x1]_0 torus, and finite [2x1]_1 checkerboard torus")

    panels = [
        (16, 16, 300, 412, "(a) Infinite spacetime Z\u00b2", "Brillouin-zone trace for \u03bb (S = 0 or 1)"),
        (330, 16, 300, 412, "(b) Finite [2\u00d71]\u2080 torus", "k = 0 sector (L = 2, T = 1, S = 0)"),
        (644, 16, 300, 412, "(c) Finite [2\u00d71]\u2081 torus", "Checkerboard k = 0 (L = 2, T = 1, S = 1)"),
    ]
    for px, py, pw, ph, title, sub in panels:
        s += f'  <rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="10" fill="{PANEL_BG}" stroke="{PANEL_BORDER}" stroke-width="1.4"/>\n'
        s += f'  <text x="{px + pw/2}" y="{py + 28}" text-anchor="middle" font-family="{FONT_SANS}" font-weight="700" font-size="14.5" fill="{INK}">{title}</text>\n'
        s += f'  <text x="{px + pw/2}" y="{py + 47}" text-anchor="middle" font-family="{FONT_SERIF}" font-style="italic" font-size="13.5" fill="{MUTED}">{sub}</text>\n'

    # ---------------------------------------------------------------
    # PANEL (a): Infinite Z^2 - purely spatial closed 2-hop walks
    # ---------------------------------------------------------------
    # Show 2 rows: rooted at 00 (gold) and rooted at 10 (blue)
    # Plus a muted upward red arrow showing U cannot close on Z^2!
    # Row 1: Rooted at 00: (-1,0) -- (0,0) -- (+1,0)
    ya1 = 136
    x_m1, x_0, x_p1 = 72, 166, 260
    r = 16
    # RL loop (-1,0 <-> 0,0)
    s += quad_arc(x_0 - 9, ya1 - 12, (x_m1 + x_0)/2, ya1 - 42, x_m1 + 9, ya1 - 12, color=INK, arrow_dir="forward", stroke_w=1.9, arrow_size=8.5)
    s += quad_arc(x_m1 + 9, ya1 + 12, (x_m1 + x_0)/2, ya1 + 42, x_0 - 9, ya1 + 12, color=INK, arrow_dir="forward", stroke_w=1.9, arrow_size=8.5)
    # LR loop (0,0 <-> +1,0)
    s += quad_arc(x_p1 - 9, ya1 - 12, (x_0 + x_p1)/2, ya1 - 42, x_0 + 9, ya1 - 12, color=INK, arrow_dir="forward", stroke_w=1.9, arrow_size=8.5)
    s += quad_arc(x_0 + 9, ya1 + 12, (x_0 + x_p1)/2, ya1 + 42, x_p1 - 9, ya1 + 12, color=INK, arrow_dir="forward", stroke_w=1.9, arrow_size=8.5)
    # Upward red dashed stub from (0,0) showing U escapes to t=+1 (never closes!)
    s += straight_edge(x_0, ya1, x_0, ya1 - 52, r1=r, r2=0, color=RED, dashed=True, arrow_dir="forward", arrow_pos=0.62, stroke_w=1.8, arrow_size=8.0)
    s += f'  <text x="{x_0 + 10}" y="{ya1 - 44}" font-family="{FONT_SERIF}" font-size="11.5" font-style="italic" fill="{RED}">U (&#x0394;t=+1, open)</text>\n'

    s += circle_node(x_m1, ya1, r=r, label="10", fill=BLUE, stroke=BLUE_STROKE, stroke_w=2.0, font_size=13, italic=False)
    s += circle_node(x_0, ya1, r=r, label="00", hatched=True, stroke=GOLD_STROKE, stroke_w=2.2, font_size=13, italic=False)
    s += circle_node(x_p1, ya1, r=r, label="10", fill=BLUE, stroke=BLUE_STROKE, stroke_w=2.0, font_size=13, italic=False)
    s += f'  <text x="166" y="{ya1 + 44}" text-anchor="middle" font-family="{FONT_SERIF}" font-size="12.5" fill="{MUTED}">Rooted at 00: <tspan font-style="italic">RL, LR</tspan></text>\n'

    # Row 2: Rooted at 10: (0,0) -- (1,0) -- (2,0)
    ya2 = 236
    s += quad_arc(x_0 - 9, ya2 - 12, (x_m1 + x_0)/2, ya2 - 42, x_m1 + 9, ya2 - 12, color=INK, arrow_dir="forward", stroke_w=1.9, arrow_size=8.5)
    s += quad_arc(x_m1 + 9, ya2 + 12, (x_m1 + x_0)/2, ya2 + 42, x_0 - 9, ya2 + 12, color=INK, arrow_dir="forward", stroke_w=1.9, arrow_size=8.5)
    s += quad_arc(x_p1 - 9, ya2 - 12, (x_0 + x_p1)/2, ya2 - 42, x_0 + 9, ya2 - 12, color=INK, arrow_dir="forward", stroke_w=1.9, arrow_size=8.5)
    s += quad_arc(x_0 + 9, ya2 + 12, (x_0 + x_p1)/2, ya2 + 42, x_p1 - 9, ya2 + 12, color=INK, arrow_dir="forward", stroke_w=1.9, arrow_size=8.5)

    s += circle_node(x_m1, ya2, r=r, label="00", hatched=True, stroke=GOLD_STROKE, stroke_w=2.0, font_size=13, italic=False)
    s += circle_node(x_0, ya2, r=r, label="10", fill=BLUE, stroke=BLUE_STROKE, stroke_w=2.2, font_size=13, italic=False)
    s += circle_node(x_p1, ya2, r=r, label="00", hatched=True, stroke=GOLD_STROKE, stroke_w=2.0, font_size=13, italic=False)
    s += f'  <text x="166" y="{ya2 + 44}" text-anchor="middle" font-family="{FONT_SERIF}" font-size="12.5" fill="{MUTED}">Rooted at 10: <tspan font-style="italic">RL, LR</tspan></text>\n'

    # Summary box Panel (a)
    s += f'  <line x1="34" y1="304" x2="298" y2="304" stroke="{PANEL_BORDER}" stroke-width="1.0"/>\n'
    s += f'  <text x="166" y="328" text-anchor="middle" font-family="{FONT_SERIF}" font-size="13.8" fill="{INK}"><tspan font-style="italic">&#x2113;</tspan> = 1:&#x2002;0 walks&#x2002;(&#x0394;<tspan font-style="italic">t</tspan> &gt; 0 never closes)</text>\n'
    s += f'  <text x="166" y="352" text-anchor="middle" font-family="{FONT_SERIF}" font-size="13.8" fill="{INK}"><tspan font-style="italic">&#x2113;</tspan> = 2:&#x2002;4 spatial walks (2 per site)</text>\n'
    s += (f'  <text x="166" y="384" text-anchor="middle" font-family="{FONT_SERIF}" font-size="14.5" font-weight="700" fill="{INK}">'
          f'(1/2) Tr<tspan dy="4" font-size="10.5">&#x1D538;</tspan><tspan dy="-4">(&#x1D49F;</tspan><tspan dy="-6" font-size="10">&#x2212;1</tspan>'
          f'<tspan dy="6">&#x1D4A6;)</tspan><tspan dy="-6" font-size="10">2</tspan><tspan dy="6"> = </tspan>'
          f'<tspan font-style="italic">a</tspan><tspan dy="-6" font-size="10">2</tspan>'
          f'<tspan dy="6">/(2&#x2009;</tspan><tspan font-style="italic">d</tspan><tspan dy="4" font-size="10">00</tspan>'
          f'<tspan dy="-4" font-style="italic">d</tspan><tspan dy="4" font-size="10">10</tspan><tspan dy="-4">)</tspan></text>\n')
    s += f'  <text x="166" y="408" text-anchor="middle" font-family="{FONT_SERIF}" font-style="italic" font-size="12.5" fill="{MUTED}">Matches Eq. (69) of arXiv:2612.43561</text>\n'

    # ---------------------------------------------------------------
    # PANEL (b): Finite [2x1]_0 torus (L=2, T=1, S=0)
    # ---------------------------------------------------------------
    xb0, xb1, yb = 415, 545, 178
    rb = 21
    # Self-loops U on BOTH 00 and 10
    s += self_loop(xb0, yb, r=rb, loop_h=60, loop_w=36, direction="down", color=RED, dashed=True, stroke_w=2.1, arrow_size=9.5, clockwise=True)
    s += self_loop(xb1, yb, r=rb, loop_h=60, loop_w=36, direction="down", color=RED, dashed=True, stroke_w=2.1, arrow_size=9.5, clockwise=False)
    s += f'  <text x="{xb0}" y="{yb + 86}" text-anchor="middle" font-family="{FONT_SERIF}" font-size="12.5" fill="{RED}"><tspan font-style="italic">U</tspan> (&#x2212;1)</text>\n'
    s += f'  <text x="{xb1}" y="{yb + 86}" text-anchor="middle" font-family="{FONT_SERIF}" font-size="12.5" fill="{RED}"><tspan font-style="italic">U</tspan> (&#x2212;1)</text>\n'

    # Four spatial arcs between 00 and 10: L and R from 00->10, L and R from 10->00
    # Top outer: 00 -> 10 (R)
    s += quad_arc(xb0 + 10, yb - 18, 480, yb - 74, xb1 - 10, yb - 18, color=INK, arrow_dir="forward", stroke_w=2.0, arrow_size=9.0)
    # Top inner: 00 -> 10 (L, wraps mod 2)
    s += quad_arc(xb0 + 17, yb - 12, 480, yb - 36, xb1 - 17, yb - 12, color=INK, arrow_dir="forward", stroke_w=2.0, arrow_size=9.0)
    # Bot inner: 10 -> 00 (L)
    s += quad_arc(xb1 - 17, yb + 12, 480, yb + 36, xb0 + 17, yb + 12, color=INK, arrow_dir="forward", stroke_w=2.0, arrow_size=9.0)
    # Bot outer: 10 -> 00 (R, wraps mod 2)
    s += quad_arc(xb1 - 10, yb + 18, 480, yb + 74, xb0 + 10, yb + 18, color=INK, arrow_dir="forward", stroke_w=2.0, arrow_size=9.0)

    s += f'  <text x="480" y="{yb - 56}" text-anchor="middle" font-family="{FONT_SERIF}" font-size="12.5" fill="{INK}"><tspan font-style="italic">L, R</tspan> (total <tspan font-style="italic">a</tspan>)</text>\n'
    s += f'  <text x="480" y="{yb + 68}" text-anchor="middle" font-family="{FONT_SERIF}" font-size="12.5" fill="{INK}"><tspan font-style="italic">L, R</tspan> (total <tspan font-style="italic">a</tspan>)</text>\n'

    s += circle_node(xb0, yb, r=rb, label="00", hatched=True, stroke=GOLD_STROKE, stroke_w=2.2, font_size=15, italic=False)
    s += circle_node(xb1, yb, r=rb, label="10", fill=BLUE, stroke=BLUE_STROKE, stroke_w=2.2, font_size=15, italic=False)

    # Summary Panel (b)
    s += f'  <line x1="348" y1="304" x2="612" y2="304" stroke="{PANEL_BORDER}" stroke-width="1.0"/>\n'
    s += (f'  <text x="480" y="328" text-anchor="middle" font-family="{FONT_SERIF}" font-size="13.8" fill="{INK}">'
          f'<tspan font-style="italic">&#x2113;</tspan> = 1:&#x2002;2 walks&#x2002;&#x2192;&#x2002;&#x2212;(<tspan font-style="italic">d</tspan><tspan dy="4" dx="1" font-size="10">00</tspan><tspan dy="-10" dx="-9" font-size="10">&#x2212;1</tspan>'
          f'<tspan dy="6" dx="3"> + </tspan><tspan font-style="italic">d</tspan><tspan dy="4" dx="1" font-size="10">10</tspan><tspan dy="-10" dx="-9" font-size="10">&#x2212;1</tspan><tspan dy="6" dx="2">)</tspan></text>\n')
    s += f'  <text x="480" y="352" text-anchor="middle" font-family="{FONT_SERIF}" font-size="13.5" fill="{INK}"><tspan font-style="italic">&#x2113;</tspan> = 2:&#x2002;5 per site (<tspan font-style="italic">RL, LR, LL, RR, UU</tspan>)</text>\n'
    s += (f'  <text x="480" y="384" text-anchor="middle" font-family="{FONT_SERIF}" font-size="14.5" font-weight="700" fill="{INK}">'
          f'Tr = 2<tspan font-style="italic">a</tspan><tspan dy="-6" font-size="10">2</tspan><tspan dy="6">/(</tspan><tspan font-style="italic">d</tspan><tspan dy="4" font-size="10">00</tspan>'
          f'<tspan dy="-4" font-style="italic">d</tspan><tspan dy="4" font-size="10">10</tspan><tspan dy="-4">) + </tspan>'
          f'<tspan font-style="italic">d</tspan><tspan dy="4" dx="1" font-size="10">00</tspan><tspan dy="-10" dx="-9" font-size="10">&#x2212;2</tspan>'
          f'<tspan dy="6" dx="3"> + </tspan><tspan font-style="italic">d</tspan><tspan dy="4" dx="1" font-size="10">10</tspan><tspan dy="-10" dx="-9" font-size="10">&#x2212;2</tspan></text>\n')
    s += f'  <text x="480" y="408" text-anchor="middle" font-family="{FONT_SERIF}" font-style="italic" font-size="12.5" fill="{MUTED}">No mixed UL/LU/UR/RU walks close!</text>\n'

    # ---------------------------------------------------------------
    # PANEL (c): Finite [2x1]_1 checkerboard torus (L=2, T=1, S=1)
    # ---------------------------------------------------------------
    xc0, xc1, yc = 729, 859, 178
    rc = 21
    # Top 3 arcs 00 -> 10: R (outer black), L (mid black), U (inner red dashed)
    s += quad_arc(xc0 + 7, yc - 19, 794, yc - 92, xc1 - 7, yc - 19, color=INK, arrow_dir="forward", stroke_w=2.0, arrow_size=9.0)
    s += quad_arc(xc0 + 14, yc - 15, 794, yc - 58, xc1 - 14, yc - 15, color=INK, arrow_dir="forward", stroke_w=2.0, arrow_size=9.0)
    s += quad_arc(xc0 + 19, yc - 8, 794, yc - 24, xc1 - 19, yc - 8, color=RED, dashed=True, arrow_dir="forward", stroke_w=2.0, arrow_size=9.0)

    # Bottom 3 arcs 10 -> 00: U (inner red dashed), L (mid black), R (outer black)
    s += quad_arc(xc1 - 19, yc + 8, 794, yc + 24, xc0 + 19, yc + 8, color=RED, dashed=True, arrow_dir="forward", stroke_w=2.0, arrow_size=9.0)
    s += quad_arc(xc1 - 14, yc + 15, 794, yc + 58, xc0 + 14, yc + 15, color=INK, arrow_dir="forward", stroke_w=2.0, arrow_size=9.0)
    s += quad_arc(xc1 - 7, yc + 19, 794, yc + 92, xc0 + 7, yc + 19, color=INK, arrow_dir="forward", stroke_w=2.0, arrow_size=9.0)

    s += f'  <text x="794" y="{yc - 68}" text-anchor="middle" font-family="{FONT_SERIF}" font-size="12.5" fill="{INK}"><tspan font-style="italic">L, R</tspan> + <tspan font-style="italic" fill="{RED}">U</tspan>&#x2009; (total <tspan font-style="italic">a</tspan>&#x2212;1)</text>\n'
    s += f'  <text x="794" y="{yc + 82}" text-anchor="middle" font-family="{FONT_SERIF}" font-size="12.5" fill="{INK}"><tspan font-style="italic">L, R</tspan> + <tspan font-style="italic" fill="{RED}">U</tspan>&#x2009; (total <tspan font-style="italic">a</tspan>&#x2212;1)</text>\n'

    s += circle_node(xc0, yc, r=rc, label="00", hatched=True, stroke=GOLD_STROKE, stroke_w=2.2, font_size=15, italic=False)
    s += circle_node(xc1, yc, r=rc, label="10", fill=BLUE, stroke=BLUE_STROKE, stroke_w=2.2, font_size=15, italic=False)

    # Summary Panel (c)
    s += f'  <line x1="662" y1="304" x2="926" y2="304" stroke="{PANEL_BORDER}" stroke-width="1.0"/>\n'
    s += f'  <text x="794" y="328" text-anchor="middle" font-family="{FONT_SERIF}" font-size="13.8" fill="{INK}"><tspan font-style="italic">&#x2113;</tspan> = 1:&#x2002;0 walks&#x2002;(<tspan font-style="italic">U</tspan>&#x2009; flips 00 &#x2194; 10)</text>\n'
    s += f'  <text x="794" y="352" text-anchor="middle" font-family="{FONT_SERIF}" font-size="13.8" fill="{INK}"><tspan font-style="italic">&#x2113;</tspan> = 2:&#x2002;all 9 &#x00d7; 2 = 18 walks close</text>\n'
    s += (f'  <text x="794" y="384" text-anchor="middle" font-family="{FONT_SERIF}" font-size="14.5" font-weight="700" fill="{INK}">'
          f'Tr = 2(<tspan font-style="italic">a</tspan> &#x2212; 1)<tspan dy="-6" font-size="10">2</tspan><tspan dy="6">/&#x2009;(</tspan>'
          f'<tspan font-style="italic">d</tspan><tspan dy="4" font-size="10">00</tspan><tspan dy="-4" font-style="italic">d</tspan>'
          f'<tspan dy="4" font-size="10">10</tspan><tspan dy="-4">)</tspan></text>\n')
    s += f'  <text x="794" y="408" text-anchor="middle" font-family="{FONT_SERIF}" font-style="italic" font-size="12.5" fill="{MUTED}">Here UL, LU, UR, RU do close!</text>\n'

    s += "</svg>\n"
    with open(os.path.join(OUT_DIR, "fig5_corrected_walks.svg"), "w", encoding="utf-8") as f:
        f.write(s)


if __name__ == "__main__":
    make_fig1()
    make_fig2()
    make_fig2b()
    make_fig3a()
    make_fig3b()
    make_fig4()
    make_fig5()
    print("Generated all 7 SVG figures in", OUT_DIR)
