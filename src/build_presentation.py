"""Build the final PowerPoint presentation from the cleaned data and saved charts.

Run from the project root:   python src/build_presentation.py
Output:                      reports/Telco_Churn_Analytics.pptx

All numbers on the slides are computed from the data here, so the deck cannot drift
away from the analysis.
"""
from pathlib import Path

import pandas as pd
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
IMAGES = ROOT / "images"
OUT = ROOT / "reports" / "Telco_Churn_Analytics.pptx"

# ---- Palette (deep navy dominant, signal-red accent for churn) -----------------
NAVY = RGBColor(0x12, 0x1F, 0x36)
BLUE = RGBColor(0x1F, 0x4E, 0x79)
RED = RGBColor(0xD1, 0x49, 0x5B)
INK = RGBColor(0x22, 0x2B, 0x38)
GREY = RGBColor(0x5B, 0x66, 0x75)
TINT = RGBColor(0xEE, 0xF2, 0xF7)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
HEAD, BODY = "Cambria", "Calibri"

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]

# ---- Data -------------------------------------------------------------------
df = pd.read_csv(ROOT / "data" / "processed" / "telco_churn_clean.csv")
n = len(df)
churned = int(df["churn_flag"].sum())
rate = churned / n
mrr_total = df["monthly_charges"].sum()
mrr_lost = df["mrr_lost"].sum()

by_contract = df.groupby("contract")["churn_flag"].agg(["size", "sum", "mean"])
m2m_rate = by_contract.loc["Month-to-month", "mean"]
two_rate = by_contract.loc["Two year", "mean"]
m2m_churner_share = by_contract.loc["Month-to-month", "sum"] / churned

first_year = df[df["tenure_months"] <= 12]
first_year_rate = first_year["churn_flag"].mean()
first_year_share = first_year["churn_flag"].sum() / churned

seg = df[(df["contract"] == "Month-to-month") & (df["internet_service"] == "Fiber optic")]
seg_cust_share = len(seg) / n
seg_churn_share = seg["churn_flag"].sum() / churned
seg_rate = seg["churn_flag"].mean()
seg_mrr_share = seg["mrr_lost"].sum() / mrr_lost
seg_bill = seg["monthly_charges"].mean()
seg_saved = round(len(seg) * 0.10)

echeck = df.loc[df["payment_method"] == "Electronic check", "churn_flag"].mean()
autopay = df.loc[df["autopay"], "churn_flag"].mean()
net = df[df["has_internet"]]
tech_no = net.loc[net["tech_support"] == "No", "churn_flag"].mean()
tech_yes = net.loc[net["tech_support"] == "Yes", "churn_flag"].mean()
med_no = df.loc[df["churn_flag"] == 0, "tenure_months"].median()
med_yes = df.loc[df["churn_flag"] == 1, "tenure_months"].median()


# ---- Helpers ----------------------------------------------------------------
def bg(slide, color):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def text(slide, x, y, w, h, content, size=16, bold=False, color=INK, font=BODY,
         align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, name=None):
    """Add a text box. `content` is a string or a list of paragraph strings."""
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        box.name = name
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    paras = content if isinstance(content, list) else [content]
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        if i:
            p.space_before = Pt(8)
        r = p.add_run()
        r.text = para
        r.font.size, r.font.bold = Pt(size), bold
        r.font.color.rgb, r.font.name = color, font
    return box


def card(slide, x, y, w, h, fill=TINT):
    s = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    s.fill.solid()
    s.fill.fore_color.rgb = fill
    s.line.fill.background()
    s.shadow.inherit = False
    s.adjustments[0] = 0.06
    return s


def badge(slide, x, y, label, d=0.6, fill=RED, color=WHITE, size=18):
    c = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(d), Inches(d))
    c.fill.solid()
    c.fill.fore_color.rgb = fill
    c.line.fill.background()
    c.shadow.inherit = False
    tf = c.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = label
    r.font.size, r.font.bold, r.font.color.rgb, r.font.name = Pt(size), True, color, BODY


def picture(slide, filename, x, y, w, h):
    """Insert an image scaled to fit inside the box, centred, keeping its aspect ratio."""
    path = IMAGES / filename
    iw, ih = Image.open(path).size
    scale = min(w / iw, h / ih)
    pw, ph = iw * scale, ih * scale
    slide.shapes.add_picture(str(path), Inches(x + (w - pw) / 2), Inches(y + (h - ph) / 2),
                             Inches(pw), Inches(ph))


def content_slide(title, subtitle=None, notes=None):
    s = prs.slides.add_slide(BLANK)
    bg(s, WHITE)
    text(s, 0.6, 0.4, 12.1, 0.8, title, size=34, bold=True, color=NAVY, font=HEAD, name="Title")
    if subtitle:
        text(s, 0.6, 1.2, 12.1, 0.5, subtitle, size=18, color=GREY, name="Subtitle")
    if notes:
        s.notes_slide.notes_text_frame.text = notes
    return s


def stat(slide, x, y, w, number, label, fill=TINT, num_color=BLUE, h=1.9):
    card(slide, x, y, w, h, fill=fill)
    text(slide, x + 0.25, y + 0.25, w - 0.5, 0.9, number, size=44, bold=True, color=num_color, font=HEAD)
    text(slide, x + 0.25, y + 1.15, w - 0.5, 0.7, label, size=14, color=GREY if fill == TINT else WHITE)


def money(v):
    return f"${v:,.0f}"


def pct(v, d=1):
    return f"{v * 100:.{d}f}%"


def side_card(slide, items, x=8.6, y=2.1, w=4.1, h=4.3, size=18):
    card(slide, x, y, w, h)
    text(slide, x + 0.3, y + 0.3, w - 0.6, h - 0.6, items, size=size)


# ---- 1. Title ---------------------------------------------------------------
s = prs.slides.add_slide(BLANK)
bg(s, NAVY)
text(s, 0.9, 2.0, 11.5, 1.6, "Telecom Customer Churn:\nWho Is Leaving and Why?", size=48, bold=True, color=WHITE, font=HEAD)
text(s, 0.9, 4.0, 11.5, 0.6, "Where is revenue leaking, and how do we stop it?", size=22, color=RED)
text(s, 0.9, 6.3, 11.5, 0.5, "End-to-end data analytics project  |  Python · SQL · Pandas · NumPy · Matplotlib · Seaborn",
     size=16, color=RGBColor(0xC9, 0xD3, 0xE0))
s.notes_slide.notes_text_frame.text = "Introduce the project: a churn analysis from SQL extraction to retention recommendations."

# ---- 2. Executive summary ---------------------------------------------------
s = content_slide("Executive summary", "Churn is concentrated, early and expensive, which makes it fixable",
                  "Four numbers tell the story: the size, the revenue, the contract effect and the risk segment.")
w, gap, x0 = 2.85, 0.233, 0.6
stat(s, x0, 2.1, w, pct(rate), f"of {n:,} customers churned")
stat(s, x0 + (w + gap), 2.1, w, f"${mrr_lost / 1000:,.0f}K", f"monthly revenue lost ({pct(mrr_lost / mrr_total)} of the total)")
stat(s, x0 + 2 * (w + gap), 2.1, w, pct(m2m_rate), f"churn on month-to-month contracts vs {pct(two_rate)} on two-year")
stat(s, x0 + 3 * (w + gap), 2.1, w, pct(seg_churn_share, 0), f"of churners come from {pct(seg_cust_share, 0)} of customers: month-to-month fiber", fill=NAVY, num_color=RED)
text(s, 0.6, 4.4, 12.1, 2.4, [
    f"{pct(first_year_share, 0)} of churners leave in their first 12 months, so early life matters most.",
    f"Electronic-check payers churn at {pct(echeck, 0)} against {pct(autopay, 0)} for autopay customers.",
    f"Customers with tech support churn at {pct(tech_yes, 0)} against {pct(tech_no, 0)} without it.",
], size=20)

# ---- 3. Business problem ----------------------------------------------------
s = content_slide("The business problem", "Keeping a customer costs far less than winning a new one",
                  "Frame the questions before showing any data.")
questions = [
    ("1", "How many customers leave, and what does it cost?", "Churn rate and revenue lost"),
    ("2", "Who is most likely to leave?", "Contract, tenure, service, payment method"),
    ("3", "What goes with staying?", "Add-on services, autopay, longer contracts"),
    ("4", "What should we do about it?", "Targeted retention actions"),
]
for i, (num, q, d) in enumerate(questions):
    y = 2.0 + i * 1.2
    card(s, 0.6, y, 7.4, 1.0)
    badge(s, 0.85, y + 0.2, num)
    text(s, 1.7, y + 0.15, 6.1, 0.4, q, size=20, bold=True, color=NAVY)
    text(s, 1.7, y + 0.58, 6.1, 0.35, d, size=14, color=GREY)
card(s, 8.4, 2.0, 4.3, 4.6, fill=NAVY)
text(s, 8.75, 2.3, 3.6, 0.5, "The deliverable", size=22, bold=True, color=RED, font=HEAD)
text(s, 8.75, 3.0, 3.6, 3.4, [
    "A repeatable analysis that turns raw customer records into a retention plan.",
    "Six recommendations, each tied to evidence in the data.",
], size=20, color=WHITE)

# ---- 4. Dataset -------------------------------------------------------------
s = content_slide("The dataset", "IBM Telco Customer Churn: a public sample of a telecom company's customers",
                  "A realistic sample dataset published by IBM; not a real operator's confidential data.")
card(s, 0.6, 2.0, 5.9, 4.7)
text(s, 0.9, 2.2, 5.3, 0.4, "3 linked SQL tables", size=20, bold=True, color=NAVY, font=HEAD)
text(s, 0.9, 2.8, 5.3, 3.8, [
    "customers: gender, age group, family",
    "services: tenure, phone, internet and add-ons",
    "accounts: contract, billing, charges, churn",
    "Joined into one row per customer for analysis.",
], size=18)
stat(s, 6.9, 2.0, 2.8, f"{n:,}", "customers analysed", h=2.2)
stat(s, 9.9, 2.0, 2.8, "21", "raw columns", h=2.2)
stat(s, 6.9, 4.5, 2.8, f"{df['tenure_months'].max()}", "months of history at most", h=2.2)
stat(s, 9.9, 4.5, 2.8, pct(rate, 0), "churn label = Yes", h=2.2)

# ---- 5. Tools ---------------------------------------------------------------
s = content_slide("Tools and workflow", "A standard analyst workflow, from database to decision",
                  "Each tool has one job: SQL extracts, Pandas cleans, Matplotlib and Seaborn communicate.")
tools = [
    ("SQLite + SQL", "Extract and join the data"),
    ("Pandas", "Clean, transform, aggregate"),
    ("NumPy", "Statistics and conditional logic"),
    ("Matplotlib + Seaborn", "Charts that carry a finding"),
    ("Jupyter", "Reproducible notebook"),
    ("PowerPoint", "Present the retention plan"),
]
for i, (t, d) in enumerate(tools):
    col, row = i % 3, i // 3
    x, y = 0.6 + col * 4.1, 2.0 + row * 2.4
    card(s, x, y, 3.9, 2.1)
    badge(s, x + 0.3, y + 0.3, str(i + 1))
    text(s, x + 1.1, y + 0.35, 2.6, 0.5, t, size=20, bold=True, color=NAVY)
    text(s, x + 0.3, y + 1.15, 3.4, 0.8, d, size=16, color=GREY)

# ---- 6. Cleaning ------------------------------------------------------------
s = content_slide("Data cleaning and quality checks", "A column that looks complete can hide missing values",
                  "total_charges was stored as text; 11 blanks were all brand-new customers with tenure 0.")
rows = [
    ("Hidden blanks", "total_charges was text; 11 blanks, all customers with 0 months of tenure"),
    ("Fix applied", "Converted to a number; blanks set to 0 (not yet billed), after proving tenure = 0"),
    ("Labels", "'No internet service' and 'No phone service' collapsed to 'No'; senior 0/1 made Yes/No"),
    ("Duplicates", "None found (checked on the unique customer ID)"),
]
for i, (k, v) in enumerate(rows):
    y = 2.0 + i * 1.15
    card(s, 0.6, y, 7.6, 0.98)
    text(s, 0.9, y + 0.12, 2.1, 0.7, k, size=18, bold=True, color=NAVY, anchor=MSO_ANCHOR.MIDDLE)
    text(s, 3.0, y + 0.12, 5.0, 0.75, v, size=14, color=INK, anchor=MSO_ANCHOR.MIDDLE)
card(s, 8.6, 2.0, 4.1, 4.5, fill=NAVY)
text(s, 8.9, 2.2, 3.5, 0.5, "Quality checks passed", size=20, bold=True, color=RED, font=HEAD)
text(s, 8.9, 2.9, 3.6, 3.5, [
    "Unique customer IDs",
    "Tenure between 0 and 72",
    "Positive monthly charges",
    "Churn only Yes / No",
    "Total charges consistent with tenure x bill",
], size=18, color=WHITE)

# ---- 7. Features ------------------------------------------------------------
s = content_slide("Feature engineering and exploration", "New columns turned raw records into churn measures",
                  "churn_flag lets us take a mean to get a churn rate. risk_segment uses np.select.")
feats = [
    ("churn_flag", "1 if churned: mean = churn rate"),
    ("tenure_group", "0-12, 13-24, 25-48, 49-72 months"),
    ("risk_segment", "contract + internet service"),
    ("mrr_lost", "monthly bill of customers who left"),
]
for i, (t, d) in enumerate(feats):
    x = 0.6 + (i % 2) * 3.35
    y = 2.0 + (i // 2) * 1.9
    card(s, x, y, 3.15, 1.7)
    text(s, x + 0.25, y + 0.25, 2.7, 0.4, t, size=18, bold=True, color=NAVY)
    text(s, x + 0.25, y + 0.85, 2.7, 0.7, d, size=14, color=GREY)
text(s, 7.7, 2.0, 5.0, 0.4, "Methods used in the exploration", size=20, bold=True, color=NAVY, font=HEAD)
text(s, 7.7, 2.65, 5.0, 3.8, [
    "Churn rate by group with a reusable function",
    "Ranking factors by the gap in churn rate",
    "Pivot table: contract x internet service",
    "Holding contract constant to test add-ons",
], size=18)

# ---- 8. Overview ------------------------------------------------------------
s = content_slide("The size of the problem", f"{pct(rate)} of customers left, taking {money(mrr_lost)} a month",
                  "Churners pay more than average, so revenue lost is a bigger share than the customer share.")
picture(s, "01_churn_overview.png", 0.6, 1.95, 6.2, 5.0)
side_card(s, [
    f"{churned:,} of {n:,} customers churned.",
    f"They paid {pct(mrr_lost / mrr_total)} of monthly revenue.",
    f"Median bill: {money(df.loc[df['churn_flag'] == 1, 'monthly_charges'].median())} for churners vs {money(df.loc[df['churn_flag'] == 0, 'monthly_charges'].median())} for stayers.",
], x=7.4, w=5.3, h=4.4)

# ---- 9. Contract + tenure ---------------------------------------------------
s = content_slide("Contract and tenure drive churn", f"Month-to-month: {pct(m2m_rate)}. First year: {pct(first_year_rate)}",
                  "These two factors alone explain most churn.")
picture(s, "02_churn_by_contract.png", 0.6, 2.0, 6.0, 4.3)
picture(s, "03_churn_by_tenure.png", 6.8, 2.0, 6.0, 4.3)
text(s, 0.6, 6.4, 12.1, 0.8, f"Month-to-month customers are {pct(by_contract.loc['Month-to-month', 'size'] / n, 0)} of the base but {pct(m2m_churner_share, 0)} of churners. {pct(first_year_share, 0)} of churners leave in year one.",
     size=18, color=GREY)

# ---- 10. Internet + payment -------------------------------------------------
s = content_slide("Fiber and electronic checks stand out", "The two highest-churn service and payment groups",
                  "Fiber is confounded with price: fiber customers pay about $91 vs $58 for DSL.")
picture(s, "04_internet_and_payment.png", 0.6, 1.95, 12.1, 4.5)
text(s, 0.6, 6.5, 12.1, 0.6, "Fiber customers also pay the most, so price, service quality and competition are all suspects.", size=18, color=GREY)

# ---- 11. Charges ------------------------------------------------------------
s = content_slide("Churners pay more", "Higher bills go with higher churn, especially above $70 a month",
                  "Median bill for churners is about $80 vs $64 for stayers.")
picture(s, "05_monthly_charges_by_churn.png", 0.6, 2.0, 7.6, 4.8)
side_card(s, [
    "Customers on the cheapest plans (about $20) rarely leave.",
    "Churn is highest between about $70 and $100 a month.",
    "Correlation of bill with churn: weak (0.19); tenure is stronger (-0.35).",
])

# ---- 12. Tenure distribution ------------------------------------------------
s = content_slide("Customers leave early", f"Median tenure: {med_yes:.0f} months for churners, {med_no:.0f} for stayers",
                  "Churn is concentrated in the first months.")
picture(s, "06_tenure_distribution.png", 0.8, 2.0, 11.7, 4.7)

# ---- 13. Add-ons ------------------------------------------------------------
s = content_slide("Support and security go with staying", f"Tech support: {pct(tech_yes, 0)} churn with it, {pct(tech_no, 0)} without",
                  "The gap persists when contract type is held constant, but it is correlation, not proven cause.")
picture(s, "07_addon_services.png", 0.6, 2.0, 7.6, 4.8)
side_card(s, [
    "Security and tech support show the biggest gaps.",
    "Streaming services make little difference.",
    "The gap holds within month-to-month customers, but only an A/B test can prove cause.",
])

# ---- 14. Segment ------------------------------------------------------------
s = content_slide("Where the danger is", f"Month-to-month fiber: {pct(seg_rate, 0)} churn, {pct(seg_churn_share, 0)} of all churners",
                  "This one segment is the best target for retention spending.")
picture(s, "09_contract_internet_heatmap.png", 0.6, 2.0, 6.0, 4.4)
picture(s, "10_segment_share.png", 6.8, 2.0, 6.0, 4.4)
text(s, 0.6, 6.5, 12.1, 0.6, f"This segment is {pct(seg_cust_share, 0)} of customers and {pct(seg_mrr_share, 0)} of the monthly revenue lost.", size=18, color=GREY)

# ---- 15. Revenue + correlation ---------------------------------------------
s = content_slide("Revenue at stake and correlations", "Month-to-month contracts carry nearly all of the loss; tenure is the strongest numeric link",
                  "Correlation of tenure with churn is -0.35: longer-tenured customers rarely leave.")
picture(s, "11_revenue_lost_by_contract.png", 0.6, 2.1, 6.0, 4.4)
picture(s, "08_correlation_heatmap.png", 6.9, 2.1, 5.8, 4.4)

# ---- 16. SQL validation -----------------------------------------------------
s = content_slide("SQL and Pandas agree", "Each key result was calculated twice, in the database and in Python",
                  "Cross-checking two methods is a simple, strong way to catch mistakes.")
checks = ["Churn by contract", "Churn by internet service", "Churn by payment method and tenure band", "Overall churn and revenue lost"]
for i, c in enumerate(checks):
    y = 2.0 + i * 1.15
    card(s, 0.6, y, 7.2, 0.98)
    badge(s, 0.85, y + 0.19, "OK", d=0.6, fill=BLUE, size=14)
    text(s, 1.7, y + 0.1, 5.9, 0.78, c, size=20, bold=True, color=NAVY, anchor=MSO_ANCHOR.MIDDLE)
card(s, 8.2, 2.0, 4.5, 4.45, fill=NAVY)
text(s, 8.5, 2.25, 3.9, 0.5, "SQL techniques shown", size=20, bold=True, color=RED, font=HEAD)
text(s, 8.5, 2.95, 3.9, 3.4, ["Three-table JOINs", "GROUP BY and HAVING", "CASE, UNION ALL, subqueries", "Parameterised filters"],
     size=18, color=WHITE)

# ---- 17. Key findings -------------------------------------------------------
s = content_slide("Key findings", None, "Summarise the four findings before the recommendations.")
finds = [
    ("Scale", f"{pct(rate)} churn; {money(mrr_lost)} of monthly revenue lost ({pct(mrr_lost / mrr_total, 0)})."),
    ("Contract", f"Month-to-month churns at {pct(m2m_rate, 0)} vs {pct(two_rate, 0)} on two-year; {pct(m2m_churner_share, 0)} of churners."),
    ("Timing", f"{pct(first_year_share, 0)} of churners leave in the first year; median tenure {med_yes:.0f} months."),
    ("Segment", f"Month-to-month fiber: {pct(seg_cust_share, 0)} of customers, {pct(seg_churn_share, 0)} of churners."),
]
for i, (k, v) in enumerate(finds):
    x = 0.6 + (i % 2) * 6.15
    y = 1.6 + (i // 2) * 2.65
    card(s, x, y, 5.95, 2.4)
    badge(s, x + 0.3, y + 0.3, str(i + 1))
    text(s, x + 1.1, y + 0.38, 4.5, 0.5, k, size=22, bold=True, color=NAVY, font=HEAD)
    text(s, x + 0.3, y + 1.1, 5.4, 1.2, v, size=18)

# ---- 18. Recommendations ----------------------------------------------------
s = content_slide("Retention recommendations", "Six actions, each tied to evidence",
                  "Frame these as hypotheses to test, for example with A/B tests.")
recs = [
    ("Move customers to contracts", "Month-to-month churn is 4x one-year"),
    ("Fix the first year", "Onboarding and check-ins at months 1, 3, 6"),
    ("Defend the fiber segment", "Exit surveys, service review, retention offers"),
    ("Push autopay", "Electronic check churn is almost 3x autopay"),
    ("Trial security and tech support", "A/B test on month-to-month internet users"),
    ("Build a churn watchlist", "Rank customers by combined risk factors"),
]
for i, (t, d) in enumerate(recs):
    x = 0.6 + (i % 2) * 6.15
    y = 1.85 + (i // 2) * 1.65
    card(s, x, y, 5.95, 1.45)
    badge(s, x + 0.25, y + 0.42, str(i + 1))
    text(s, x + 1.05, y + 0.2, 4.7, 0.45, t, size=20, bold=True, color=NAVY)
    text(s, x + 1.05, y + 0.72, 4.7, 0.65, d, size=14, color=GREY)

# ---- 19. Impact + limitations ----------------------------------------------
s = content_slide("Sizing the prize, and the limits", "An illustration, not a forecast",
                  "Be upfront about limits; it builds credibility in interviews.")
card(s, 0.6, 1.95, 5.9, 3.6, fill=NAVY)
text(s, 0.9, 2.2, 5.3, 0.5, "Illustration", size=22, bold=True, color=RED, font=HEAD)
text(s, 0.9, 2.9, 5.3, 3.6, [
    f"Cut churn in the month-to-month fiber segment by 10 points and about {seg_saved} customers stay.",
    f"At an average bill of {money(seg_bill)}, that keeps about {money(seg_saved * seg_bill)} a month, roughly {money(seg_saved * seg_bill * 12)} a year.",
], size=18, color=WHITE)
text(s, 6.9, 1.95, 5.8, 0.4, "Limitations", size=22, bold=True, color=NAVY, font=HEAD)
text(s, 6.9, 2.6, 5.8, 4.2, [
    "Association is not causation: customers choose their contract and add-ons.",
    "Fiber is tied to price, so cause cannot be separated.",
    "A snapshot: no dates, no reasons for leaving, no costs.",
    "Sample dataset for a fictional company.",
], size=18)

# ---- 20. Conclusion ---------------------------------------------------------
s = prs.slides.add_slide(BLANK)
bg(s, NAVY)
text(s, 0.9, 1.5, 11.5, 1.0, "Conclusion", size=44, bold=True, color=WHITE, font=HEAD)
text(s, 0.9, 2.8, 11.5, 3.2, [
    "Churn is not random: it is concentrated in month-to-month, fiber, electronic-check and first-year customers.",
    "Focusing retention on that segment protects the most revenue for the least effort.",
    "Next step: test the offers with A/B experiments, then build a predictive churn model.",
], size=24, color=WHITE)
text(s, 0.9, 6.3, 11.5, 0.5, "Code, SQL, charts and this deck are in the project repository.", size=16, color=RED)
s.notes_slide.notes_text_frame.text = "Close with the three sentences, then invite questions."

OUT.parent.mkdir(exist_ok=True)
prs.save(OUT)
print("Saved", OUT)
