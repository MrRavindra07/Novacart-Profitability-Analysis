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
    style(heading.text_frame.paragraphs[0], size=34, color=NAVY, bold=True)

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

# ---------- Slide 2: Diagnosis ----------
slide = new_slide("Business Situation & Diagnosis",
                  "NovaCart faces a profitability challenge amid rising competition.")
stats = [("#3", "India's third-largest quick-commerce platform"),
         ("~20%", "Market share"),
         ("900", "Dark stores across 42 cities"),
         ("~18", "Months of cash runway")]
for i, (number, label) in enumerate(stats):
    x = 0.6 + i * 3.07
    add_shape(slide, x, 1.8, 2.89, 1.75, SOFT)
    add_text(slide, number, x, 1.9, 2.89, 0.85, size=44, color=BLUE,
             bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, label, x + 0.15, 2.8, 2.59, 0.6, size=14, align=PP_ALIGN.CENTER)

points = [
    "Competitive discounting and rising delivery costs are pressuring margins.",
    "Approximately 35% of stores are below breakeven volume.",
    "Around 10 cities generate less than 5% of orders but account for about 20% of losses.",
]
for i, text in enumerate(points):
    y = 3.9 + i * 0.68
    add_shape(slide, 0.6, y, 0.48, 0.48, BLUE, MSO_SHAPE.OVAL,
              str(i + 1), color=WHITE, bold=True)
    add_text(slide, text, 1.3, y, 11.4, 0.48, size=18)
add_shape(slide, 0.6, 6.05, 12.13, 0.7, PINK)
add_text(slide, "Key issue: Growth is not translating into sustainable contribution.",
         0.85, 6.05, 11.7, 0.7, size=18, color=RED, bold=True)

# ---------- Slide 3: Unit economics ----------
slide = new_slide("Unit Economics & Profitability",
                  "Illustrative FY26 economics per order")
add_table(slide, [
    ["Metric", "Mature Metro", "New Tier-2"],
    ["Orders/day", "1,500", "600"],
    ["Platform revenue", "₹101", "₹76"],
    ["Delivery cost", "₹42", "₹48"],
    ["Dark store cost", "₹22", "₹55"],
    ["Discounts", "₹20", "₹25"],
    ["Contribution/order", "+₹17", "−₹52"],
], 0.6, 1.8, [4.53, 3.8, 3.8], 0.6, size=18,
    fills={(6, 1): MINT, (6, 2): PINK}, bold_rows=(6,))
add_text(slide,
         "Contribution = Platform revenue − Delivery cost − Dark store cost − Discounts",
         0.6, 6.3, 12.13, 0.4, size=14, color=GREY)

# ---------- Slide 4: Strategic options ----------
slide = new_slide("Strategic Options Assessment",
                  "Three options compared on upside, risk and time to impact")
add_table(slide, [
    ["Strategic Option", "Upside", "Risk", "Time to Impact"],
    ["A. Growth First", "Market-share growth", "Higher cash burn", "Short-term"],
    ["B. Profitability First", "Better margins and lower losses",
     "Possible market-share loss", "Short–medium term"],
    ["C. Private Labels", "Higher margins and differentiation",
     "Working capital and wastage", "12–24 months"],
], 0.6, 1.8, [2.7, 3.53, 3.4, 2.5], 0.65, align_first=PP_ALIGN.CENTER,
    fills={(2, c): MINT for c in range(4)}, bold_rows=(2,))
add_text(slide, "OPTION SCORES", 0.6, 4.75, 12.13, 0.4, size=18, color=NAVY, bold=True)
scores = [("A. Growth First", "2.75/5", SOFT, NAVY),
          ("B. Profitability First", "4.35/5", MINT, GREEN),
          ("C. Private Labels", "3.10/5", SOFT, NAVY)]
for i, (name, score, fill, color) in enumerate(scores):
    x = 0.6 + i * 4.13
    add_shape(slide, x, 5.25, 3.87, 1.45, fill)
    add_text(slide, score, x, 5.35, 3.87, 0.8, size=40, color=color,
             bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, name, x, 6.15, 3.87, 0.4, align=PP_ALIGN.CENTER)

# ---------- Slide 5: Recommendation ----------
slide = new_slide("Recommended Strategy – Profitability First",
                  "Prioritise contribution improvement before aggressive expansion.")
actions = [
    "Focus on strong metro markets with attractive store economics.",
    "Reduce unnecessary discounts while monitoring customer retention.",
    "Improve delivery productivity and operating efficiency.",
    "Review underperforming stores and cities individually.",
    "Explore private labels gradually after operational stabilisation.",
]
for i, text in enumerate(actions):
    y = 1.8 + i * 0.82
    add_shape(slide, 0.6, y, 12.13, 0.68, SOFT)
    add_shape(slide, 0.75, y + 0.09, 0.5, 0.5, GREEN, MSO_SHAPE.OVAL,
              str(i + 1), color=WHITE, bold=True)
    add_text(slide, text, 1.5, y, 11, 0.68, size=18)
add_shape(slide, 0.6, 6.0, 12.13, 0.75, NAVY)
add_text(slide,
         "Recommendation: Improve the economics of the existing network before expanding.",
         0.85, 6.0, 11.7, 0.75, size=18, color=WHITE, bold=True)

# ---------- Slide 6: Roadmap, KPIs and risks ----------
slide = new_slide("Implementation Roadmap, KPIs & Risks",
                  "A phased approach to sustainable profitability")
phases = [
    "Diagnose store and city economics; identify improvement opportunities.",
    "Pilot discount optimisation and delivery-efficiency initiatives.",
    "Scale successful initiatives and review weak locations.",
]
for i, (text, color) in enumerate(zip(phases, [NAVY, BLUE, GREEN])):
    x = 0.6 + i * 4.13
    add_shape(slide, x, 1.75, 3.95, 0.7, color, MSO_SHAPE.CHEVRON,
              f"PHASE {i + 1}", size=18, color=WHITE, bold=True)
    add_text(slide, text, x + 0.2, 2.6, 3.4, 0.9, anchor=MSO_ANCHOR.TOP)

add_text(slide, "KPIs", 0.6, 3.65, 3, 0.4, size=20, color=NAVY, bold=True)
for i, kpi in enumerate(["Contribution per order", "Orders per store per day",
                         "Monthly cash burn"]):
    add_shape(slide, 0.6 + i * 4.13, 4.15, 3.87, 0.7, SOFT, text=kpi, bold=True)

for x, heading, body, fill, color in [
    (0.6, "Risks", "Market-share loss, customer dissatisfaction, employee impact "
                   "and persistent delivery costs.", PINK, RED),
    (6.76, "Mitigation", "Gradual changes, customer monitoring, employee redeployment "
                         "and regular performance reviews.", MINT, GREEN),
]:
    add_shape(slide, x, 5.15, 5.97, 1.55, fill)
    add_text(slide, heading, x + 0.25, 5.3, 5.4, 0.4, size=20, color=color, bold=True)
    add_text(slide, body, x + 0.25, 5.8, 5.5, 0.75, anchor=MSO_ANCHOR.TOP)

# ---------- Slide 7: Appendix calculations ----------
slide = new_slide("Appendix – Supporting Analysis",
                  "Illustrative calculations and assumptions")
add_table(slide, [
    ["Calculation", "Mature Metro", "New Tier-2"],
    ["Contribution per order", "₹17", "−₹52"],
    ["Management target per order", "₹30", "₹30"],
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

# ---------- Slide 8: Appendix visual analysis ----------
slide = new_slide("Appendix – Supporting Visual Analysis",
                  "Contribution per order and per day by store type (INR)")
RUPEES = "₹#,##0;−₹#,##0"
chart = add_chart(slide, "Final Contribution per Order", STORES, [17, -52],
                  0.6, 1.75, 5.9, 4.7, [GREEN, RED], RUPEES, -60, 40, 20)
add_target_line(chart, "Target: ₹30", 30, len(STORES))
add_chart(slide, "Final Daily Contribution", STORES, [25500, -31200],
          6.83, 1.75, 5.9, 4.7, [GREEN, RED], RUPEES, -40000, 30000, 10000)
add_text(slide,
         "Dashed line: management target of ₹30 per order  |  "
         "Daily contribution = contribution per order × orders per day",
         0.6, 6.55, 12.13, 0.35, size=14, color=GREY)

# ---------- Slide 9: Appendix additional graphs ----------
slide = new_slide("Appendix – Additional Analysis Graphs",
                  "Gap to target, daily opportunity and option scores")
add_chart(slide, "Contribution Gap to ₹30 Target (per order)", STORES, [13, 82],
          0.6, 1.75, 3.9, 4.6, [BLUE, BLUE], "₹#,##0", 0, 100, 20)
add_chart(slide, "Daily Improvement Opportunity", STORES, [19500, 49200],
          4.71, 1.75, 3.9, 4.6, [BLUE, BLUE], "₹#,##0", 0, 60000, 10000)
add_chart(slide, "Strategic Option Assessment (out of 5)",
          ["Growth First", "Profitability First", "Private Labels"], [2.75, 4.35, 3.10],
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
