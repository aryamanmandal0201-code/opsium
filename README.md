# FedEx Tricolor Logistics Optimization

**Opsium Challenge - Shaastra 2026**

Demand forecasting and capacity optimization solution for FedEx Tricolor's logistics network.

---

## Overview

| Segment | Description |
|---------|-------------|
| **Segment 1** | Customer-centric demand forecasting using promotions, sustainability trends, and sentiment analysis |
| **Segment 2** | Flight capacity optimization, dynamic pricing, and customer recommendations |

## Results

- **87,079 units** forecasted demand (30 days)
- **$3.07M** monthly savings identified
- **632 flights** optimized across 8 routes

---

## Installation

```bash
# Clone
git clone https://github.com/hsuyaax/opsium-fedex.git
cd opsium-fedex

# Create virtual environment
python -m venv .venv

# Activate (Windows)
.venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## Usage

### Run Complete Pipeline
```bash
python run_pipeline.py
```

### Run Individually
```bash
# Segment 1: Demand Forecasting
cd SEGMENT_1/SEGMENT_1
python segment1_demand_forecasting.py

# Segment 2: Capacity Optimization
cd SEGMENT_2/SEGMENT_2
python segment2_capacity_optimization.py
```

### Generate Visualizations
```bash
python SEGMENT_1/SEGMENT_1/analysis_visualization.py
python SEGMENT_2/SEGMENT_2/segment2_visualization.py
```

---

## Project Structure

```
opsium-fedex/
├── README.md
├── requirements.txt
├── run_pipeline.py
│
├── SEGMENT_1/SEGMENT_1/
│   ├── segment1_demand_forecasting.py
│   ├── analysis_visualization.py
│   └── [output CSVs and PNGs]
│
└── SEGMENT_2/SEGMENT_2/
    ├── segment2_capacity_optimization.py
    ├── segment2_visualization.py
    └── [output CSVs, JSONs, and PNGs]
```

## Output Files

### Segment 1
- `forecast_output.csv` - 30-day demand forecasts
- `model_performance.csv` - Model metrics
- `feature_importance.csv` - Feature rankings

### Segment 2
- `capacity_optimization.csv` - Daily optimization results
- `flight_recommendations.csv` - Flight-level actions
- `pricing_strategy.csv` - Dynamic pricing
- `customer_recommendations.csv` - Customer advice
- `api_specifications.json` - REST API specs

---

## Dependencies

- Python 3.8+
- pandas, numpy
- scikit-learn
- scipy, statsmodels
- matplotlib, seaborn

---

## Author

**Aayush** - Opsium Challenge, Shaastra 2026
