# NovaCart Capstone
# Step 14: Strategic Options Assessment
import pandas as pd

OPTIONS = ["A. Defend Share Through Scale", "B. Focus and Densify", "C. Operating Model Redesign"]

assessment = pd.DataFrame({
    "Option": OPTIONS,
    "Upside": ["Share and reach (customers, advertisers)", "Margin and runway (company, investors)",
               "Margin and order value (company, customers)"],
    "Risk": ["High: cash burn", "Medium: share and customer loss",
             "High: cash in stock, wastage, brand friction"],
    "Time_to_Impact": ["Immediate", "Short–medium term", "12–24 months"],
})

ratings = pd.DataFrame({
    "Option": OPTIONS,
    "Revenue_Potential": ["High", "Medium", "High"],
    "Profitability_Impact": ["Low", "High", "High"],
    "Cash_Risk": ["High", "Low", "High"],
})

print("\nSTRATEGIC OPTIONS ASSESSMENT")
print("--------------------------------")
print(assessment.to_string(index=False))
print()
print(ratings.to_string(index=False))

# Step 15: Strategic Option Scoring (1 = weak, 5 = strong)
score_df = pd.DataFrame({
    "Option": OPTIONS,
    "Profitability": [2, 5, 4],
    "Cash_Flow": [1, 5, 2],
    "Competition": [5, 3, 3],
    "Feasibility": [4, 4, 2],
    "Sustainability": [3, 4, 5],
})

weights = {
    "Profitability": 0.30,
    "Cash_Flow": 0.25,
    "Competition": 0.20,
    "Feasibility": 0.15,
    "Sustainability": 0.10,
}

score_df["Weighted_Score"] = sum(
    score_df[column] * weight for column, weight in weights.items()
).round(2)
score_df = score_df.sort_values(by="Weighted_Score", ascending=False)

print("\nSTRATEGIC OPTION SCORING")
print("--------------------------------")
print("Weights: " + ", ".join(f"{k} {v:.0%}" for k, v in weights.items()))
print(score_df.to_string(index=False, formatters={"Weighted_Score": "{:.2f}".format}))

best = score_df.iloc[0]
print(f"\nRecommended option: {best['Option']} ({best['Weighted_Score']:.2f}/5)")
print("Note: Option scores are illustrative analyst assessments.")