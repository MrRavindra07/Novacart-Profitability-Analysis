# Step 18: Final Business Insights and Charts
import os

import matplotlib.pyplot as plt
import pandas as pd

TARGET = 30          # management target, contribution per order (Rs.)
DAYS = 30            # operating days per month
NAVY, BLUE, GREEN, RED, GREY = "#132748", "#1F4E79", "#0F8A72", "#C0392B", "#6E7A8C"


def money(value):
    return f"{'−' if value < 0 else ''}₹{abs(value):,.0f}"


def bar_chart(path, title, labels, values, ylabel, target=None):
    fig, ax = plt.subplots(figsize=(7, 4.8))
    colors = [GREEN if v >= 0 else RED for v in values]
    bars = ax.bar(labels, values, color=colors, width=0.6)
    ax.bar_label(bars, labels=[money(v) for v in values], padding=3, fontweight="bold")
    ax.set_title(title, color=NAVY, fontweight="bold", fontsize=14, pad=12)
    ax.set_ylabel(ylabel)
    ax.axhline(0, color=GREY, linewidth=1)
    if target is not None:
        ax.axhline(target, color=BLUE, linestyle="--", linewidth=2,
                   label=f"Target: ₹{target}")
        ax.legend(frameon=False, loc="lower left")
    ax.margins(y=0.15)
    ax.yaxis.set_major_formatter(lambda v, _: money(v))
    ax.grid(axis="y", color="#E3E8EF")
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    plt.close(fig)


# Load dataset
data = pd.read_csv("data/store_data.csv")

# Calculate contribution and improvement opportunity
data["contribution_per_order"] = (
    data["platform_revenue"] - data["delivery_cost"]
    - data["dark_store_cost"] - data["discounts"]
)
data["daily_contribution"] = data["orders_per_day"] * data["contribution_per_order"]
data["gap_to_target"] = (TARGET - data["contribution_per_order"]).clip(lower=0)
data["monthly_opportunity"] = data["gap_to_target"] * data["orders_per_day"] * DAYS

# Charts
os.makedirs("outputs/charts", exist_ok=True)
bar_chart("outputs/charts/final_contribution.png", "Contribution per Order",
          data["store_type"], data["contribution_per_order"],
          "Contribution (₹)", target=TARGET)
bar_chart("outputs/charts/final_daily_contribution.png", "Daily Store Contribution",
          data["store_type"], data["daily_contribution"], "Daily contribution (₹)")

# Final insights
print("\nFINAL BUSINESS INSIGHTS")
print("-----------------------")
for row in data.itertuples():
    print(f"{row.store_type}: {money(row.contribution_per_order)} per order, "
          f"{money(row.daily_contribution)} per day, "
          f"{money(row.gap_to_target)} gap to the {money(TARGET)} target")

total = data["monthly_opportunity"].sum()
print(f"\nTotal illustrative monthly improvement opportunity: ₹{total / 100000:.2f} lakh")
print("Key issue: Growth is not translating into sustainable contribution.")
print("Recommendation: Profitability First. Improve the economics of the "
      "existing network before expanding.")
print(f"Assumption: {DAYS} operating days and unchanged daily order volume.")
print("Limitation: Two representative store types, not 900 individual store records.")

print("\nCharts saved in outputs/charts")
