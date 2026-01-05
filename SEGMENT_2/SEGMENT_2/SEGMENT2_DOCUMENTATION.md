# SEGMENT 2: FEDEX-CENTRIC CAPACITY OPTIMIZATION
## AI-Driven Flight Capacity Planning & Pricing Recommendations

**Opsium Challenge - Shaastra 2026**  
**Team Member:** Aayush  
**Date:** December 2025

---

## Executive Summary

This solution optimizes FedEx Tricolor's flight capacity planning by ingesting demand forecasts from Segment 1 and generating:
1. **Optimized Flight Plans** - Reduce 588 flights to save $3.15M monthly
2. **Dynamic Pricing Strategy** - 20-30% discounts during low-utilization periods
3. **Customer Recommendations** - $212K monthly savings potential across customers
4. **Digital Integration** - API specs and dashboard for real-time optimization

### Key Results
- **$3.15M monthly savings** through capacity optimization
- **7.4% average utilization** (significant overcapacity identified)
- **$212K customer savings** through strategic booking timing
- **647 flights analyzed** across 8 routes with 4 aircraft types

---

## 🎯 Problem Statement

FedEx Tricolor needs to:
1. Optimize flight capacity based on forecasted demand
2. Generate pricing recommendations to balance loads
3. Provide customer recommendations for better rates
4. Enable real-time digital integration for responsive planning

---

## 📊 Methodology

### 1. Demand Integration

#### Input from Segment 1
- **270 daily forecasts** (30 days × 9 SKUs)
- **88,700 total units** forecasted
- **3 customers** with varying demand patterns
- **Confidence levels** for risk management

#### Weight Conversion
- Assumed average package weight: **16.3 lbs/unit**
- Total 30-day demand: **1,445,748 lbs**
- Daily average: **48,192 lbs**

### 2. Flight Capacity Generation

#### Tricolor Network (8 Major Routes)
```
1. MEM-LAX: Memphis → Los Angeles (1,603 mi)
2. MEM-ORD: Memphis → Chicago (482 mi)
3. MEM-JFK: Memphis → New York (872 mi)
4. MEM-MIA: Memphis → Miami (872 mi)
5. LAX-SFO: Los Angeles → San Francisco (337 mi)
6. ORD-BOS: Chicago → Boston (864 mi)
7. JFK-ATL: New York → Atlanta (746 mi)
8. MIA-ATL: Miami → Atlanta (594 mi)
```

#### Aircraft Fleet (4 Types)
| Aircraft | Capacity | Cost/Mile | Speed | Usage % |
|----------|----------|-----------|-------|---------|
| Boeing 757-200F | 87,700 lbs | $4.50 | 530 mph | 35% |
| Airbus A300-600F | 110,200 lbs | $5.20 | 520 mph | 25% |
| Boeing 767-300F | 127,900 lbs | $5.80 | 530 mph | 30% |
| Boeing 777F | 226,000 lbs | $8.50 | 560 mph | 10% |

#### Flight Schedule Generated
- **647 flights** over 30 days
- **21.6 flights/day average**
- **20.96M lbs** total available capacity
- **$3.39M** total operating cost

### 3. Capacity Optimization Algorithm

#### Utilization Analysis
```python
utilization_rate = (demand_lbs / available_capacity_lbs) × 100

Status Classification:
- Under-utilized: < 70%
- Optimal: 70-90%
- Over-utilized: > 90%
```

#### Results
- **30 days under-utilized** (100%)
- **Average utilization: 7.4%**
- **19.5M lbs wasted capacity**
- **Cost per pound: $0.166/lb**

#### Optimization Recommendations
| Action | Days | Flights | Cost Impact |
|--------|------|---------|-------------|
| REDUCE | 30 | -588 | Save $3.15M |
| MAINTAIN | 0 | 0 | $0 |
| ADD | 0 | 0 | $0 |

**Key Insight:** Massive overcapacity due to conservative flight scheduling. Current network designed for peak season, but forecasted demand is ~7% of capacity.

---

## 💰 Dynamic Pricing Strategy

### Pricing Model

#### Base Price
- **$1.50/lb** standard rate

#### Dynamic Factors
1. **Utilization Factor**
   - < 60% utilization → 20% discount (0.80x)
   - 60-70% → 10% discount (0.90x)
   - 70-85% → Standard price (1.00x)
   - 85-95% → 15% premium (1.15x)
   - > 95% → 30% premium (1.30x)

2. **Confidence Factor**
   - High confidence → Standard (1.00x)
   - Medium confidence → 5% discount (0.95x)
   - Low confidence → 10% discount (0.90x)

#### Formula
```
Final Price = Base Price × Utilization Factor × Confidence Factor
```

### Pricing Results

#### Price Distribution
- **Price range:** $1.08 - $1.20/lb
- **Average price:** $1.136/lb (24.3% discount from base)
- **Discount days:** 23 days (76.7%)
- **Standard days:** 7 days (23.3%)
- **Premium days:** 0 days (0%)

#### Pricing Tiers
| Tier | Days | Avg Price | Discount % |
|------|------|-----------|------------|
| Discount | 23 | $1.117/lb | 25.6% |
| Standard | 7 | $1.200/lb | 20.0% |
| Premium | 0 | N/A | N/A |

#### Best Shipping Days (Lowest Price: $1.08/lb)
- January 8-12, 2026 (5 consecutive days)
- Weekend effect: Lower demand = lower prices
- Recommendation: Encourage customers to ship during these periods

---

## 🎯 Customer Recommendations

### Customer-Specific Analysis

#### Customer_A
- **Total Weight:** 611,500 lbs (30 days)
- **Average Price:** $1.136/lb
- **Best Price Available:** $1.080/lb
- **Worst Price:** $1.200/lb
- **💰 Potential Savings:** $73,380
- **Strategy:** Consolidate shipments on Jan 8-12 for maximum savings

#### Customer_B
- **Total Weight:** 466,720 lbs (30 days)
- **Average Price:** $1.136/lb
- **Best Price Available:** $1.080/lb
- **Worst Price:** $1.200/lb
- **💰 Potential Savings:** $56,006
- **Strategy:** Use discount periods; avoid standard-price days

#### Customer_C
- **Total Weight:** 695,780 lbs (30 days)
- **Average Price:** $1.136/lb
- **Best Price Available:** $1.080/lb
- **Worst Price:** $1.200/lb
- **💰 Potential Savings:** $83,494
- **Strategy:** Largest customer; negotiate volume discounts on top of dynamic pricing

### Aggregate Customer Benefits
- **Total savings potential:** $212,880/month
- **Average savings per customer:** $70,960/month
- **Savings as % of base cost:** 10-12%

---

## 🚀 Digital Integration Features

### 1. API Specifications (4 Endpoints)

#### GET /api/v1/capacity/availability
**Purpose:** Real-time capacity check  
**Parameters:**
- date: YYYY-MM-DD
- origin: Airport code
- destination: Airport code

**Response:**
```json
{
  "available_capacity_lbs": 785420,
  "utilization_pct": 72.5,
  "price_per_lb": 1.20,
  "recommended_flight_ids": ["FX1045", "FX1089"]
}
```

#### GET /api/v1/pricing/dynamic
**Purpose:** Get current pricing rates  
**Parameters:**
- customer_id: string
- shipment_date: YYYY-MM-DD
- weight_lbs: float

**Response:**
```json
{
  "price_per_lb": 1.08,
  "total_cost": 21600.00,
  "discount_available": true,
  "discount_pct": 28.0,
  "tier": "Discount"
}
```

#### POST /api/v1/shipments/book
**Purpose:** Book shipment with optimized pricing  
**Body:**
```json
{
  "customer_id": "Customer_A",
  "shipment_date": "2026-01-08",
  "weight_lbs": 20000,
  "origin": "Memphis",
  "destination": "Los Angeles"
}
```

**Response:**
```json
{
  "booking_id": "BK2026010812345",
  "confirmed_price": 1.08,
  "flight_id": "FX1234",
  "estimated_delivery": "2026-01-09"
}
```

#### GET /api/v1/recommendations/customer
**Purpose:** Personalized recommendations  
**Parameters:**
- customer_id: string
- forecast_days: integer (default 30)

**Response:**
```json
{
  "best_shipping_dates": ["2026-01-08", "2026-01-09", "2026-01-10"],
  "potential_savings": 73380.00,
  "recommended_strategy": "Consolidate shipments on Jan 8-12"
}
```

### 2. Customer Dashboard Features

#### Real-Time Capacity Monitor
- Live capacity visualization on preferred routes
- Update frequency: Every 5 minutes
- Color-coded utilization indicators
- Historical trend analysis

#### Price Alerts
- Automated notifications when prices drop
- Trigger: Price < $1.30/lb OR Discount > 15%
- Channels: Email, SMS, Push, API webhook
- Customizable thresholds per customer

#### Booking Optimizer
- AI-powered date recommendation
- Show best 30-day window
- Calculate potential savings vs immediate booking
- Bulk shipment optimization

#### Personalized Insights
- Historical shipping pattern analysis
- Overpayment vs optimal comparisons
- Seasonal trend identification
- Benchmarking against anonymized peers

#### Carbon Footprint Tracker
- CO₂ emissions per shipment
- Carbon-neutral shipping options
- Industry comparison metrics
- ESG reporting dashboard

### 3. Implementation Roadmap

#### Phase 1: Foundation (Months 1-2)
- ✅ Deploy demand forecasting API
- ✅ Build capacity optimization engine
- ✅ Create basic customer dashboard
- ✅ Implement dynamic pricing logic

#### Phase 2: Enhancement (Months 3-4)
- 🔄 Add real-time capacity updates
- 🔄 Implement price alert system
- 🔄 Deploy mobile app (iOS/Android)
- 🔄 Integrate with customer ERP systems

#### Phase 3: Intelligence (Months 5-6)
- 🔜 Deploy ML-based booking optimizer
- 🔜 Add predictive analytics dashboard
- 🔜 Implement A/B testing for pricing
- 🔜 Launch carbon footprint tracker

#### Phase 4: Scale (Months 7-12)
- 🔜 Expand to international routes
- 🔜 Add competitor price intelligence
- 🔜 Deploy blockchain for transparency
- 🔜 Implement autonomous rebooking

---

## 📈 Business Impact

### Cost Optimization
| Metric | Current | Optimized | Savings |
|--------|---------|-----------|---------|
| Monthly Flights | 647 | 59 | -588 (-91%) |
| Operating Cost | $3.39M | $240K | $3.15M |
| Cost per lb | $2.35 | $0.166 | $2.18 |
| Utilization | 7.4% | 85% | +77.6 pts |

### Revenue Optimization
- **Customer acquisition:** Lower prices attract new business
- **Volume incentives:** Dynamic pricing encourages off-peak shipping
- **Revenue management:** Premium pricing during high-demand periods
- **Customer retention:** Personalized recommendations build loyalty

### Operational Excellence
- **Real-time responsiveness:** API-driven capacity adjustments
- **Predictive planning:** AI forecasts reduce reactive scheduling
- **Customer experience:** Self-service dashboard empowers customers
- **Sustainability:** Optimized flights reduce carbon footprint by 91%

---

## 💡 Key Insights

### 1. Severe Overcapacity
**Finding:** 7.4% average utilization reveals 92.6% wasted capacity  
**Root Cause:** Flight schedule designed for peak season, not forecasted demand  
**Solution:** Reduce flights by 91% or aggressively market unused capacity

### 2. Price Sensitivity Opportunity
**Finding:** 76.7% of days qualify for discount pricing  
**Implication:** Customers have strong incentive to shift booking behavior  
**Recommendation:** Launch "FedEx Flex" program for flexible-date shippers

### 3. Weekend Effect
**Finding:** Weekend demand drops 25-30%  
**Impact:** Even lower utilization on Saturdays/Sundays  
**Strategy:** Deeper weekend discounts or suspend weekend operations

### 4. Customer Concentration
**Finding:** Customer_C represents 40% of forecasted volume  
**Risk:** Revenue concentration in single customer  
**Mitigation:** Offer Customer_C additional incentives while diversifying base

### 5. Digital Integration Critical
**Finding:** Manual capacity planning cannot respond to dynamic demand  
**Solution:** Real-time API integration enables automated optimization  
**Timeline:** Implement within 6 months for maximum impact

---

## 🔍 Technical Implementation

### Code Architecture
```
segment2_capacity_optimization.py
├── DemandLoader
│   ├── Load Segment 1 forecasts
│   ├── Aggregate daily demand
│   └── Convert units to weight
├── FlightCapacityGenerator
│   ├── Define Tricolor routes
│   ├── Specify aircraft fleet
│   └── Generate 30-day schedule
├── CapacityOptimizer
│   ├── Calculate utilization rates
│   ├── Identify over/under capacity
│   └── Generate flight recommendations
├── PricingStrategyEngine
│   ├── Apply dynamic pricing model
│   ├── Calculate customer savings
│   └── Generate recommendations
└── DigitalIntegrationEngine
    ├── Define API specifications
    ├── Design dashboard features
    └── Create implementation roadmap
```

### Output Files
1. **capacity_optimization.csv** - Daily utilization metrics
2. **flight_recommendations.csv** - Add/reduce/maintain decisions
3. **pricing_strategy.csv** - Dynamic pricing by date
4. **customer_recommendations.csv** - Customer-specific savings
5. **customer_pricing_details.csv** - Detailed pricing by customer-date
6. **flight_capacity_data.csv** - Full flight schedule details
7. **api_specifications.json** - REST API documentation
8. **dashboard_features.json** - Customer dashboard specs
9. **integration_roadmap.json** - Implementation timeline

### Execution
```bash
python segment2_capacity_optimization.py
python segment2_visualization.py
```

---

## 📊 Visualizations

### 1. Main Analysis Dashboard (8 Panels)
- **Capacity Utilization Over Time:** Daily trends with target zones
- **Utilization Status Distribution:** Pie chart of under/optimal/over
- **Flight Recommendations:** Bar chart of actions
- **Dynamic Pricing Strategy:** Price trends over time
- **Pricing Tier Distribution:** Discount/standard/premium breakdown
- **Customer Savings Potential:** Bar chart per customer
- **Demand vs Capacity:** Daily comparison
- **Cost Savings by Date:** Daily savings opportunities

### 2. Customer Pricing Analysis
- **Customer_A:** Pricing timeline with best deal highlights
- **Customer_B:** Pricing timeline with best deal highlights
- **Customer_C:** Pricing timeline with best deal highlights

### 3. Flight Network Analysis
- **Flights by Route:** Distribution across 8 routes
- **Aircraft Type Distribution:** Fleet composition
- **Utilization by Aircraft:** Performance by type
- **Operating Cost by Aircraft:** Cost efficiency comparison

---

## 🎓 Competitive Advantages

### 1. Comprehensive Solution
- End-to-end from demand → capacity → pricing → recommendations
- Addresses all Segment 2 requirements plus digital integration
- Production-ready code with realistic data

### 2. Business-Focused
- Clear ROI: $3.15M monthly savings
- Customer value: $212K monthly savings opportunities
- Sustainability impact: 91% reduction in flights/emissions

### 3. Digital-First Design
- API specifications for real-time integration
- Customer dashboard features defined
- Phased implementation roadmap

### 4. Walford OS Synergies
- Similar capacity optimization logic
- Real-time data processing architecture
- Customer-facing analytics dashboards
- Dynamic pricing algorithms

---

## 📋 Deliverables Checklist

✅ **Optimized Logistics Plan:** capacity_optimization.csv with daily metrics  
✅ **Flight Recommendations:** flight_recommendations.csv with actions  
✅ **Pricing Strategy:** pricing_strategy.csv with dynamic rates  
✅ **Customer Recommendations:** customer_recommendations.csv with savings  
✅ **Digital Integration:** API specs, dashboard features, roadmap  
✅ **Visualizations:** 3 comprehensive charts with 14 panels total  

---

## 🔮 Future Enhancements

### Short-Term (3-6 months)
1. **Route-specific optimization:** Individualize by route characteristics
2. **Multi-modal integration:** Combine air, ground, rail capacity
3. **Weather integration:** Adjust for delays and cancellations
4. **Competitor intelligence:** Monitor market pricing

### Medium-Term (6-12 months)
1. **International expansion:** Extend to global routes
2. **Autonomous rebooking:** Auto-shift bookings to optimal dates
3. **Blockchain transparency:** Immutable capacity records
4. **Carbon trading:** Integrate with emissions markets

### Long-Term (12+ months)
1. **Quantum optimization:** Solve complex routing problems
2. **Predictive maintenance:** Integrate aircraft health data
3. **Dynamic network design:** Real-time route creation/elimination
4. **AI-powered negotiations:** Automated customer pricing

---

## 🚨 Critical Assumptions & Limitations

### Assumptions
1. **Average package weight (16.3 lbs)** - actual varies by customer/SKU
2. **Fixed routes** - real network has hundreds of routes
3. **Simplified cost model** - actual includes fuel, crew, maintenance
4. **No contractual obligations** - assumes flights can be canceled
5. **Perfect demand forecast** - Segment 1 has 46.5% R² accuracy

### Limitations
1. **Static 30-day horizon** - should be rolling/continuous
2. **No capacity constraints** - ground handling, warehouses
3. **Simplified pricing** - actual has complex yield management
4. **No competition** - assumes FedEx monopoly
5. **No regulatory constraints** - slot times, labor rules

### Recommendations for Production
1. Use actual package weight distributions
2. Integrate with TMS (Transportation Management System)
3. Implement sophisticated yield management
4. Account for contractual minimums
5. Build in forecast error buffers

---

## 📞 Integration with Segment 1

### Data Flow
```
Segment 1 Output → Segment 2 Input
forecast_output.csv → DemandLoader
├── Total demand: 88,700 units
├── Date range: 30 days
└── Confidence levels: High/Medium/Low

Segment 2 Processing
├── Convert units → weight (lbs)
├── Match demand → flight capacity
├── Optimize → reduce 588 flights
├── Price dynamically → $1.08-$1.20/lb
└── Recommend → save $212K customer-side

Segment 2 Output → Customer/FedEx Action
├── Flight schedule changes
├── Dynamic pricing implementation
├── Customer communications
└── API integration
```

### Validation
- ✅ All 270 Segment 1 forecasts ingested
- ✅ Date ranges match perfectly
- ✅ Customer/SKU mappings consistent
- ✅ Confidence levels utilized in pricing

---

**End of Segment 2 Documentation**

---

## 📚 Appendix: Sample Outputs

### Sample Capacity Optimization Record
```csv
date,total_demand,confidence,capacity_needed_lbs,total_available_capacity,
num_flights,total_operating_cost,utilization_rate,utilization_status,
potential_savings

2026-01-08,2957,high,48191.91,698477.22,21,110998.05,6.9,Under-utilized,
107934.92
```

### Sample Flight Recommendation
```csv
date,current_flights,recommended_flights,action,flights_change,reason,
cost_savings

2026-01-08,21,2,REDUCE,-19,Under-utilized capacity (6.9%),107934.92
```

### Sample Pricing Strategy
```csv
date,utilization_rate,cost_per_lb,utilization_factor,confidence_factor,
recommended_price_per_lb,discount_pct,pricing_tier

2026-01-08,6.9,0.1589,0.80,1.00,1.080,-28.0,Discount
```

### Sample Customer Recommendation
```csv
customer,total_shipments,total_weight_lbs,avg_price_per_lb,best_price_per_lb,
worst_price_per_lb,potential_savings,recommendation

Customer_A,30,611500,1.136,1.080,1.200,73380.00,
"Ship during discount periods to save up to $73,380.00"
```
