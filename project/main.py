import pandas as pd
import numpy as np
import matplotlib.pyplot as plt


plt.style.use('ggplot') 


print("--- Starting Financial Data Preparation Script ---")


data_is = {
    'Company': ['A', 'A', 'A', 'B', 'B', 'B'],
    'Year': [2022, 2023, 2024, 2022, 2023, 2024],
    'Revenue': [1000, 1200, 1450, 500, 550, 600],
    'Cost_of_Goods_Sold': [400, 480, 580, 200, 220, 240],
    'Net_Income': [150, 180, 220, 75, 85, 95]
}
data_bs = {
    'Company': ['A', 'A', 'A', 'B', 'B', 'B'],
    'Year': [2022, 2023, 2024, 2022, 2023, 2024],
    'Total_Assets': [2000, 2100, 2300, 1000, 1050, 1100],
    'Total_Liabilities': [900, 950, 1050, 400, 420, 440],
    'Shareholders_Equity': [1100, 1150, 1250, 600, 630, 660]
}
is_df = pd.DataFrame(data_is)
bs_df = pd.DataFrame(data_bs)
print("Dummy data created.")


for col in ['Revenue', 'Net_Income']:
    is_df[col] = pd.to_numeric(is_df[col], errors='coerce')
    

is_df.fillna(method='ffill', inplace=True) 
bs_df.fillna(method='ffill', inplace=True)

financial_data = pd.merge(is_df, bs_df, on=['Company', 'Year'], how='inner')
print("Data cleaned and merged.")


def calculate_yoy_growth(df, value_col):
    df = df.sort_values(by=['Company', 'Year'])
    df[f'Prev_{value_col}'] = df.groupby('Company')[value_col].shift(1)
    
    growth_col = f'{value_col}_Growth_Pct'
    # Calculate Growth % and handle the division by zero if Prev is 0 or NaN
    df[growth_col] = ((df[value_col] - df[f'Prev_{value_col}']) / df[f'Prev_{value_col}']) * 100
    
    df.drop(columns=[f'Prev_{value_col}'], inplace=True)
    return df

#  1. Calculate Revenue Growth % 
financial_data = calculate_yoy_growth(financial_data, 'Revenue')

# 2. Calculate Debt-to-Equity Ratio 
# Formula: Total Liabilities / Shareholders' Equity
financial_data['Debt_to_Equity_Ratio'] = financial_data['Total_Liabilities'] / financial_data['Shareholders_Equity']

# 3. Calculate Net Profit Margin 
financial_data['Net_Profit_Margin'] = financial_data['Net_Income'] / financial_data['Revenue']

# Final DataFrame of KPIs
final_kpis = financial_data[['Company', 'Year', 'Revenue_Growth_Pct', 
                             'Debt_to_Equity_Ratio', 'Net_Profit_Margin']].copy()

print("\n--- Calculated KPIs (Final Data Table) ---")
print(final_kpis)


## PHASE 3: Investor Decision Support Dashboard (Visualization)


# Filter out the first year, as growth calculations will be NaN
plot_data = final_kpis[final_kpis['Year'] > final_kpis['Year'].min()]

# Create a multi-panel figure
fig, axes = plt.subplots(nrows=1, ncols=2, figsize=(14, 6))
fig.suptitle('Investor Decision Support Dashboard: Company Financial Health', fontsize=16, y=1.02)

# Plot 1: Revenue Growth Trend
# Group by company and plot the trend for Revenue Growth %
plot_data.pivot(index='Year', columns='Company', values='Revenue_Growth_Pct').plot(
    kind='line', marker='o', ax=axes[0]
)
axes[0].set_title('KPI 1: Revenue Growth (%) Trend')
axes[0].set_ylabel('Growth Percentage (%)')
axes[0].set_xlabel('Year')
axes[0].grid(True, linestyle='--')
axes[0].legend(title='Company')


# Plot 2: Debt-to-Equity Ratio Comparison
# Group by company and plot the average D/E ratio over time
plot_data.pivot(index='Year', columns='Company', values='Debt_to_Equity_Ratio').plot(
    kind='bar', ax=axes[1], rot=0
)
axes[1].set_title('KPI 2: Debt-to-Equity Ratio (Leverage)')
axes[1].set_ylabel('D/E Ratio')
axes[1].set_xlabel('Year')
axes[1].axhline(y=1.5, color='r', linestyle='--', linewidth=1, label='Industry Benchmark (Example)')
axes[1].legend(title='Company')


# Adjust layout to prevent overlap
plt.tight_layout()
plt.show()

print("\n--- Dashboard Visualization Complete ---")