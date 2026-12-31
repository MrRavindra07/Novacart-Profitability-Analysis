# NovaCart Capstone Project: unit economics, opportunity analysis and charts
import os

import matplotlib.pyplot as plt
import pandas as pd

TARGET = 30          # break-even need after overheads, per order (Rs.)
DAYS = 30            # operating days per month
OUT = "outputs/charts"
NAVY, BLUE, GREEN, RED, GREY = "#132748", "#1F4E79", "#0F8A72", "#C0392B", "#6E7A8C"


def section(title, columns):
    print(f"\n{title}\n" + "-" * len(title))
    print(data[["store_type"] + columns].to_string(index=False))


def money(value):
    return f"{'−' if value < 0 else ''}₹{abs(value):,.0f}"


def bar_chart(filename, title, labels, values, colors, ylabel,
              fmt=money, target=None, ylim=None):
    fig, ax = plt.subplots(figsize=(7, 4.8))
    bars = ax.bar(labels, values, color=colors, width=0.6)
    ax.bar_label(bars, labels=[fmt(v) for v in values], padding=3, fontweight="bold")
    ax.set_title(title, color=NAVY, fontweight="bold", fontsize=14, pad=12)
    ax.set_ylabel(ylabel)
    ax.axhline(0, color=GREY, linewidth=1)
    if target is not None:
        ax.axhline(target, color=BLUE, linestyle="--", linewidth=2,
                   label=f"Break-even need: ₹{target}")
        ax.legend(frameon=False, loc="lower left")
    ax.margins(y=0.15)
    if ylim:
        ax.set_ylim(*ylim)
    if fmt is money:
        ax.yaxis.set_major_formatter(lambda v, _: money(v))
    ax.grid(axis="y", color="#E3E8EF")
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(f"{OUT}/{filename}", dpi=200)
    plt.show()
    plt.close(fig)


# Load the dataset
data = pd.read_csv("data/store_data.csv")

# Step 1: Contribution per order
data["contribution_per_order"] = (
    data["platform_revenue"] - data["delivery_cost"]
    - data["dark_store_cost"] - data["discounts"]
)

# Step 2: Daily and monthly contribution
data["daily_contribution"] = data["orders_per_day"] * data["contribution_per_order"]
data["monthly_contribution"] = data["daily_contribution"] * DAYS
section("UNIT ECONOMICS",
        ["contribution_per_order", "daily_contribution", "monthly_contribution"])

# Step 3: Gap to target and improvement opportunity
data["gap_to_target"] = (TARGET - data["contribution_per_order"]).clip(lower=0)
data["daily_improvement_opportunity"] = data["gap_to_target"] * data["orders_per_day"]
data["monthly_improvement_opportunity"] = data["daily_improvement_opportunity"] * DAYS
section("IMPROVEMENT OPPORTUNITY",
        ["gap_to_target", "daily_improvement_opportunity",
         "monthly_improvement_opportunity"])
total = data["monthly_improvement_opportunity"].sum()
print(f"\nTotal monthly improvement opportunity: ₹{total / 100000:.2f} lakh")


# Step 4: Store assessment and priority
def assess_store(contribution):
    if contribution >= TARGET:
        return "Meets Target", "Low Priority"
    if contribution >= 0:
        return "Needs Improvement", "Medium Priority"
    return "Priority Review", "High Priority"


data["store_status"], data["improvement_priority"] = zip(
    *data["contribution_per_order"].map(assess_store))
section("STORE ASSESSMENT", ["store_status", "improvement_priority"])

# Step 5: Break-even gap
data["gap_to_zero"] = (-data["contribution_per_order"]).clip(lower=0)
data["daily_gap_to_zero"] = data["gap_to_zero"] * data["orders_per_day"]
section("BREAK-EVEN GAP", ["gap_to_zero", "daily_gap_to_zero"])

# Step 6: Sensitivity (orders +/-10%, contribution per order held constant)
data["daily_orders_up_10"] = (data["daily_contribution"] * 1.10).round()
data["daily_orders_down_10"] = (data["daily_contribution"] * 0.90).round()
section("SENSITIVITY ANALYSIS",
        ["daily_contribution", "daily_orders_up_10", "daily_orders_down_10"])

# Step 7: Tier-2 break-even path (daily store cost held constant)
tier2 = data.set_index("store_type").loc["New Tier-2"]
store_cost_per_day = tier2["dark_store_cost"] * tier2["orders_per_day"]
steps = [("Today", 76, 48, 25), ("Lower discounts", 76, 48, 20),
         ("Lower delivery cost", 76, 42, 20), ("Higher revenue per order", 90, 42, 20)]
print("\nTIER-2 BREAK-EVEN PATH (illustrative targets)\n" + "-" * 45)
for label, revenue, delivery, discount in steps:
    margin = revenue - delivery - discount
    print(f"{label}: ₹{margin} before store cost, "
          f"{store_cost_per_day / margin:,.0f} orders/day to break even")
print(f"At 1,200 orders/day: ₹{28 - store_cost_per_day / 1200:.2f} contribution per order")

# Trade-off: discount cut where 10% of orders are lost
print("\nIF ORDERS FALL 10% AFTER A DISCOUNT CUT\n" + "-" * 39)
for name, new_discount in [("New Tier-2", 20), ("Mature Metro", 14)]:
    row = data.set_index("store_type").loc[name]
    store_cost = row["dark_store_cost"] / 0.90
    after = row["platform_revenue"] - row["delivery_cost"] - store_cost - new_discount
    print(f"{name}: {money(row['contribution_per_order'])} → {money(after)}")

# Step 8: Charts (same five as in the presentation)
os.makedirs(OUT, exist_ok=True)
stores = data["store_type"]
signs = [GREEN if v >= 0 else RED for v in data["contribution_per_order"]]

bar_chart("final_contribution.png", "Contribution per Order", stores,
          data["contribution_per_order"], signs, "Contribution (₹)", target=TARGET)
bar_chart("final_daily_contribution.png", "Daily Store Contribution", stores,
          data["daily_contribution"], signs, "Daily contribution (₹)")
bar_chart("contribution_gap.png", f"Contribution Gap to ₹{TARGET} Target", stores,
          data["gap_to_target"], BLUE, "Improvement needed per order (₹)")
bar_chart("daily_improvement.png", "Daily Improvement Opportunity", stores,
          data["daily_improvement_opportunity"], BLUE, "Potential daily improvement (₹)")

# Option scores are illustrative analyst assessments, not calculated from the data
bar_chart("option_scores.png", "Strategic Option Assessment",
          ["Scale", "Focus and Densify", "Model Redesign"],
          [2.75, 4.35, 3.10], [GREY, GREEN, GREY], "Illustrative score (out of 5)",
          fmt=lambda v: f"{v:.2f}", ylim=(0, 5))
print(f"\nSaved 5 charts to {OUT}")

# Network view: about 55% of 900 stores are mature metro; the rest assumed to match Tier-2
mature_day = 495 * 1500 * 17
newer_day = 405 * 600 * -52
print("\nNETWORK CONTRIBUTION PER DAY (before the FY27 shock)\n" + "-" * 52)
print(f"Mature metro stores: ₹{mature_day / 1e7:.2f} crore")
print(f"Newer stores: −₹{-newer_day / 1e7:.2f} crore")
print(f"Net: about zero ({money(mature_day + newer_day)})")
print(f"Illustrative shock of ₹8 per order: −₹{(495 * 1500 + 405 * 600) * 8 / 1e7:.2f} crore a day")

# Step 9: Strategy analysis (as in the presentation)
options = pd.DataFrame(
    [["A. Defend Share Through Scale", "Market-share growth", "Higher cash burn", "Short-term", 2.75],
     ["B. Profitability First: Focus and Densify", "Better margins and lower losses",
      "Possible market-share loss", "Short–medium term", 4.35],
     ["C. Operating Model Redesign", "Higher margin and order value",
      "Cash in stock, wastage, brand friction", "12–24 months", 3.10]],
    columns=["Option", "Upside", "Risk", "Time to impact", "Score (out of 5)"])


def show(title, lines):
    print(f"\n{title}\n" + "-" * len(title))
    for line in lines:
        print(f"- {line}")


print("\nSTRATEGY ANALYSIS\n-----------------")
print(options.to_string(index=False))

show("RISK INSIGHTS", [
    "Approximately 35% of stores are below breakeven volume.",
    "Around 10 cities give less than 5% of orders but about 20% of losses.",
    "Cash runway is approximately 18 months.",
    "Competitive discounting and rising delivery costs are pressuring margins.",
])

risks = [
    ("Price war lasts longer than expected", "Hold discounts to metro pilots; protect cash"),
    ("Customer and share loss in exited cities", "Pause before exit; move demand to nearby stores"),
    ("Break-even path slips", "Monthly store reviews; merge or close"),
]
show("RISK ANALYSIS AND MITIGATION",
     [f"{risk} -> {action}" for risk, action in risks])

show("RECOMMENDATION: PROFITABILITY FIRST (FOCUS AND DENSIFY)", [
    "Exit or pause weak cities; concentrate stores in the strongest metros.",
    "Cut discounts in metros first, and test carefully elsewhere.",
    "Improve delivery productivity and operating efficiency.",
    "Review underperforming stores one by one.",
    "Pilot private labels and a higher-value assortment after stabilisation.",
])

show("WHAT NOT TO PURSUE AGGRESSIVELY",
     ["New stores in weak Tier-2 cities", "Blanket discount matching",
      "A full inventory-led shift now"])

show("TRADE-OFFS ACCEPTED",
     ["Some market share and city coverage", "Slower headline growth",
      "Later margin gains from private labels"])

show("IMPLEMENTATION ROADMAP", [
    "Months 0–3: Diagnose stores and cities; stop weak-city expansion.",
    "Months 3–9: Pilot discount and delivery changes; exit or pause weak cities.",
    "Months 9–18: Scale what works; pilot private labels in dense metros.",
])

show("KPIs", ["Contribution per order", "Orders per store per day", "Monthly cash burn"])