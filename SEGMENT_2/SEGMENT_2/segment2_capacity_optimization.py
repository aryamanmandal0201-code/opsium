"""
Segment 2: FedEx-Centric Capacity Optimization
AI-Driven Flight Capacity Planning & Pricing Recommendations

This script:
1. Ingests forecasted demand from Segment 1
2. Generates flight capacity data for Tricolor network
3. Optimizes flight capacity allocation
4. Recommends pricing strategies
5. Provides customer recommendations for better logistics rates
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import warnings
import os
warnings.filterwarnings('ignore')

# For optimization
from scipy.optimize import linprog, minimize
import json

# Get the directory of this script
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(os.path.dirname(SCRIPT_DIR))

print("="*80)
print("SEGMENT 2: FEDEX-CENTRIC CAPACITY OPTIMIZATION")
print("FedEx Tricolor Capacity Planning Challenge")
print("="*80)

# ============================================================================
# PART 1: LOAD DEMAND FORECAST FROM SEGMENT 1
# ============================================================================

class DemandLoader:
    """Load and prepare demand forecasts from Segment 1"""
    
    def __init__(self, forecast_path=None):
        if forecast_path is None:
            forecast_path = os.path.join(BASE_DIR, 'SEGMENT_1', 'SEGMENT_1', 'forecast_output.csv')
        print("\n" + "="*80)
        print("LOADING DEMAND FORECASTS")
        print("="*80)
        
        self.forecast_df = pd.read_csv(forecast_path)
        self.forecast_df['date'] = pd.to_datetime(self.forecast_df['date'])
        
        print(f"\n✓ Loaded {len(self.forecast_df)} demand forecasts")
        print(f"  Date range: {self.forecast_df['date'].min().date()} to {self.forecast_df['date'].max().date()}")
        print(f"  Customers: {self.forecast_df['customer'].nunique()}")
        print(f"  SKUs: {self.forecast_df['sku'].nunique()}")
        
    def get_daily_demand(self):
        """Aggregate demand by day"""
        daily = self.forecast_df.groupby('date').agg({
            'forecasted_demand': 'sum',
            'confidence_level': lambda x: x.mode()[0] if len(x.mode()) > 0 else 'medium'
        }).reset_index()
        
        daily.columns = ['date', 'total_demand', 'confidence']
        
        print("\nDaily Demand Summary:")
        print(f"  Total 30-day demand: {daily['total_demand'].sum():,} units")
        print(f"  Average daily demand: {daily['total_demand'].mean():.1f} units")
        print(f"  Peak daily demand: {daily['total_demand'].max():,} units")
        print(f"  Min daily demand: {daily['total_demand'].min():,} units")
        
        return daily
    
    def get_customer_demand(self):
        """Get demand by customer and date"""
        customer_daily = self.forecast_df.groupby(['date', 'customer']).agg({
            'forecasted_demand': 'sum'
        }).reset_index()
        
        customer_daily.columns = ['date', 'customer', 'demand']
        
        return customer_daily


# ============================================================================
# PART 2: GENERATE FLIGHT CAPACITY DATA
# ============================================================================

class FlightCapacityGenerator:
    """Generate realistic flight capacity data for Tricolor network"""
    
    def __init__(self, seed=42):
        np.random.seed(seed)
        
        # Define Tricolor routes (FedEx's domestic network)
        self.routes = [
            {'route_id': 'MEM-LAX', 'origin': 'Memphis', 'destination': 'Los Angeles', 'distance': 1603},
            {'route_id': 'MEM-ORD', 'origin': 'Memphis', 'destination': 'Chicago', 'distance': 482},
            {'route_id': 'MEM-JFK', 'origin': 'Memphis', 'destination': 'New York', 'distance': 872},
            {'route_id': 'MEM-MIA', 'origin': 'Memphis', 'destination': 'Miami', 'distance': 872},
            {'route_id': 'LAX-SFO', 'origin': 'Los Angeles', 'destination': 'San Francisco', 'distance': 337},
            {'route_id': 'ORD-BOS', 'origin': 'Chicago', 'destination': 'Boston', 'distance': 864},
            {'route_id': 'JFK-ATL', 'origin': 'New York', 'destination': 'Atlanta', 'distance': 746},
            {'route_id': 'MIA-ATL', 'origin': 'Miami', 'destination': 'Atlanta', 'distance': 594},
        ]
        
        # Aircraft types with capacities (in pounds)
        self.aircraft_types = [
            {'type': 'Boeing 757-200F', 'capacity_lbs': 87700, 'cost_per_mile': 4.5, 'speed_mph': 530},
            {'type': 'Boeing 767-300F', 'capacity_lbs': 127900, 'cost_per_mile': 5.8, 'speed_mph': 530},
            {'type': 'Airbus A300-600F', 'capacity_lbs': 110200, 'cost_per_mile': 5.2, 'speed_mph': 520},
            {'type': 'Boeing 777F', 'capacity_lbs': 226000, 'cost_per_mile': 8.5, 'speed_mph': 560},
        ]
        
    def generate_flight_schedule(self, start_date, days=30):
        """Generate flight schedule for Tricolor network"""
        print("\n" + "="*80)
        print("GENERATING FLIGHT CAPACITY DATA")
        print("="*80)
        
        flights = []
        flight_id = 1000
        
        for day in range(days):
            date = start_date + timedelta(days=day)
            is_weekend = date.weekday() >= 5
            
            # Fewer flights on weekends
            daily_flight_multiplier = 0.7 if is_weekend else 1.0
            
            for route in self.routes:
                # Number of flights per route per day (2-4 flights typically)
                num_flights = int(np.random.choice([2, 3, 4]) * daily_flight_multiplier)
                
                for flight_num in range(num_flights):
                    # Select aircraft type (weighted toward smaller aircraft)
                    aircraft = np.random.choice(self.aircraft_types, p=[0.35, 0.30, 0.25, 0.10])
                    
                    # Flight departure time
                    hour = int(np.random.choice([1, 6, 12, 18, 23]))  # Typical cargo flight times
                    departure_time = datetime.combine(date.date(), datetime.min.time()) + timedelta(hours=hour)
                    
                    # Calculate operational cost
                    base_cost = aircraft['cost_per_mile'] * route['distance']
                    
                    # Fuel surcharge varies
                    fuel_surcharge_pct = np.random.uniform(0.15, 0.25)
                    
                    # Operating cost
                    operating_cost = base_cost * (1 + fuel_surcharge_pct)
                    
                    # Current utilization (random between 50-95%)
                    current_utilization = np.random.uniform(0.50, 0.95)
                    
                    # Available capacity
                    available_capacity = aircraft['capacity_lbs'] * (1 - current_utilization)
                    
                    flights.append({
                        'flight_id': f"FX{flight_id}",
                        'date': date,
                        'departure_time': departure_time,
                        'route_id': route['route_id'],
                        'origin': route['origin'],
                        'destination': route['destination'],
                        'distance_miles': route['distance'],
                        'aircraft_type': aircraft['type'],
                        'max_capacity_lbs': aircraft['capacity_lbs'],
                        'current_utilization_pct': current_utilization * 100,
                        'available_capacity_lbs': available_capacity,
                        'cost_per_mile': aircraft['cost_per_mile'],
                        'operating_cost': operating_cost,
                        'fuel_surcharge_pct': fuel_surcharge_pct * 100,
                        'speed_mph': aircraft['speed_mph']
                    })
                    
                    flight_id += 1
        
        df_flights = pd.DataFrame(flights)
        
        print(f"\n✓ Generated {len(df_flights)} flights")
        print(f"  Routes: {len(self.routes)}")
        print(f"  Aircraft types: {len(self.aircraft_types)}")
        print(f"  Total capacity available: {df_flights['available_capacity_lbs'].sum():,.0f} lbs")
        print(f"  Average flight cost: ${df_flights['operating_cost'].mean():,.2f}")
        
        return df_flights


# ============================================================================
# PART 3: CAPACITY OPTIMIZATION ENGINE
# ============================================================================

class CapacityOptimizer:
    """Optimize flight capacity allocation using demand forecasts"""
    
    def __init__(self, demand_df, flights_df):
        self.demand_df = demand_df.copy()
        self.flights_df = flights_df.copy()
        
        # Assume average package weight (lbs per unit)
        self.avg_package_weight = np.random.uniform(15, 25)  # 15-25 lbs average
        
        print("\n" + "="*80)
        print("CAPACITY OPTIMIZATION")
        print("="*80)
        print(f"\nAssumption: Average package weight = {self.avg_package_weight:.1f} lbs/unit")
        
    def convert_units_to_weight(self):
        """Convert demand units to weight (lbs)"""
        self.demand_df['demand_lbs'] = self.demand_df['total_demand'] * self.avg_package_weight
        
        print(f"\nTotal 30-day demand: {self.demand_df['demand_lbs'].sum():,.0f} lbs")
        print(f"Average daily demand: {self.demand_df['demand_lbs'].mean():,.0f} lbs")
        
    def calculate_capacity_utilization(self):
        """Calculate optimal capacity utilization"""
        
        self.convert_units_to_weight()
        
        # Aggregate by date
        daily_flights = self.flights_df.groupby('date').agg({
            'available_capacity_lbs': 'sum',
            'flight_id': 'count',
            'operating_cost': 'sum'
        }).reset_index()
        
        daily_flights.columns = ['date', 'total_available_capacity', 'num_flights', 'total_operating_cost']
        
        # Merge with demand
        optimization_df = self.demand_df.merge(daily_flights, on='date', how='left')
        
        # Calculate utilization metrics
        optimization_df['capacity_needed_lbs'] = optimization_df['demand_lbs']
        optimization_df['capacity_surplus_deficit'] = (
            optimization_df['total_available_capacity'] - optimization_df['capacity_needed_lbs']
        )
        optimization_df['utilization_rate'] = (
            optimization_df['capacity_needed_lbs'] / optimization_df['total_available_capacity'] * 100
        )
        optimization_df['utilization_status'] = optimization_df['utilization_rate'].apply(
            lambda x: 'Under-utilized' if x < 70 else 'Optimal' if x < 90 else 'Over-utilized'
        )
        
        # Cost per pound
        optimization_df['cost_per_lb'] = (
            optimization_df['total_operating_cost'] / optimization_df['total_available_capacity']
        )
        
        # Potential cost savings from optimization
        optimization_df['potential_savings'] = optimization_df.apply(
            lambda row: row['capacity_surplus_deficit'] * row['cost_per_lb'] if row['capacity_surplus_deficit'] > 0 else 0,
            axis=1
        )
        
        self.optimization_df = optimization_df
        
        print("\n" + "="*80)
        print("OPTIMIZATION RESULTS")
        print("="*80)
        
        print("\nCapacity Utilization Summary:")
        status_counts = optimization_df['utilization_status'].value_counts()
        for status, count in status_counts.items():
            print(f"  {status}: {count} days ({count/len(optimization_df)*100:.1f}%)")
        
        print(f"\nAverage Utilization Rate: {optimization_df['utilization_rate'].mean():.1f}%")
        print(f"Total Potential Savings: ${optimization_df['potential_savings'].sum():,.2f}")
        print(f"Average Cost per Pound: ${optimization_df['cost_per_lb'].mean():.4f}/lb")
        
        return optimization_df
    
    def generate_flight_recommendations(self):
        """Generate specific flight capacity recommendations"""
        
        recommendations = []
        
        for _, row in self.optimization_df.iterrows():
            date = row['date']
            
            if row['utilization_status'] == 'Under-utilized':
                # Suggest reducing flights
                current_flights = row['num_flights']
                optimal_flights = int(np.ceil(current_flights * row['utilization_rate'] / 100))
                flights_to_reduce = current_flights - optimal_flights
                
                recommendations.append({
                    'date': date,
                    'current_flights': current_flights,
                    'recommended_flights': optimal_flights,
                    'action': 'REDUCE',
                    'flights_change': -flights_to_reduce,
                    'reason': f"Under-utilized capacity ({row['utilization_rate']:.1f}%)",
                    'cost_savings': row['potential_savings']
                })
                
            elif row['utilization_status'] == 'Over-utilized':
                # Suggest adding flights
                current_flights = row['num_flights']
                optimal_flights = int(np.ceil(current_flights * 1.15))  # Add 15% capacity
                flights_to_add = optimal_flights - current_flights
                
                recommendations.append({
                    'date': date,
                    'current_flights': current_flights,
                    'recommended_flights': optimal_flights,
                    'action': 'ADD',
                    'flights_change': flights_to_add,
                    'reason': f"Over-utilized capacity ({row['utilization_rate']:.1f}%)",
                    'cost_savings': 0  # Adding flights has cost, not savings
                })
            else:
                # Optimal - maintain
                recommendations.append({
                    'date': date,
                    'current_flights': row['num_flights'],
                    'recommended_flights': row['num_flights'],
                    'action': 'MAINTAIN',
                    'flights_change': 0,
                    'reason': f"Optimal utilization ({row['utilization_rate']:.1f}%)",
                    'cost_savings': 0
                })
        
        recommendations_df = pd.DataFrame(recommendations)
        
        print("\n" + "="*80)
        print("FLIGHT CAPACITY RECOMMENDATIONS")
        print("="*80)
        
        print("\nActions Summary:")
        action_summary = recommendations_df.groupby('action').agg({
            'flights_change': 'sum',
            'date': 'count',
            'cost_savings': 'sum'
        }).reset_index()
        
        for _, row in action_summary.iterrows():
            if row['action'] == 'REDUCE':
                print(f"  REDUCE: {int(abs(row['flights_change']))} flights over {int(row['date'])} days → Save ${row['cost_savings']:,.2f}")
            elif row['action'] == 'ADD':
                print(f"  ADD: {int(row['flights_change'])} flights over {int(row['date'])} days")
            else:
                print(f"  MAINTAIN: {int(row['date'])} days optimal")
        
        total_savings = recommendations_df['cost_savings'].sum()
        print(f"\nTotal Potential Monthly Savings: ${total_savings:,.2f}")
        
        return recommendations_df


# ============================================================================
# PART 4: PRICING STRATEGY ENGINE
# ============================================================================

class PricingStrategyEngine:
    """Generate dynamic pricing recommendations for customers"""
    
    def __init__(self, optimization_df, demand_df):
        self.optimization_df = optimization_df
        self.demand_df = demand_df
        
        # Base pricing (per lb)
        self.base_price_per_lb = 1.50  # $1.50/lb base rate
        
        print("\n" + "="*80)
        print("PRICING STRATEGY OPTIMIZATION")
        print("="*80)
        
    def calculate_dynamic_pricing(self):
        """Calculate dynamic pricing based on capacity utilization"""
        
        pricing_df = self.optimization_df[['date', 'utilization_rate', 'cost_per_lb', 
                                           'capacity_surplus_deficit', 'confidence']].copy()
        
        # Dynamic pricing factors
        pricing_df['utilization_factor'] = pricing_df['utilization_rate'].apply(
            lambda x: 0.80 if x < 60 else 0.90 if x < 70 else 1.00 if x < 85 else 1.15 if x < 95 else 1.30
        )
        
        # Confidence factor (lower prices for low confidence forecasts to encourage bookings)
        pricing_df['confidence_factor'] = pricing_df['confidence'].map({
            'high': 1.00,
            'medium': 0.95,
            'low': 0.90
        })
        
        # Calculate recommended price
        pricing_df['recommended_price_per_lb'] = (
            self.base_price_per_lb * 
            pricing_df['utilization_factor'] * 
            pricing_df['confidence_factor']
        )
        
        # Calculate discount percentage from base
        pricing_df['discount_pct'] = (
            (self.base_price_per_lb - pricing_df['recommended_price_per_lb']) / 
            self.base_price_per_lb * 100
        )
        
        # Pricing tier
        pricing_df['pricing_tier'] = pricing_df['recommended_price_per_lb'].apply(
            lambda x: 'Premium' if x >= 1.40 else 'Standard' if x >= 1.20 else 'Discount'
        )
        
        self.pricing_df = pricing_df
        
        print("\nPricing Tiers Summary:")
        tier_summary = pricing_df.groupby('pricing_tier').agg({
            'date': 'count',
            'recommended_price_per_lb': 'mean',
            'discount_pct': 'mean'
        }).reset_index()
        
        for _, row in tier_summary.iterrows():
            print(f"  {row['pricing_tier']}: {int(row['date'])} days, "
                  f"Avg ${row['recommended_price_per_lb']:.3f}/lb, "
                  f"Avg {row['discount_pct']:.1f}% from base")
        
        print(f"\nBase Price: ${self.base_price_per_lb:.2f}/lb")
        print(f"Price Range: ${pricing_df['recommended_price_per_lb'].min():.2f} - "
              f"${pricing_df['recommended_price_per_lb'].max():.2f}/lb")
        
        return pricing_df
    
    def generate_customer_recommendations(self):
        """Generate personalized recommendations for customers"""
        
        # Get customer-level demand
        customer_demand = self.demand_df.groupby(['date', 'customer']).agg({
            'demand': 'sum'
        }).reset_index()
        
        # Merge with pricing
        customer_pricing = customer_demand.merge(
            self.pricing_df[['date', 'recommended_price_per_lb', 'pricing_tier', 'discount_pct']],
            on='date',
            how='left'
        )
        
        # Assume same average weight
        avg_weight = 20  # lbs per unit
        customer_pricing['total_weight_lbs'] = customer_pricing['demand'] * avg_weight
        customer_pricing['total_cost'] = (
            customer_pricing['total_weight_lbs'] * customer_pricing['recommended_price_per_lb']
        )
        
        # Find best shipping days (lowest cost)
        customer_recommendations = []
        
        for customer in customer_pricing['customer'].unique():
            customer_data = customer_pricing[customer_pricing['customer'] == customer].copy()
            customer_data = customer_data.sort_values('recommended_price_per_lb')
            
            # Get best 5 days
            best_days = customer_data.head(5)
            
            # Get worst 5 days
            worst_days = customer_data.tail(5)
            
            # Calculate potential savings
            avg_best_price = best_days['recommended_price_per_lb'].mean()
            avg_worst_price = worst_days['recommended_price_per_lb'].mean()
            total_weight = customer_data['total_weight_lbs'].sum()
            
            potential_savings = (avg_worst_price - avg_best_price) * total_weight
            
            customer_recommendations.append({
                'customer': customer,
                'total_shipments': len(customer_data),
                'total_weight_lbs': total_weight,
                'avg_price_per_lb': customer_data['recommended_price_per_lb'].mean(),
                'best_price_per_lb': avg_best_price,
                'worst_price_per_lb': avg_worst_price,
                'potential_savings': potential_savings,
                'recommendation': f"Ship during discount periods to save up to ${potential_savings:,.2f}"
            })
        
        recommendations_df = pd.DataFrame(customer_recommendations)
        
        print("\n" + "="*80)
        print("CUSTOMER PRICING RECOMMENDATIONS")
        print("="*80)
        
        for _, row in recommendations_df.iterrows():
            print(f"\n{row['customer']}:")
            print(f"  Total Weight: {row['total_weight_lbs']:,.0f} lbs over 30 days")
            print(f"  Average Price: ${row['avg_price_per_lb']:.3f}/lb")
            print(f"  Best Price Available: ${row['best_price_per_lb']:.3f}/lb")
            print(f"  Worst Price: ${row['worst_price_per_lb']:.3f}/lb")
            print(f"  💰 Potential Savings: ${row['potential_savings']:,.2f}")
            print(f"  📋 Recommendation: {row['recommendation']}")
        
        return recommendations_df, customer_pricing


# ============================================================================
# PART 5: DIGITAL INTEGRATION & REAL-TIME FEATURES
# ============================================================================

class DigitalIntegrationEngine:
    """Enable real-time updates and personalized customer interactions"""
    
    def __init__(self):
        print("\n" + "="*80)
        print("DIGITAL INTEGRATION FEATURES")
        print("="*80)
        
    def generate_api_specifications(self):
        """Generate API specs for real-time integration"""
        
        api_specs = {
            'endpoints': [
                {
                    'name': 'Get Capacity Availability',
                    'method': 'GET',
                    'path': '/api/v1/capacity/availability',
                    'description': 'Real-time capacity availability for specific dates',
                    'parameters': {
                        'date': 'YYYY-MM-DD',
                        'origin': 'Airport code',
                        'destination': 'Airport code'
                    },
                    'response': {
                        'available_capacity_lbs': 'float',
                        'utilization_pct': 'float',
                        'price_per_lb': 'float',
                        'recommended_flight_ids': 'list'
                    }
                },
                {
                    'name': 'Get Dynamic Pricing',
                    'method': 'GET',
                    'path': '/api/v1/pricing/dynamic',
                    'description': 'Get current dynamic pricing rates',
                    'parameters': {
                        'customer_id': 'string',
                        'shipment_date': 'YYYY-MM-DD',
                        'weight_lbs': 'float'
                    },
                    'response': {
                        'price_per_lb': 'float',
                        'total_cost': 'float',
                        'discount_available': 'boolean',
                        'discount_pct': 'float',
                        'tier': 'string'
                    }
                },
                {
                    'name': 'Book Shipment',
                    'method': 'POST',
                    'path': '/api/v1/shipments/book',
                    'description': 'Book shipment with optimized pricing',
                    'body': {
                        'customer_id': 'string',
                        'shipment_date': 'YYYY-MM-DD',
                        'weight_lbs': 'float',
                        'origin': 'string',
                        'destination': 'string'
                    },
                    'response': {
                        'booking_id': 'string',
                        'confirmed_price': 'float',
                        'flight_id': 'string',
                        'estimated_delivery': 'YYYY-MM-DD'
                    }
                },
                {
                    'name': 'Get Personalized Recommendations',
                    'method': 'GET',
                    'path': '/api/v1/recommendations/customer',
                    'description': 'Get personalized shipping recommendations',
                    'parameters': {
                        'customer_id': 'string',
                        'forecast_days': 'integer (default 30)'
                    },
                    'response': {
                        'best_shipping_dates': 'list',
                        'potential_savings': 'float',
                        'recommended_strategy': 'string'
                    }
                }
            ]
        }
        
        print("\n✓ API Specifications Generated")
        print(f"  Total Endpoints: {len(api_specs['endpoints'])}")
        for endpoint in api_specs['endpoints']:
            print(f"    • {endpoint['method']} {endpoint['path']}")
        
        return api_specs
    
    def generate_customer_dashboard_features(self):
        """Define features for customer-facing dashboard"""
        
        dashboard_features = {
            'real_time_capacity_monitor': {
                'description': 'Live view of available capacity on preferred routes',
                'update_frequency': 'Every 5 minutes',
                'metrics': ['Available capacity', 'Current utilization', 'Price trend']
            },
            'price_alerts': {
                'description': 'Automated alerts when prices drop below threshold',
                'trigger_conditions': ['Price < $1.30/lb', 'Discount > 15%', 'Low utilization days'],
                'notification_channels': ['Email', 'SMS', 'Push notification', 'API webhook']
            },
            'booking_optimizer': {
                'description': 'AI-powered booking date optimizer',
                'features': [
                    'Show best dates for next 30 days',
                    'Calculate potential savings',
                    'Compare flexible vs fixed dates',
                    'Bulk booking optimization'
                ]
            },
            'personalized_insights': {
                'description': 'Historical analysis and recommendations',
                'insights': [
                    'Your typical shipping patterns',
                    'Days you overpaid vs optimal',
                    'Seasonal trends in your business',
                    'Competitor shipping patterns (anonymized)'
                ]
            },
            'carbon_footprint_tracker': {
                'description': 'ESG reporting for sustainability-conscious customers',
                'metrics': [
                    'CO2 emissions per shipment',
                    'Carbon-neutral shipping options',
                    'Comparison to industry average',
                    'Sustainability score'
                ]
            }
        }
        
        print("\n✓ Customer Dashboard Features Defined")
        for feature_name, feature_data in dashboard_features.items():
            print(f"    • {feature_name}: {feature_data['description']}")
        
        return dashboard_features
    
    def generate_integration_roadmap(self):
        """Create implementation roadmap"""
        
        roadmap = {
            'Phase 1 - Foundation (Months 1-2)': [
                'Deploy demand forecasting API',
                'Build capacity optimization engine',
                'Create basic customer dashboard',
                'Implement dynamic pricing logic'
            ],
            'Phase 2 - Enhancement (Months 3-4)': [
                'Add real-time capacity updates',
                'Implement price alert system',
                'Deploy mobile app (iOS/Android)',
                'Integrate with customer ERP systems'
            ],
            'Phase 3 - Intelligence (Months 5-6)': [
                'Deploy ML-based booking optimizer',
                'Add predictive analytics dashboard',
                'Implement A/B testing for pricing',
                'Launch carbon footprint tracker'
            ],
            'Phase 4 - Scale (Months 7-12)': [
                'Expand to international routes',
                'Add competitor price intelligence',
                'Deploy blockchain for transparency',
                'Implement autonomous rebooking'
            ]
        }
        
        print("\n✓ Digital Integration Roadmap")
        for phase, tasks in roadmap.items():
            print(f"\n  {phase}:")
            for task in tasks:
                print(f"    - {task}")
        
        return roadmap


# ============================================================================
# PART 6: MAIN EXECUTION
# ============================================================================

def main():
    """Main execution function for Segment 2"""
    
    # Step 1: Load demand forecasts
    loader = DemandLoader()
    daily_demand = loader.get_daily_demand()
    customer_demand = loader.get_customer_demand()
    
    # Step 2: Generate flight capacity data
    generator = FlightCapacityGenerator()
    start_date = daily_demand['date'].min()
    flights_df = generator.generate_flight_schedule(start_date, days=30)
    
    # Step 3: Optimize capacity
    optimizer = CapacityOptimizer(daily_demand, flights_df)
    optimization_results = optimizer.calculate_capacity_utilization()
    flight_recommendations = optimizer.generate_flight_recommendations()
    
    # Step 4: Generate pricing strategy
    pricing_engine = PricingStrategyEngine(optimization_results, customer_demand)
    pricing_results = pricing_engine.calculate_dynamic_pricing()
    customer_recommendations, customer_pricing = pricing_engine.generate_customer_recommendations()
    
    # Step 5: Digital integration specifications
    digital_engine = DigitalIntegrationEngine()
    api_specs = digital_engine.generate_api_specifications()
    dashboard_features = digital_engine.generate_customer_dashboard_features()
    integration_roadmap = digital_engine.generate_integration_roadmap()
    
    # Save all outputs
    print("\n" + "="*80)
    print("SAVING OUTPUTS")
    print("="*80)
    
    # Save optimization results
    optimization_results.to_csv('capacity_optimization.csv', index=False)
    print("✓ Saved: capacity_optimization.csv")
    
    # Save flight recommendations
    flight_recommendations.to_csv('flight_recommendations.csv', index=False)
    print("✓ Saved: flight_recommendations.csv")
    
    # Save pricing results
    pricing_results.to_csv('pricing_strategy.csv', index=False)
    print("✓ Saved: pricing_strategy.csv")
    
    # Save customer recommendations
    customer_recommendations.to_csv('customer_recommendations.csv', index=False)
    print("✓ Saved: customer_recommendations.csv")
    
    # Save customer pricing details
    customer_pricing.to_csv('customer_pricing_details.csv', index=False)
    print("✓ Saved: customer_pricing_details.csv")
    
    # Save flight capacity data
    flights_df.to_csv('flight_capacity_data.csv', index=False)
    print("✓ Saved: flight_capacity_data.csv")
    
    # Save API specs and digital features
    with open('api_specifications.json', 'w') as f:
        json.dump(api_specs, f, indent=2)
    print("✓ Saved: api_specifications.json")
    
    with open('dashboard_features.json', 'w') as f:
        json.dump(dashboard_features, f, indent=2)
    print("✓ Saved: dashboard_features.json")
    
    with open('integration_roadmap.json', 'w') as f:
        json.dump(integration_roadmap, f, indent=2)
    print("✓ Saved: integration_roadmap.json")
    
    # Summary statistics
    print("\n" + "="*80)
    print("SEGMENT 2 COMPLETE")
    print("="*80)
    
    print("\nKey Achievements:")
    print(f"  ✓ Optimized {len(flights_df)} flights across {len(generator.routes)} routes")
    print(f"  ✓ Generated pricing for {len(pricing_results)} days")
    print(f"  ✓ Created recommendations for {len(customer_recommendations)} customers")
    print(f"  ✓ Identified ${flight_recommendations['cost_savings'].sum():,.2f} in potential savings")
    print(f"  ✓ Defined {len(api_specs['endpoints'])} API endpoints for digital integration")
    
    print("\nDeliverables:")
    print("  ✓ Optimized logistics plan (capacity_optimization.csv)")
    print("  ✓ Flight capacity recommendations (flight_recommendations.csv)")
    print("  ✓ Dynamic pricing strategy (pricing_strategy.csv)")
    print("  ✓ Customer recommendations (customer_recommendations.csv)")
    print("  ✓ Digital integration specs (API, dashboard, roadmap)")
    
    print("\n" + "="*80)
    
    return {
        'optimization_results': optimization_results,
        'flight_recommendations': flight_recommendations,
        'pricing_results': pricing_results,
        'customer_recommendations': customer_recommendations,
        'api_specs': api_specs,
        'dashboard_features': dashboard_features
    }


if __name__ == "__main__":
    results = main()
