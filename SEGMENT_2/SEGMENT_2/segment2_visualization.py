"""
SEGMENT 2 ANALYSIS & VISUALIZATION
Capacity Optimization & Pricing Strategy Results
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import os
import warnings
warnings.filterwarnings('ignore')

# Get the directory of this script
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

# Set style
plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("Set2")

print("="*80)
print("SEGMENT 2 RESULTS ANALYSIS")
print("="*80)

# Load results from the same directory as this script
optimization_df = pd.read_csv(os.path.join(SCRIPT_DIR, 'capacity_optimization.csv'))
flight_rec_df = pd.read_csv(os.path.join(SCRIPT_DIR, 'flight_recommendations.csv'))
pricing_df = pd.read_csv(os.path.join(SCRIPT_DIR, 'pricing_strategy.csv'))
customer_rec_df = pd.read_csv(os.path.join(SCRIPT_DIR, 'customer_recommendations.csv'))
customer_pricing_df = pd.read_csv(os.path.join(SCRIPT_DIR, 'customer_pricing_details.csv'))
flights_df = pd.read_csv(os.path.join(SCRIPT_DIR, 'flight_capacity_data.csv'))

# Convert dates
optimization_df['date'] = pd.to_datetime(optimization_df['date'])
flight_rec_df['date'] = pd.to_datetime(flight_rec_df['date'])
pricing_df['date'] = pd.to_datetime(pricing_df['date'])
customer_pricing_df['date'] = pd.to_datetime(customer_pricing_df['date'])
flights_df['date'] = pd.to_datetime(flights_df['date'])

# ============================================================================
# 1. EXECUTIVE SUMMARY
# ============================================================================

print("\n1. EXECUTIVE SUMMARY")
print("-" * 80)

total_demand = optimization_df['capacity_needed_lbs'].sum()
total_capacity = optimization_df['total_available_capacity'].sum()
total_savings = flight_rec_df['cost_savings'].sum()
avg_utilization = optimization_df['utilization_rate'].mean()

print(f"\n30-Day Overview:")
print(f"  Total Demand: {total_demand:,.0f} lbs")
print(f"  Total Capacity Available: {total_capacity:,.0f} lbs")
print(f"  Average Utilization: {avg_utilization:.1f}%")
print(f"  Potential Cost Savings: ${total_savings:,.2f}")

print(f"\nFlight Optimization:")
reduce_flights = flight_rec_df[flight_rec_df['action'] == 'REDUCE']['flights_change'].sum()
print(f"  Flights to Reduce: {abs(int(reduce_flights))}")
print(f"  Days Under-Utilized: {len(flight_rec_df[flight_rec_df['action'] == 'REDUCE'])}")

print(f"\nPricing Strategy:")
avg_price = pricing_df['recommended_price_per_lb'].mean()
price_range = (pricing_df['recommended_price_per_lb'].min(), 
               pricing_df['recommended_price_per_lb'].max())
print(f"  Average Price: ${avg_price:.3f}/lb")
print(f"  Price Range: ${price_range[0]:.3f} - ${price_range[1]:.3f}/lb")

print(f"\nCustomer Savings Potential:")
for _, row in customer_rec_df.iterrows():
    print(f"  {row['customer']}: ${row['potential_savings']:,.2f}")

# ============================================================================
# 2. CREATE COMPREHENSIVE VISUALIZATIONS
# ============================================================================

print("\n\n2. GENERATING VISUALIZATIONS...")
print("-" * 80)

# Create main visualization - 6 panels
fig = plt.figure(figsize=(20, 12))
gs = fig.add_gridspec(3, 3, hspace=0.3, wspace=0.3)

# Panel 1: Capacity Utilization Over Time
ax1 = fig.add_subplot(gs[0, :2])
ax1.plot(optimization_df['date'], optimization_df['utilization_rate'], 
         linewidth=2.5, color='#2E86AB', marker='o', markersize=4)
ax1.axhline(y=70, color='#06A77D', linestyle='--', linewidth=2, label='Target Min (70%)')
ax1.axhline(y=90, color='#D62246', linestyle='--', linewidth=2, label='Target Max (90%)')
ax1.fill_between(optimization_df['date'], 70, 90, alpha=0.2, color='#06A77D')
ax1.set_title('Daily Capacity Utilization Rate', fontsize=14, fontweight='bold')
ax1.set_xlabel('Date', fontsize=11)
ax1.set_ylabel('Utilization Rate (%)', fontsize=11)
ax1.legend(loc='upper right')
ax1.grid(True, alpha=0.3)
plt.setp(ax1.xaxis.get_majorticklabels(), rotation=45, ha='right')

# Panel 2: Utilization Status Distribution
ax2 = fig.add_subplot(gs[0, 2])
status_counts = optimization_df['utilization_status'].value_counts()
colors_status = {'Under-utilized': '#FFA69E', 'Optimal': '#06A77D', 'Over-utilized': '#D62246'}
wedges, texts, autotexts = ax2.pie(status_counts.values, 
                                     labels=status_counts.index,
                                     autopct='%1.1f%%',
                                     colors=[colors_status.get(x, '#CCCCCC') for x in status_counts.index],
                                     startangle=90)
for autotext in autotexts:
    autotext.set_color('white')
    autotext.set_fontweight('bold')
ax2.set_title('Utilization Status\nDistribution', fontsize=12, fontweight='bold')

# Panel 3: Flight Recommendations by Action
ax3 = fig.add_subplot(gs[1, 0])
action_counts = flight_rec_df['action'].value_counts()
action_colors = {'REDUCE': '#D62246', 'ADD': '#06A77D', 'MAINTAIN': '#2E86AB'}
bars = ax3.bar(action_counts.index, action_counts.values,
               color=[action_colors.get(x, '#CCCCCC') for x in action_counts.index])
ax3.set_title('Flight Recommendations', fontsize=12, fontweight='bold')
ax3.set_ylabel('Number of Days', fontsize=11)
for bar in bars:
    height = bar.get_height()
    ax3.text(bar.get_x() + bar.get_width()/2., height,
             f'{int(height)}',
             ha='center', va='bottom', fontweight='bold')

# Panel 4: Dynamic Pricing Over Time
ax4 = fig.add_subplot(gs[1, 1])
ax4.plot(pricing_df['date'], pricing_df['recommended_price_per_lb'],
         linewidth=2.5, color='#F77F00', marker='s', markersize=4)
ax4.axhline(y=1.50, color='gray', linestyle=':', linewidth=2, label='Base Price ($1.50)')
ax4.fill_between(pricing_df['date'], 
                 pricing_df['recommended_price_per_lb'],
                 1.50, where=(pricing_df['recommended_price_per_lb'] < 1.50),
                 alpha=0.3, color='#06A77D', label='Discount Zone')
ax4.set_title('Dynamic Pricing Strategy', fontsize=12, fontweight='bold')
ax4.set_xlabel('Date', fontsize=11)
ax4.set_ylabel('Price per lb ($)', fontsize=11)
ax4.legend(loc='upper right', fontsize=9)
ax4.grid(True, alpha=0.3)
plt.setp(ax4.xaxis.get_majorticklabels(), rotation=45, ha='right')

# Panel 5: Pricing Tier Distribution
ax5 = fig.add_subplot(gs[1, 2])
tier_counts = pricing_df['pricing_tier'].value_counts()
tier_colors = {'Premium': '#D62246', 'Standard': '#F77F00', 'Discount': '#06A77D'}
wedges, texts, autotexts = ax5.pie(tier_counts.values,
                                     labels=tier_counts.index,
                                     autopct='%1.1f%%',
                                     colors=[tier_colors.get(x, '#CCCCCC') for x in tier_counts.index],
                                     startangle=90)
for autotext in autotexts:
    autotext.set_color('white')
    autotext.set_fontweight('bold')
ax5.set_title('Pricing Tier\nDistribution', fontsize=12, fontweight='bold')

# Panel 6: Customer Savings Potential
ax6 = fig.add_subplot(gs[2, 0])
bars = ax6.barh(customer_rec_df['customer'], 
                customer_rec_df['potential_savings'] / 1000,
                color='#06A77D')
ax6.set_title('Customer Savings Potential', fontsize=12, fontweight='bold')
ax6.set_xlabel('Potential Savings ($1000s)', fontsize=11)
for i, (bar, val) in enumerate(zip(bars, customer_rec_df['potential_savings'])):
    ax6.text(bar.get_width() + 1, bar.get_y() + bar.get_height()/2,
             f'${val/1000:.1f}K',
             va='center', fontweight='bold')

# Panel 7: Demand vs Capacity
ax7 = fig.add_subplot(gs[2, 1])
x = np.arange(len(optimization_df))
width = 0.35
bars1 = ax7.bar(x - width/2, optimization_df['capacity_needed_lbs'] / 1000,
                width, label='Demand', color='#2E86AB', alpha=0.8)
bars2 = ax7.bar(x + width/2, optimization_df['total_available_capacity'] / 1000,
                width, label='Available Capacity', color='#F77F00', alpha=0.8)
ax7.set_title('Daily Demand vs Available Capacity', fontsize=12, fontweight='bold')
ax7.set_ylabel('Weight (1000s lbs)', fontsize=11)
ax7.set_xlabel('Day', fontsize=11)
ax7.legend()
ax7.set_xticks([0, 7, 14, 21, 28])
ax7.set_xticklabels(['1', '8', '15', '22', '29'])

# Panel 8: Cost Savings by Date
ax8 = fig.add_subplot(gs[2, 2])
savings_by_date = flight_rec_df.groupby('date')['cost_savings'].sum()
ax8.bar(savings_by_date.index, savings_by_date.values / 1000,
        color='#06A77D', alpha=0.8)
ax8.set_title('Daily Cost Savings Potential', fontsize=12, fontweight='bold')
ax8.set_ylabel('Savings ($1000s)', fontsize=11)
ax8.set_xlabel('Date', fontsize=11)
plt.setp(ax8.xaxis.get_majorticklabels(), rotation=45, ha='right')

fig.suptitle('Segment 2: Capacity Optimization & Pricing Analysis', 
             fontsize=18, fontweight='bold', y=0.995)

plt.savefig(os.path.join(SCRIPT_DIR, 'segment2_analysis.png'), dpi=300, bbox_inches='tight')
print("✓ Saved: segment2_analysis.png")

# ============================================================================
# 3. CUSTOMER-SPECIFIC ANALYSIS
# ============================================================================

fig2, axes = plt.subplots(2, 2, figsize=(16, 10))
fig2.suptitle('Customer-Specific Pricing Analysis', fontsize=16, fontweight='bold')

customers = customer_pricing_df['customer'].unique()

for idx, customer in enumerate(customers[:3]):  # First 3 customers
    if idx >= 3:
        break
    
    row = idx // 2
    col = idx % 2
    ax = axes[row, col]
    
    customer_data = customer_pricing_df[customer_pricing_df['customer'] == customer].sort_values('date')
    
    # Plot pricing over time
    ax.plot(customer_data['date'], customer_data['recommended_price_per_lb'],
            marker='o', linewidth=2, label='Recommended Price', color='#2E86AB')
    
    # Highlight best deals
    best_days = customer_data.nsmallest(5, 'recommended_price_per_lb')
    ax.scatter(best_days['date'], best_days['recommended_price_per_lb'],
               s=200, color='#06A77D', marker='*', zorder=5,
               label='Best Deals')
    
    ax.set_title(f'{customer}', fontsize=13, fontweight='bold')
    ax.set_ylabel('Price per lb ($)', fontsize=11)
    ax.set_xlabel('Date', fontsize=11)
    ax.legend(loc='upper right')
    ax.grid(True, alpha=0.3)
    plt.setp(ax.xaxis.get_majorticklabels(), rotation=45, ha='right')

# Remove empty subplot
if len(customers) < 4:
    fig2.delaxes(axes[1, 1])

plt.tight_layout()
plt.savefig(os.path.join(SCRIPT_DIR, 'customer_pricing_analysis.png'), dpi=300, bbox_inches='tight')
print("✓ Saved: customer_pricing_analysis.png")

# ============================================================================
# 4. FLIGHT NETWORK ANALYSIS
# ============================================================================

fig3, axes = plt.subplots(2, 2, figsize=(16, 10))
fig3.suptitle('Flight Network Analysis', fontsize=16, fontweight='bold')

# Panel 1: Flights by Route
ax1 = axes[0, 0]
route_counts = flights_df['route_id'].value_counts().head(8)
bars = ax1.barh(route_counts.index, route_counts.values, color='#2E86AB')
ax1.set_title('Flights per Route (30 days)', fontsize=12, fontweight='bold')
ax1.set_xlabel('Number of Flights', fontsize=11)
for bar in bars:
    width = bar.get_width()
    ax1.text(width + 0.5, bar.get_y() + bar.get_height()/2,
             f'{int(width)}',
             va='center', fontweight='bold')

# Panel 2: Aircraft Type Distribution
ax2 = axes[0, 1]
aircraft_counts = flights_df['aircraft_type'].value_counts()
wedges, texts, autotexts = ax2.pie(aircraft_counts.values,
                                     labels=aircraft_counts.index,
                                     autopct='%1.1f%%',
                                     startangle=90)
for autotext in autotexts:
    autotext.set_color('white')
    autotext.set_fontweight('bold')
    autotext.set_fontsize(9)
ax2.set_title('Aircraft Type Distribution', fontsize=12, fontweight='bold')

# Panel 3: Average Utilization by Aircraft
ax3 = axes[1, 0]
aircraft_util = flights_df.groupby('aircraft_type')['current_utilization_pct'].mean().sort_values()
bars = ax3.barh(aircraft_util.index, aircraft_util.values, color='#F77F00')
ax3.set_title('Average Utilization by Aircraft Type', fontsize=12, fontweight='bold')
ax3.set_xlabel('Utilization (%)', fontsize=11)
for bar in bars:
    width = bar.get_width()
    ax3.text(width + 1, bar.get_y() + bar.get_height()/2,
             f'{width:.1f}%',
             va='center', fontweight='bold')

# Panel 4: Cost per Mile by Aircraft
ax4 = axes[1, 1]
aircraft_cost = flights_df.groupby('aircraft_type')['cost_per_mile'].mean().sort_values()
bars = ax4.barh(aircraft_cost.index, aircraft_cost.values, color='#D62246')
ax4.set_title('Operating Cost by Aircraft Type', fontsize=12, fontweight='bold')
ax4.set_xlabel('Cost per Mile ($)', fontsize=11)
for bar in bars:
    width = bar.get_width()
    ax4.text(width + 0.1, bar.get_y() + bar.get_height()/2,
             f'${width:.2f}',
             va='center', fontweight='bold')

plt.tight_layout()
plt.savefig(os.path.join(SCRIPT_DIR, 'flight_network_analysis.png'), dpi=300, bbox_inches='tight')
print("✓ Saved: flight_network_analysis.png")

# ============================================================================
# 5. SUMMARY STATISTICS
# ============================================================================

print("\n\n3. DETAILED STATISTICS")
print("-" * 80)

print("\nCapacity Optimization Metrics:")
print(f"  Days Under-Utilized: {len(optimization_df[optimization_df['utilization_status'] == 'Under-utilized'])}")
print(f"  Days Optimal: {len(optimization_df[optimization_df['utilization_status'] == 'Optimal'])}")
print(f"  Days Over-Utilized: {len(optimization_df[optimization_df['utilization_status'] == 'Over-utilized'])}")
print(f"  Total Capacity Waste: {optimization_df['capacity_surplus_deficit'].sum():,.0f} lbs")

print("\nFlight Network Statistics:")
print(f"  Total Flights: {len(flights_df)}")
print(f"  Unique Routes: {flights_df['route_id'].nunique()}")
print(f"  Aircraft Types: {flights_df['aircraft_type'].nunique()}")
print(f"  Total Operating Cost: ${flights_df['operating_cost'].sum():,.2f}")
print(f"  Average Flight Utilization: {flights_df['current_utilization_pct'].mean():.1f}%")

print("\nPricing Analytics:")
discount_days = len(pricing_df[pricing_df['pricing_tier'] == 'Discount'])
standard_days = len(pricing_df[pricing_df['pricing_tier'] == 'Standard'])
premium_days = len(pricing_df[pricing_df['pricing_tier'] == 'Premium'])
print(f"  Discount Days: {discount_days} ({discount_days/len(pricing_df)*100:.1f}%)")
print(f"  Standard Days: {standard_days} ({standard_days/len(pricing_df)*100:.1f}%)")
print(f"  Premium Days: {premium_days} ({premium_days/len(pricing_df)*100:.1f}%)")
print(f"  Average Discount from Base: {pricing_df['discount_pct'].mean():.1f}%")

print("\nCustomer Recommendations Summary:")
total_customer_savings = customer_rec_df['potential_savings'].sum()
print(f"  Total Customer Savings Potential: ${total_customer_savings:,.2f}")
print(f"  Average Savings per Customer: ${total_customer_savings / len(customer_rec_df):,.2f}")

best_price = pricing_df['recommended_price_per_lb'].min()
best_dates = pricing_df[pricing_df['recommended_price_per_lb'] == best_price]['date'].dt.date.tolist()
print(f"\n  Best Days to Ship (Lowest Price ${best_price:.3f}/lb):")
for date in best_dates[:5]:  # Show first 5
    print(f"    - {date}")

print("\n" + "="*80)
print("ANALYSIS COMPLETE")
print("="*80)
