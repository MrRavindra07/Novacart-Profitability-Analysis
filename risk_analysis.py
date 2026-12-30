# Step 17: Risk and Mitigation Analysis
import pandas as pd

risks = {
    "Risk": [
        "Market-share loss",
        "Customer dissatisfaction",
        "Employee impact",
        "Persistent delivery costs",
        "Continued city-level losses",
    ],
    "Impact": ["High", "Medium", "High", "High", "High"],
    "Mitigation": [
        "Gradual changes; focus on loyal, high-value customers",
        "Reduce discounts gradually and monitor customers",
        "Redeploy employees wherever possible",
        "Optimise delivery operations; review performance regularly",
        "Review underperforming stores and cities individually",
    ],
}

risk_df = pd.DataFrame(risks)

print("\nRISK AND MITIGATION ANALYSIS")
print("--------------------------------")
print(risk_df.to_string(index=False))
