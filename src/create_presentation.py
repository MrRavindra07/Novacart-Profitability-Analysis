# NovaCart Capstone
# Step 19: Final Consulting Presentation
import os

from lxml import etree
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_TICK_LABEL_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import nsdecls, qn
from pptx.util import Inches, Pt

# Create presentation
prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

# Theme colours
NAVY = RGBColor(19, 39, 72)
BLUE = RGBColor(31, 78, 121)
GREEN = RGBColor(15, 138, 114)
RED = RGBColor(192, 57, 43)
INK = RGBColor(31, 41, 51)
GREY = RGBColor(110, 122, 140)
SOFT = RGBColor(242, 245, 249)
MINT = RGBColor(220, 239, 234)
PINK = RGBColor(248, 227, 224)
WHITE = RGBColor(255, 255, 255)

STORES = ["Mature Metro", "New Tier-2"]


# ---------- Helpers ----------
def style(paragraph, size=16, color=INK, bold=False, align=PP_ALIGN.LEFT):
    paragraph.alignment = align
    paragraph.font.name = "Calibri"
    paragraph.font.size = Pt(size)
    paragraph.font.bold = bold
    paragraph.font.color.rgb = color


def add_text(slide, text, x, y, w, h, anchor=MSO_ANCHOR.MIDDLE, **kwargs):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.text = text
    for p in tf.paragraphs:
        style(p, **kwargs)
    return box


def add_shape(slide, x, y, w, h, fill, kind=MSO_SHAPE.ROUNDED_RECTANGLE,
              text="", **kwargs):
    shape = slide.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
    if kind == MSO_SHAPE.ROUNDED_RECTANGLE:
        shape.adjustments[0] = 0.08
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    shape.line.fill.background()
    shape.shadow.inherit = False
    if text:
        tf = shape.text_frame
        tf.margin_left = tf.margin_right = 0
        tf.text = text
        style(tf.paragraphs[0], align=PP_ALIGN.CENTER, **kwargs)
    return shape


def new_slide(title, subtitle):
    slide = prs.slides.add_slide(prs.slide_layouts[5])  # "Title Only"
    heading = slide.shapes.title
    heading.left, heading.top = Inches(0.6), Inches(0.4)
    heading.width, heading.height = Inches(12.1), Inches(0.7)
    heading.text = title
    heading.text_frame.margin_left = heading.text_frame.margin_right = 0
    style(heading.text_frame.paragraphs[0], size=30, color=NAVY, bold=True)

    add_text(slide, subtitle, 0.6, 1.17, 12.1, 0.4, color=GREY)
    add_text(slide, "NOVACART | WINTER CONSULTING CAPSTONE",
             0.6, 7.0, 6, 0.3, size=10, color=GREY)
    add_text(slide, str(len(prs.slides)), 12.1, 7.0, 0.6, 0.3,
             size=10, color=GREY, align=PP_ALIGN.RIGHT)
    return slide


def add_table(slide, rows, x, y, widths, row_height, size=16,
              align_first=PP_ALIGN.LEFT, fills=None, bold_rows=()):
    graphic = slide.shapes.add_table(
        len(rows), len(widths), Inches(x), Inches(y),
        Inches(sum(widths)), Inches(row_height * len(rows)))
    table = graphic.table
    table.first_row = True
    table.horz_banding = False
    for i, width in enumerate(widths):
        table.columns[i].width = Inches(width)

    for r, row in enumerate(rows):
        for c, value in enumerate(row):
            cell = table.cell(r, c)
            cell.text = value
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            if r == 0:
                cell.fill.fore_color.rgb = NAVY
            else:
                cell.fill.fore_color.rgb = (fills or {}).get((r, c), WHITE if r % 2 else SOFT)
            style(cell.text_frame.paragraphs[0],
                  size=size,
                  color=WHITE if r == 0 else INK,
                  bold=r == 0 or r in bold_rows,
                  align=align_first if c == 0 else PP_ALIGN.CENTER)
    return table


def add_chart(slide, title, categories, values, x, y, w, h, colors,
              number_format, axis_min, axis_max, major_unit):
    data = CategoryChartData()
    data.categories = categories
    data.add_series(title, values)

    chart = slide.shapes.add_chart(
        XL_CHART_TYPE.COLUMN_CLUSTERED,
        Inches(x), Inches(y), Inches(w), Inches(h), data).chart

    chart.font.name = "Calibri"
    chart.font.size = Pt(11)
    chart.font.color.rgb = INK
    chart.has_legend = False
    chart.has_title = True
    chart.chart_title.text_frame.text = title
    style(chart.chart_title.text_frame.paragraphs[0],
          size=14, color=NAVY, bold=True, align=PP_ALIGN.CENTER)

    axis = chart.value_axis
    axis.minimum_scale = axis_min
    axis.maximum_scale = axis_max
    axis.major_unit = major_unit
    axis.has_major_gridlines = True
    axis.major_gridlines.format.line.color.rgb = RGBColor(227, 232, 239)
    axis.tick_labels.number_format = number_format
    axis.tick_labels.number_format_is_linked = False
    chart.category_axis.tick_label_position = XL_TICK_LABEL_POSITION.LOW

    plot = chart.plots[0]
    plot.gap_width = 70
    plot.has_data_labels = True
    labels = plot.data_labels
    labels.number_format = number_format
    labels.number_format_is_linked = False
    labels.position = XL_LABEL_POSITION.OUTSIDE_END
    labels.font.size = Pt(12)
    labels.font.bold = True

    series = plot.series[0]
    series.invert_if_negative = False
    for i, color in enumerate(colors):
        fill = series.points[i].format.fill
        fill.solid()
        fill.fore_color.rgb = color
    return chart


def add_target_line(chart, label, value, count):
    """python-pptx has no combo charts, so add a dashed line series in XML."""
    points = "".join(f'<c:pt idx="{i}"><c:v>{value}</c:v></c:pt>' for i in range(count))
    plot_area = chart._chartSpace.find(f".//{qn('c:plotArea')}")
    bar = plot_area.find(qn("c:barChart"))
    axis_ids = "".join(
        f'<c:axId val="{a.get("val")}"/>' for a in bar.findall(qn("c:axId")))

    line = etree.fromstring(
        f'<c:lineChart {nsdecls("c", "a")}>'
        '<c:grouping val="standard"/><c:varyColors val="0"/>'
        '<c:ser><c:idx val="1"/><c:order val="1"/>'
        f'<c:tx><c:v>{label}</c:v></c:tx>'
        '<c:spPr><a:ln w="28575"><a:solidFill><a:srgbClr val="1F4E79"/></a:solidFill>'
        '<a:prstDash val="dash"/></a:ln></c:spPr>'
        '<c:marker><c:symbol val="none"/></c:marker>'
        f'<c:val><c:numLit><c:ptCount val="{count}"/>{points}</c:numLit></c:val>'
        '<c:smooth val="0"/></c:ser>'
        f'<c:marker val="1"/>{axis_ids}</c:lineChart>')
    bar.addnext(line)


# ---------- Slide 1: Title ----------
slide = prs.slides.add_slide(prs.slide_layouts[6])
slide.background.fill.solid()
slide.background.fill.fore_color.rgb = NAVY
add_text(slide, "NOVACART", 1, 1.9, 11.3, 1.2, size=66, color=WHITE, bold=True)
add_text(slide, "A Profitability Turnaround Strategy", 1, 3.35, 11.3, 0.7,
         size=28, color=MINT)
add_text(slide, "Winter Consulting Capstone  |  Prepared by: Ravindra Saini",
         1, 5.6, 11.3, 0.5, color=WHITE)

def card(slide, x, y, w, h, heading, body, fill, color, size=14):
    add_shape(slide, x, y, w, h, fill)
    add_text(slide, heading, x + 0.2, y + 0.1, w - 0.4, 0.4, size=17, color=color, bold=True)
    add_text(slide, body, x + 0.2, y + 0.55, w - 0.4, h - 0.65, size=size, anchor=MSO_ANCHOR.TOP)


# Network arithmetic: 900 stores, ~55% mature metro, the rest assumed to match the Tier-2 example
MATURE, NEWER = 495, 405
mature_day = MATURE * 1500 * 17 / 1e7          # Rs. crore per day
newer_day = NEWER * 600 * -52 / 1e7
shock_day = (MATURE * 1500 + NEWER * 600) * 8 / 1e7   # assumed Rs. 8 per order shock

# ---------- Main 1: Diagnosis ----------
slide = new_slide("Losses start in the store network; the shock makes them urgent",
                  "NovaCart: #3 quick-commerce platform, ~20% share (leader ~2x), 900 dark stores, 42 cities")
card(slide, 0.6, 1.75, 3.87, 3.55, "1. Structural (FY26, pre-shock)",
     f"495 mature metro stores: +₹{mature_day:.2f} crore a day\n"
     f"405 newer stores: −₹{-newer_day:.2f} crore a day\n"
     "Net contribution is about zero, so central overheads leave the company loss-making.\n"
     "About ₹30 per order is needed to break even after overheads.", SOFT, BLUE, 16)
card(slide, 4.73, 1.75, 3.87, 3.55, "2. Competitive shock (FY27)",
     "Two deep-pocket entrants\n"
     "Deeper discounting\n"
     "Slower Tier-2 order growth\n"
     "Higher rider costs\n"
     f"Illustration: ₹5 more discount and ₹3 more delivery cost would lose ₹{shock_day:.2f} crore a day.",
     PINK, RED, 16)
card(slide, 8.86, 1.75, 3.87, 3.55, "3. How it flows through",
     "Orders: growth slows\n"
     "Stores: breakeven takes longer\n"
     "Cash: burn rises; runway about 18 months\n"
     "Investors: listing postponed, funding cools\n"
     "Revenue: brand ad budgets shift to larger rivals", SOFT, BLUE, 16)
add_shape(slide, 0.6, 5.55, 12.13, 1.2, NAVY)
add_text(slide, "Recommendation: make Profitability First (focus and densify) the primary path. "
                "Defend only strong metros, and add private labels once stores are stable.",
         0.85, 5.55, 11.7, 1.2, size=20, color=WHITE, bold=True)

# ---------- Main 2: Which stores can break even ----------
slide = new_slide("Metros can break even; weak stores and cities cannot without change",
                  "Illustrative FY26 economics per order, and a break-even path for newer / Tier-2 stores")
add_table(slide, [
    ["Per order", "Mature Metro", "New Tier-2"],
    ["Orders/day", "1,500", "600"],
    ["Platform revenue", "₹101", "₹76"],
    ["Delivery cost", "₹42", "₹48"],
    ["Dark store cost", "₹22", "₹55"],
    ["Discounts", "₹20", "₹25"],
    ["Contribution", "+₹17", "−₹52"],
], 0.6, 1.75, [2.4, 1.4, 1.4], 0.42, size=14, fills={(6, 1): MINT, (6, 2): PINK}, bold_rows=(6,))

STORE_COST_PER_DAY = 55 * 600
steps = [["Tier-2 step (cumulative)", "Before store cost", "Break-even orders/day"]]
for label, revenue, delivery, discount in [
    ("Today", 76, 48, 25), ("1. Discounts ₹25 → ₹20", 76, 48, 20),
    ("2. Delivery ₹48 → ₹42", 76, 42, 20), ("3. Revenue ₹76 → ₹90", 90, 42, 20),
]:
    margin = revenue - delivery - discount
    steps.append([label, f"₹{margin}", f"{STORE_COST_PER_DAY / margin:,.0f}"])
final = 28 - STORE_COST_PER_DAY / 1200
steps.append(["4. Orders 600 → 1,200", "₹28", f"Met (+₹{final:.2f})"])
add_table(slide, steps, 6.1, 1.75, [3.03, 1.6, 2.0], 0.49, size=14,
          fills={(5, c): MINT for c in range(3)})

card(slide, 0.6, 4.95, 3.87, 1.5, "Mature metros: yes",
     "Positive today. Route to ₹30: discounts ₹14, delivery ₹37, revenue ₹103.", MINT, GREEN)
card(slide, 4.73, 4.95, 3.87, 1.5, "Newer stores: only some",
     "Need all four steps. Review at month 6; merge or close those off track.", SOFT, BLUE)
card(slide, 8.86, 4.95, 3.87, 1.5, "10 weak cities: exit or pause",
     "Under 5% of orders but about 20% of losses.", PINK, RED)
add_text(slide, "Assumes store cost stays at ₹33,000 a day. Network average reaches ₹30 only if "
                "stores stuck near zero close or gain margin. Targets are illustrative.",
         0.6, 6.55, 12.13, 0.35, size=12, color=GREY)

# ---------- Main 3: Strategic options ----------
slide = new_slide("Focus and densify is the best primary path",
                  "Upside, risk and time to impact for each option")
add_table(slide, [
    ["Option", "Upside (for whom)", "Risk (severity)", "Time to impact", "Score"],
    ["A. Defend Share Through Scale", "Share and reach: customers, advertisers",
     "High: cash burn shortens runway", "Immediate", "2.75/5"],
    ["B. Profitability First: Focus and Densify", "Margin and runway: company, investors",
     "Medium: share and customer loss", "Short–medium term", "4.35/5"],
    ["C. Operating Model Redesign", "Margin, order value, availability: company, customers",
     "High: cash in stock, wastage, brand friction", "12–24 months", "3.10/5"],
], 0.6, 1.75, [3.0, 3.6, 2.93, 1.6, 1.0], 0.78, size=15,
    fills={(2, c): MINT for c in range(5)}, bold_rows=(2,))
card(slide, 0.6, 5.1, 3.87, 1.65, "Why B is primary",
     "Fixes the structural loss and protects the 18-month runway before the next fundraise.",
     MINT, GREEN, 15)
card(slide, 4.73, 5.1, 3.87, 1.65, "Why A only supports",
     "Defend share in strong metros. Matching discounts everywhere deepens losses.", SOFT, BLUE, 15)
card(slide, 8.86, 5.1, 3.87, 1.65, "Why C only supports",
     "Inventory ties up cash just when it is tight. Pilot private-label staples in dense metros.",
     SOFT, BLUE, 15)

# ---------- Main 4: Recommendation and trade-offs ----------
slide = new_slide("Focus where we can win, and accept a smaller footprint",
                  "Recommendation: balance profitability now, market position in metros and growth later")
for i, text in enumerate([
    "Exit or pause weak cities; concentrate stores in the strongest metros.",
    "Cut discounts in metros first, and test carefully elsewhere.",
    "Improve delivery productivity and operating efficiency.",
    "Review underperforming stores one by one.",
    "Pilot private labels and a higher-value assortment after stabilisation.",
]):
    y = 1.7 + i * 0.5
    add_shape(slide, 0.6, y + 0.02, 0.4, 0.4, GREEN, MSO_SHAPE.OVAL,
              str(i + 1), size=14, color=WHITE, bold=True)
    add_text(slide, text, 1.15, y, 11.5, 0.44, size=17)
card(slide, 0.6, 4.3, 5.97, 1.55, "What we will not pursue aggressively",
     "New stores in weak Tier-2 cities\nBlanket discount matching\nA full inventory-led shift now",
     PINK, RED, 15)
card(slide, 6.76, 4.3, 5.97, 1.55, "Trade-offs we consciously accept",
     "Some market share and city coverage\nSlower headline growth\nLater margin gains from private labels",
     SOFT, BLUE, 15)
add_shape(slide, 0.6, 6.05, 12.13, 0.75, MINT)
add_text(slide, "Second-order effect: if a discount cut loses 10% of orders, metro contribution still "
                "rises (₹17 → ₹21), but Tier-2 worsens (−₹52 → −₹53).",
         0.85, 6.05, 11.7, 0.75, size=16, color=NAVY, bold=True)

# ---------- Main 5: Roadmap, KPIs and risks ----------
slide = new_slide("Deliver in 18 months, tracking three KPIs and three risks",
                  "Phased plan, success criteria and risk response")
for i, (name, text, color) in enumerate([
    ("Months 0–3", "Diagnose stores and cities; stop weak-city expansion.", NAVY),
    ("Months 3–9", "Pilot discount and delivery changes; exit or pause weak cities.", BLUE),
    ("Months 9–18", "Scale what works; pilot private labels in dense metros.", GREEN),
]):
    x = 0.6 + i * 4.13
    add_shape(slide, x, 1.7, 3.95, 0.6, color, MSO_SHAPE.CHEVRON,
              name, size=18, color=WHITE, bold=True)
    add_text(slide, text, x + 0.2, 2.4, 3.5, 0.65, anchor=MSO_ANCHOR.TOP)
add_table(slide, [
    ["KPI", "Today", "Success by month 18"],
    ["Contribution per order (network)", "About ₹0", "Moving to ₹30"],
    ["Orders per store per day (newer stores)", "600", "1,200"],
    ["Monthly cash burn", "Rising", "Falls every quarter"],
], 0.6, 3.15, [5.53, 2.6, 4.0], 0.4, size=14)
add_table(slide, [
    ["Biggest risk", "How we manage it", "Trigger to act"],
    ["Price war lasts longer than expected", "Hold discounts to metro pilots; protect cash",
     "Runway below 12 months"],
    ["Customer and share loss in exited cities", "Pause before exit; move demand to nearby stores",
     "Metro retention falls"],
    ["Break-even path slips (orders, rider cost)", "Monthly store reviews; merge or close",
     "Off track at month 6"],
], 0.6, 5.0, [4.2, 5.13, 2.8], 0.45, size=14)

# ---------- Appendix: Calculations ----------
slide = new_slide("Appendix – Supporting Analysis",
                  "Illustrative calculations and assumptions")
add_table(slide, [
    ["Calculation", "Mature Metro", "New Tier-2"],
    ["Contribution per order", "₹17", "−₹52"],
    ["Break-even need after overheads", "₹30", "₹30"],
    ["Gap to target (target − contribution)", "₹13", "₹82"],
    ["Orders per day", "1,500", "600"],
    ["Daily improvement opportunity (gap × orders)", "₹19,500", "₹49,200"],
    ["Monthly improvement opportunity (daily × 30)", "₹5.85 lakh", "₹14.76 lakh"],
], 0.6, 1.75, [6.13, 3, 3], 0.52)
add_shape(slide, 0.6, 5.6, 12.13, 0.62, MINT)
add_text(slide, "Total illustrative monthly improvement opportunity: ₹20.61 lakh",
         0.85, 5.6, 11.7, 0.62, size=20, color=NAVY, bold=True)
add_text(slide,
         "Assumption: 30 operating days and unchanged daily order volume.\n"
         "Dataset limitation: Two representative store types, not 900 individual store records.",
         0.6, 6.35, 12.13, 0.55, size=14, color=GREY)

# ---------- Appendix: Network and shock ----------
slide = new_slide("Appendix – Network and Shock Estimates",
                  "Structural position before the shock, and an illustrative FY27 effect")
add_table(slide, [
    ["Store group", "Stores", "Orders/day each", "Contribution/order", "Per day"],
    ["Mature metro (about 55%)", "495", "1,500", "+₹17", f"+₹{mature_day:.2f} crore"],
    ["Newer and Tier-2 (about 45%)", "405", "600", "−₹52", f"−₹{-newer_day:.2f} crore"],
    ["Shock: ₹8 per order (assumed)", "900", "985,500 total", "−₹8", f"−₹{shock_day:.2f} crore"],
], 0.6, 1.8, [4.13, 1.3, 2.3, 2.4, 2.0], 0.65, size=16)
add_text(slide, "Assumptions: all newer stores match the Tier-2 example; order volumes are unchanged; "
                "the ₹8 shock (₹5 discount, ₹3 delivery) is illustrative, not case data.",
         0.6, 4.7, 12.13, 0.7, color=GREY)

# ---------- Appendix: Option scoring ----------
slide = new_slide("Appendix – Option Scoring Method",
                  "Weighted criteria, scored 1 (weak) to 5 (strong)")
add_table(slide, [
    ["Criterion", "Weight", "A. Scale", "B. Focus", "C. Model Redesign"],
    ["Profitability", "30%", "2", "5", "4"],
    ["Cash flow", "25%", "1", "5", "2"],
    ["Competition", "20%", "5", "3", "3"],
    ["Feasibility", "15%", "4", "4", "2"],
    ["Sustainability", "10%", "3", "4", "5"],
    ["Weighted score", "100%", "2.75", "4.35", "3.10"],
], 0.6, 1.8, [3.33, 1.5, 2.4, 2.5, 2.4], 0.6, size=18, fills={(6, 3): MINT}, bold_rows=(6,))
add_text(slide, "Note: Option scores are illustrative analyst assessments.",
         0.6, 6.3, 12.13, 0.4, size=14, color=GREY)

# ---------- Appendix: Visual analysis ----------
slide = new_slide("Appendix – Supporting Visual Analysis",
                  "Contribution per order and per day by store type (INR)")
RUPEES = "₹#,##0;−₹#,##0"
chart = add_chart(slide, "Final Contribution per Order", STORES, [17, -52],
                  0.6, 1.75, 5.9, 4.7, [GREEN, RED], RUPEES, -60, 40, 20)
add_target_line(chart, "Break-even need: ₹30", 30, len(STORES))
add_chart(slide, "Final Daily Contribution", STORES, [25500, -31200],
          6.83, 1.75, 5.9, 4.7, [GREEN, RED], RUPEES, -40000, 30000, 10000)
add_text(slide,
         "Dashed line: ₹30 needed to break even after overheads  |  "
         "Daily contribution = contribution per order × orders per day",
         0.6, 6.55, 12.13, 0.35, size=14, color=GREY)

# ---------- Appendix: Additional graphs ----------
slide = new_slide("Appendix – Additional Analysis Graphs",
                  "Gap to target, daily opportunity and option scores")
add_chart(slide, "Contribution Gap to ₹30 Target (per order)", STORES, [13, 82],
          0.6, 1.75, 3.9, 4.6, [BLUE, BLUE], "₹#,##0", 0, 100, 20)
add_chart(slide, "Daily Improvement Opportunity", STORES, [19500, 49200],
          4.71, 1.75, 3.9, 4.6, [BLUE, BLUE], "₹#,##0", 0, 60000, 10000)
add_chart(slide, "Strategic Option Assessment (out of 5)",
          ["Scale", "Focus and Densify", "Model Redesign"], [2.75, 4.35, 3.10],
          8.83, 1.75, 3.9, 4.6, [GREY, GREEN, GREY], "0.00", 0, 5, 1)
add_text(slide, "Note: Option scores are illustrative analyst assessments.",
         0.6, 6.5, 12.13, 0.35, size=14, color=GREY)

# Save presentation
os.makedirs("presentation", exist_ok=True)
output_path = "presentation/final_deck.pptx"
prs.save(output_path)

print("\nPRESENTATION CREATED SUCCESSFULLY!")
print("Saved at:", output_path)
print("Total slides:", len(prs.slides))