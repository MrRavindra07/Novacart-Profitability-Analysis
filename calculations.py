# NovaCart Capstone Project: unit economics, opportunity analysis and charts
import os

import matplotlib.pyplot as plt
import pandas as pd

TARGET = 30          # management target, contribution per order (Rs.)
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
                   label=f"Target: ₹{target}")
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

# Step 7: Charts (same five as in the presentation)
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
          ["Growth First", "Profitability First", "Private Labels"],
          [2.75, 4.35, 3.10], [GREY, GREEN, GREY], "Illustrative score (out of 5)",
          fmt=lambda v: f"{v:.2f}", ylim=(0, 5))
print(f"\nSaved 5 charts to {OUT}")

# Step 8: Strategy analysis (as in the presentation)
options = pd.DataFrame(
    [["A. Growth First", "Market-share growth", "Higher cash burn", "Short-term", 2.75],
     ["B. Profitability First", "Better margins and lower losses",
      "Possible market-share loss", "Short–medium term", 4.35],
     ["C. Private Labels", "Higher margins and differentiation",
      "Working capital and wastage", "12–24 months", 3.10]],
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
    ("Market-share loss", "Gradual changes and customer monitoring"),
    ("Customer dissatisfaction", "Customer monitoring"),
    ("Employee impact", "Employee redeployment"),
    ("Persistent delivery costs", "Regular performance reviews"),
]
show("RISK ANALYSIS AND MITIGATION",
     [f"{risk} -> {action}" for risk, action in risks])

show("RECOMMENDATION: PROFITABILITY FIRST", [
    "Focus on strong metro markets with attractive store economics.",
    "Reduce unnecessary discounts while monitoring customer retention.",
    "Improve delivery productivity and operating efficiency.",
    "Review underperforming stores and cities individually.",
    "Explore private labels gradually after operational stabilisation.",
    "Improve the economics of the existing network before expanding.",
])

show("IMPLEMENTATION ROADMAP", [
    "Phase 1: Diagnose store and city economics; identify improvement opportunities.",
    "Phase 2: Pilot discount optimisation and delivery-efficiency initiatives.",
    "Phase 3: Scale successful initiatives and review weak locations.",
])

show("KPIs", ["Contribution per order", "Orders per store per day", "Monthly cash burn"])
