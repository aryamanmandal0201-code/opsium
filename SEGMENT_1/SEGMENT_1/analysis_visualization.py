"""
SEGMENT 1 ANALYSIS & VISUALIZATION
Customer-Centric Demand Forecasting Results

This notebook provides detailed analysis and visualization of the forecasting results.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta
import os
import warnings
warnings.filterwarnings('ignore')

# Get the directory of this script
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

# Set style
plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")

print("="*80)
print("SEGMENT 1 RESULTS ANALYSIS")
print("="*80)

# Load results from the same directory as this script
forecast_df = pd.read_csv(os.path.join(SCRIPT_DIR, 'forecast_output.csv'))
performance_df = pd.read_csv(os.path.join(SCRIPT_DIR, 'model_performance.csv'))
importance_df = pd.read_csv(os.path.join(SCRIPT_DIR, 'feature_importance.csv'))

# Convert date columns
forecast_df['date'] = pd.to_datetime(forecast_df['date'])
forecast_df['forecast_date'] = pd.to_datetime(forecast_df['forecast_date'])

# ============================================================================
# 1. MODEL PERFORMANCE SUMMARY
# ============================================================================

print("\n1. MODEL PERFORMANCE SUMMARY")
print("-" * 80)
print(performance_df.to_string(index=False))

avg_mae = performance_df['mae'].mean()
avg_rmse = performance_df['rmse'].mean()
avg_r2 = performance_df['r2'].mean()

print(f"\nOverall Performance:")
print(f"  Average MAE: {avg_mae:.2f} units")
print(f"  Average RMSE: {avg_rmse:.2f} units")
print(f"  Average R²: {avg_r2:.3f}")

# ============================================================================
# 2. FORECAST SUMMARY BY CUSTOMER
# ============================================================================

print("\n\n2. FORECAST SUMMARY BY CUSTOMER")
print("-" * 80)

for customer in forecast_df['customer'].unique():
    customer_data = forecast_df[forecast_df['customer'] == customer]
    total_demand = customer_data['forecasted_demand'].sum()
    daily_avg = customer_data['forecasted_demand'].mean()
    
    print(f"\n{customer}:")
    print(f"  Total 30-day forecasted demand: {total_demand:,} units")
    print(f"  Average daily demand: {daily_avg:.1f} units")
    
    # By SKU
    for sku in customer_data['sku'].unique():
        sku_data = customer_data[customer_data['sku'] == sku]
        sku_total = sku_data['forecasted_demand'].sum()
        print(f"    {sku}: {sku_total:,} units ({sku_total/total_demand*100:.1f}%)")

# ============================================================================
# 3. WEEKLY AGGREGATION
# ============================================================================

print("\n\n3. WEEKLY DEMAND FORECAST")
print("-" * 80)

forecast_df['week'] = forecast_df['date'].dt.isocalendar().week
weekly_forecast = forecast_df.groupby(['customer', 'week'])['forecasted_demand'].sum().reset_index()

for customer in weekly_forecast['customer'].unique():
    customer_weekly = weekly_forecast[weekly_forecast['customer'] == customer]
    print(f"\n{customer}:")
    for _, row in customer_weekly.iterrows():
        print(f"  Week {int(row['week'])}: {int(row['forecasted_demand']):,} units")

# ============================================================================
# 4. TOP FEATURES ANALYSIS
# ============================================================================

print("\n\n4. TOP 5 MOST IMPORTANT FEATURES")
print("-" * 80)

for model in importance_df['model'].unique():
    model_importance = importance_df[importance_df['model'] == model].head(5)
    print(f"\n{model}:")
    for _, row in model_importance.iterrows():
        print(f"  {row['feature']:.<45} {row['importance']:.4f}")

# ============================================================================
# 5. CONFIDENCE LEVEL DISTRIBUTION
# ============================================================================

print("\n\n5. FORECAST CONFIDENCE DISTRIBUTION")
print("-" * 80)

confidence_dist = forecast_df.groupby('confidence_level')['forecasted_demand'].agg(['count', 'sum']).reset_index()
print(confidence_dist.to_string(index=False))

# ============================================================================
# 6. CREATE VISUALIZATIONS
# ============================================================================

print("\n\n6. GENERATING VISUALIZATIONS...")
print("-" * 80)

fig, axes = plt.subplots(2, 2, figsize=(16, 12))
fig.suptitle('Segment 1: Demand Forecasting Analysis', fontsize=16, fontweight='bold')

# Plot 1: Forecast by Customer
ax1 = axes[0, 0]
customer_totals = forecast_df.groupby('customer')['forecasted_demand'].sum().sort_values()
customer_totals.plot(kind='barh', ax=ax1, color='steelblue')
ax1.set_title('Total 30-Day Forecasted Demand by Customer', fontweight='bold')
ax1.set_xlabel('Total Units')
ax1.set_ylabel('Customer')
for i, v in enumerate(customer_totals):
    ax1.text(v + 500, i, f'{int(v):,}', va='center')

# Plot 2: Daily Forecast Trend (Customer_A)
ax2 = axes[0, 1]
customer_a = forecast_df[forecast_df['customer'] == 'Customer_A']
for sku in customer_a['sku'].unique():
    sku_data = customer_a[customer_a['sku'] == sku].sort_values('date')
    ax2.plot(sku_data['date'], sku_data['forecasted_demand'], marker='o', label=sku, linewidth=2)
ax2.set_title('Customer_A: Daily Demand Forecast by SKU', fontweight='bold')
ax2.set_xlabel('Date')
ax2.set_ylabel('Forecasted Demand (units)')
ax2.legend()
ax2.grid(True, alpha=0.3)
plt.setp(ax2.xaxis.get_majorticklabels(), rotation=45)

# Plot 3: Model Performance (R² scores)
ax3 = axes[1, 0]
performance_sorted = performance_df.sort_values('r2')
colors = ['#d62728' if x < 0.4 else '#ff7f0e' if x < 0.5 else '#2ca02c' for x in performance_sorted['r2']]
performance_sorted.plot(x='sku', y='r2', kind='barh', ax=ax3, color=colors, legend=False)
ax3.set_title('Model Performance (R² Score)', fontweight='bold')
ax3.set_xlabel('R² Score')
ax3.set_ylabel('SKU')
ax3.axvline(x=0.5, color='black', linestyle='--', alpha=0.5, label='R²=0.5')
ax3.legend()

# Plot 4: Feature Importance (Top features across all models)
ax4 = axes[1, 1]
top_features = importance_df.groupby('feature')['importance'].mean().sort_values(ascending=False).head(10)
top_features.plot(kind='barh', ax=ax4, color='coral')
ax4.set_title('Top 10 Features (Average Importance)', fontweight='bold')
ax4.set_xlabel('Average Importance Score')
ax4.set_ylabel('Feature')

plt.tight_layout()
plt.savefig(os.path.join(SCRIPT_DIR, 'forecast_analysis.png'), dpi=300, bbox_inches='tight')
print("✓ Saved: forecast_analysis.png")

# Additional plot: Weekly aggregated forecast
fig2, ax = plt.subplots(figsize=(14, 6))

weekly_by_customer = forecast_df.groupby(['customer', 'week'])['forecasted_demand'].sum().reset_index()

for customer in weekly_by_customer['customer'].unique():
    customer_data = weekly_by_customer[weekly_by_customer['customer'] == customer]
    ax.plot(customer_data['week'], customer_data['forecasted_demand'], 
            marker='o', linewidth=2.5, markersize=8, label=customer)

ax.set_title('Weekly Demand Forecast by Customer', fontsize=14, fontweight='bold')
ax.set_xlabel('Week Number', fontsize=12)
ax.set_ylabel('Forecasted Demand (units)', fontsize=12)
ax.legend(fontsize=10)
ax.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig(os.path.join(SCRIPT_DIR, 'weekly_forecast.png'), dpi=300, bbox_inches='tight')
print("✓ Saved: weekly_forecast.png")

print("\n" + "="*80)
print("ANALYSIS COMPLETE")
print("="*80)
print("\nGenerated Files:")
print("  • forecast_output.csv - Complete forecast data")
print("  • model_performance.csv - Model accuracy metrics")
print("  • feature_importance.csv - Feature importance scores")
print("  • forecast_analysis.png - Multi-panel visualization")
print("  • weekly_forecast.png - Weekly trend analysis")
print("="*80)
