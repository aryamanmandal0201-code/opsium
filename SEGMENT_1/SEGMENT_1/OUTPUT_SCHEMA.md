# OUTPUT DATAFRAME SCHEMA
## Segment 1: Forecasted Demand Output

### Schema Definition

```python
forecast_df = pd.DataFrame({
    'forecast_date': datetime,      # When the forecast was generated
    'date': datetime,                # Future date being forecasted
    'customer': str,                 # Customer identifier
    'sku': str,                      # SKU identifier
    'forecasted_demand': int,        # Predicted demand in units
    'confidence_level': str          # 'high', 'medium', or 'low'
})
```

### Column Descriptions

#### forecast_date
- **Type:** datetime64[ns]
- **Description:** Timestamp when the forecast was generated
- **Example:** 2025-12-18 (today's date)
- **Use Case:** Track forecast version and compare forecast accuracy over time

#### date
- **Type:** datetime64[ns]
- **Description:** The future date for which demand is being forecasted
- **Example:** 2025-12-25
- **Range:** Next 30 days from forecast_date
- **Use Case:** Planning horizon for capacity allocation

#### customer
- **Type:** object (string)
- **Description:** Customer identifier
- **Values:** 'Customer_A', 'Customer_B', 'Customer_C'
- **Cardinality:** 3 unique customers
- **Use Case:** Segment forecasts by customer account

#### sku
- **Type:** object (string)
- **Description:** Stock Keeping Unit identifier
- **Values:** 'SKU_A001', 'SKU_A002', etc.
- **Cardinality:** 9 unique SKUs across all customers
- **Format:** SKU_{CUSTOMER_LETTER}{NUMBER}
- **Use Case:** Individual product-level forecasting

#### forecasted_demand
- **Type:** int64
- **Description:** Predicted demand in units
- **Range:** 0 to ~600 units per day (varies by SKU)
- **Aggregation:** Sum for total demand, mean for daily average
- **Use Case:** Input to capacity optimization in Segment 2

#### confidence_level
- **Type:** object (string)
- **Description:** Forecast confidence indicator
- **Values:** 
  - 'high' - Days 1-7 (short-term, high accuracy)
  - 'medium' - Days 8-21 (medium-term, moderate accuracy)
  - 'low' - Days 22-30 (long-term, lower accuracy)
- **Use Case:** Risk management, safety stock calculations

---

### Sample Records

```csv
forecast_date,date,customer,sku,forecasted_demand,confidence_level
2025-12-18,2025-12-19,Customer_A,SKU_A001,238,high
2025-12-18,2025-12-19,Customer_A,SKU_A002,371,high
2025-12-18,2025-12-19,Customer_A,SKU_A003,521,high
2025-12-18,2025-12-20,Customer_A,SKU_A001,226,high
2025-12-18,2025-12-20,Customer_A,SKU_A002,352,high
2025-12-18,2025-12-30,Customer_B,SKU_B001,315,medium
2025-12-18,2026-01-15,Customer_C,SKU_C004,285,low
```

---

### Data Statistics

**Total Records:** 270  
- 3 customers × 3-4 SKUs per customer × 30 days = 270 forecasts

**Date Range:** 2025-12-18 to 2026-01-16 (30 days)

**Demand Statistics by Customer:**
```
Customer_A: 
  Total: 30,575 units
  Mean: 339.7 units/day
  Std: 127.4 units/day
  Min: 164 units/day
  Max: 521 units/day

Customer_B:
  Total: 23,336 units
  Mean: 388.9 units/day
  Std: 112.8 units/day
  Min: 275 units/day
  Max: 463 units/day

Customer_C:
  Total: 34,789 units
  Mean: 289.9 units/day
  Std: 108.3 units/day
  Min: 198 units/day
  Max: 415 units/day
```

**Confidence Distribution:**
- High: 63 records (23.3%)
- Medium: 126 records (46.7%)
- Low: 81 records (30.0%)

---

### Usage Examples

#### 1. Load Forecast Data
```python
import pandas as pd

# Load the forecast
df = pd.read_csv('forecast_output.csv')
df['date'] = pd.to_datetime(df['date'])
df['forecast_date'] = pd.to_datetime(df['forecast_date'])
```

#### 2. Get Customer-Specific Forecast
```python
# Customer A's forecast
customer_a = df[df['customer'] == 'Customer_A']
print(f"Total demand: {customer_a['forecasted_demand'].sum()} units")
```

#### 3. Daily Aggregation
```python
# Total demand by day across all customers
daily_total = df.groupby('date')['forecasted_demand'].sum()
print(daily_total)
```

#### 4. Weekly Planning
```python
# Add week number
df['week'] = df['date'].dt.isocalendar().week

# Weekly totals by customer
weekly = df.groupby(['customer', 'week'])['forecasted_demand'].sum()
print(weekly)
```

#### 5. High Confidence Forecasts Only
```python
# Filter for reliable short-term forecasts
reliable = df[df['confidence_level'] == 'high']
print(f"Next 7 days demand: {reliable['forecasted_demand'].sum()} units")
```

#### 6. SKU-Level Analysis
```python
# Top SKUs by forecasted demand
sku_totals = df.groupby('sku')['forecasted_demand'].sum().sort_values(ascending=False)
print(sku_totals)
```

---

### Integration with Segment 2

This DataFrame serves as the **primary input** for Segment 2: Capacity Optimization.

**How to use in Segment 2:**

```python
# Load demand forecast
demand_forecast = pd.read_csv('forecast_output.csv')

# Aggregate by date for capacity planning
daily_demand = demand_forecast.groupby('date').agg({
    'forecasted_demand': 'sum',
    'confidence_level': lambda x: x.mode()[0]  # Most common confidence
}).reset_index()

# Use for flight capacity optimization
# Each date's total demand determines:
# - Number of flights needed
# - Cargo capacity requirements
# - Pricing strategy
```

---

### Data Quality Checks

#### Validation Rules
```python
# Check for missing values
assert df.isnull().sum().sum() == 0

# Check date range
assert (df['date'] >= df['forecast_date']).all()
assert (df['date'] <= df['forecast_date'] + pd.Timedelta(days=30)).all()

# Check demand is non-negative
assert (df['forecasted_demand'] >= 0).all()

# Check confidence levels
valid_confidence = ['high', 'medium', 'low']
assert df['confidence_level'].isin(valid_confidence).all()

# Check customer-SKU combinations
customer_sku_map = {
    'Customer_A': ['SKU_A001', 'SKU_A002', 'SKU_A003'],
    'Customer_B': ['SKU_B001', 'SKU_B002'],
    'Customer_C': ['SKU_C001', 'SKU_C002', 'SKU_C003', 'SKU_C004']
}

for customer, valid_skus in customer_sku_map.items():
    customer_data = df[df['customer'] == customer]
    assert customer_data['sku'].isin(valid_skus).all()
```

---

### File Metadata

**Filename:** forecast_output.csv  
**Size:** ~15 KB  
**Rows:** 270  
**Columns:** 6  
**Encoding:** UTF-8  
**Delimiter:** Comma (,)  
**Header:** Yes (first row)  
**Date Format:** YYYY-MM-DD HH:MM:SS  

---

**Schema Version:** 1.0  
**Last Updated:** December 18, 2025  
**Compatibility:** Pandas 1.3+, Python 3.8+
