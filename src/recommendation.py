# Step 16: Final Strategic Recommendation

recommendation = {
    "Primary Strategy": "Option B - Profitability First: Focus and Densify (4.35/5)",
    "Action 1": "Exit or pause weak cities; concentrate stores in the strongest metros.",
    "Action 2": "Cut discounts in metros first, and test carefully elsewhere.",
    "Action 3": "Improve delivery productivity and operating efficiency.",
    "Action 4": "Review underperforming stores one by one.",
    "Action 5": "Pilot private labels and a higher-value assortment after stabilisation.",
    "Supporting A": "Defend share only in strong metros.",
    "Supporting C": "Add inventory-led private labels gradually.",
    "Not pursued aggressively": "Weak Tier-2 expansion, blanket discounting, full inventory shift now.",
    "Trade-offs accepted": "Some share and coverage, slower growth, later private-label gains.",
}

print("\nFINAL STRATEGIC RECOMMENDATION")
print("--------------------------------")

for action, description in recommendation.items():
    print(f"{action}: {description}")