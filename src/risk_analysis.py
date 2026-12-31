# Step 17: Risk and Mitigation Analysis
import pandas as pd

risk_df = pd.DataFrame(
    [["Price war lasts longer than expected", "Hold discounts to metro pilots; protect cash",
      "Runway below 12 months"],
     ["Customer and share loss in exited cities", "Pause before exit; move demand to nearby stores",
      "Metro retention falls"],
     ["Break-even path slips (orders, rider cost)", "Monthly store reviews; merge or close",
      "Off track at month 6"]],
    columns=["Biggest risk", "How we manage it", "Trigger to act"])

print("\nRISK AND MITIGATION ANALYSIS")
print("--------------------------------")
print(risk_df.to_string(index=False))