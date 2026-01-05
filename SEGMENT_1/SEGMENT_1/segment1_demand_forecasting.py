"""
Segment 1: Customer-Centric Demand Forecasting
AI-Driven Demand Forecasting for FedEx Tricolor

This script forecasts customer SKU demand using:
1. Promotional Campaigns
2. Global Sustainability Trends & Regulatory Policies
3. Digital Platform Sentiment Analysis
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# For ML models
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

# For time series
from statsmodels.tsa.holtwinters import ExponentialSmoothing
import json

print("="*80)
print("SEGMENT 1: CUSTOMER-CENTRIC DEMAND FORECASTING")
print("FedEx Tricolor Capacity Optimization Challenge")
print("="*80)

# ============================================================================
# PART 1: DATA GENERATION
# ============================================================================

class DataGenerator:
    """Generate synthetic but realistic data for the forecasting challenge"""
    
    def __init__(self, seed=42):
        np.random.seed(seed)
        self.customers = ['Customer_A', 'Customer_B', 'Customer_C']
        self.skus = {
            'Customer_A': ['SKU_A001', 'SKU_A002', 'SKU_A003'],
            'Customer_B': ['SKU_B001', 'SKU_B002'],
            'Customer_C': ['SKU_C001', 'SKU_C002', 'SKU_C003', 'SKU_C004']
        }
        
    def generate_historical_demand(self, days=365):
        """Generate historical demand data with realistic patterns"""
        print("\n[1/4] Generating Historical Demand Data...")
        
        data = []
        start_date = datetime.now() - timedelta(days=days)
        
        for customer in self.customers:
            for sku in self.skus[customer]:
                # Base demand varies by SKU
                base_demand = np.random.randint(100, 500)
                
                for day in range(days):
                    date = start_date + timedelta(days=day)
                    
                    # Seasonal pattern (higher in Q4)
                    seasonal_factor = 1 + 0.3 * np.sin(2 * np.pi * day / 365 + np.pi/2)
                    
                    # Weekly pattern (lower on weekends)
                    weekly_factor = 0.7 if date.weekday() >= 5 else 1.0
                    
                    # Random variation
                    noise = np.random.normal(1, 0.15)
                    
                    # Calculate demand
                    demand = int(base_demand * seasonal_factor * weekly_factor * noise)
                    demand = max(0, demand)  # No negative demand
                    
                    data.append({
                        'date': date,
                        'customer': customer,
                        'sku': sku,
                        'actual_demand': demand
                    })
        
        df = pd.DataFrame(data)
        print(f"   ✓ Generated {len(df)} demand records across {days} days")
        return df
    
    def generate_promotional_campaigns(self):
        """Generate promotional campaign data"""
        print("\n[2/4] Generating Promotional Campaign Data...")
        
        campaigns = []
        base_date = datetime.now() - timedelta(days=365)
        
        # Black Friday
        campaigns.append({
            'campaign_id': 'BF2024',
            'customer': 'Customer_A',
            'start_date': base_date + timedelta(days=330),
            'end_date': base_date + timedelta(days=337),
            'discount_pct': 25,
            'campaign_type': 'seasonal',
            'expected_lift': 2.5
        })
        
        # Cyber Monday
        campaigns.append({
            'campaign_id': 'CM2024',
            'customer': 'Customer_B',
            'start_date': base_date + timedelta(days=333),
            'end_date': base_date + timedelta(days=340),
            'discount_pct': 20,
            'campaign_type': 'seasonal',
            'expected_lift': 2.0
        })
        
        # Summer Sale
        campaigns.append({
            'campaign_id': 'SUM2024',
            'customer': 'Customer_C',
            'start_date': base_date + timedelta(days=180),
            'end_date': base_date + timedelta(days=195),
            'discount_pct': 15,
            'campaign_type': 'clearance',
            'expected_lift': 1.8
        })
        
        # Flash Sales (multiple)
        for i in range(5):
            campaigns.append({
                'campaign_id': f'FLASH{i+1}',
                'customer': np.random.choice(self.customers),
                'start_date': base_date + timedelta(days=np.random.randint(30, 350)),
                'end_date': base_date + timedelta(days=np.random.randint(30, 350)) + timedelta(days=3),
                'discount_pct': np.random.randint(10, 30),
                'campaign_type': 'flash',
                'expected_lift': np.random.uniform(1.3, 2.0)
            })
        
        df_campaigns = pd.DataFrame(campaigns)
        print(f"   ✓ Generated {len(df_campaigns)} promotional campaigns")
        return df_campaigns
    
    def generate_sustainability_data(self):
        """Generate sustainability trends and regulatory data"""
        print("\n[3/4] Generating Sustainability & Regulatory Data...")
        
        sustainability_events = [
            {
                'event_id': 'REG001',
                'date': datetime.now() - timedelta(days=300),
                'event_type': 'regulation',
                'description': 'EU Carbon Border Tax Implementation',
                'impact_score': 0.85,
                'affected_regions': ['EU', 'UK'],
                'impact_on_demand': -0.05  # Slight negative due to costs
            },
            {
                'event_id': 'TREND001',
                'date': datetime.now() - timedelta(days=250),
                'event_type': 'sustainability_trend',
                'description': 'Rise in Eco-Friendly Packaging Demand',
                'impact_score': 0.92,
                'affected_regions': ['Global'],
                'impact_on_demand': 0.15  # Positive for sustainable products
            },
            {
                'event_id': 'REG002',
                'date': datetime.now() - timedelta(days=200),
                'event_type': 'regulation',
                'description': 'US EPA Stricter Emissions Standards',
                'impact_score': 0.78,
                'affected_regions': ['US'],
                'impact_on_demand': -0.03
            },
            {
                'event_id': 'TREND002',
                'date': datetime.now() - timedelta(days=150),
                'event_type': 'sustainability_trend',
                'description': 'Corporate ESG Reporting Mandates',
                'impact_score': 0.88,
                'affected_regions': ['Global'],
                'impact_on_demand': 0.08
            },
            {
                'event_id': 'REG003',
                'date': datetime.now() - timedelta(days=100),
                'event_type': 'regulation',
                'description': 'Plastic Packaging Ban in Major Markets',
                'impact_score': 0.95,
                'affected_regions': ['EU', 'Canada'],
                'impact_on_demand': 0.12  # Positive for alternatives
            }
        ]
        
        df_sustainability = pd.DataFrame(sustainability_events)
        print(f"   ✓ Generated {len(df_sustainability)} sustainability/regulatory events")
        return df_sustainability
    
    def generate_sentiment_data(self, days=365):
        """Generate digital platform sentiment data"""
        print("\n[4/4] Generating Digital Sentiment Data...")
        
        sentiment_data = []
        start_date = datetime.now() - timedelta(days=days)
        
        for customer in self.customers:
            for sku in self.skus[customer]:
                for day in range(0, days, 7):  # Weekly sentiment analysis
                    date = start_date + timedelta(days=day)
                    
                    # Base sentiment varies by SKU
                    base_sentiment = np.random.uniform(0.6, 0.85)
                    
                    # Trending products have higher sentiment
                    trend_boost = np.random.uniform(0, 0.1) if np.random.random() > 0.7 else 0
                    
                    sentiment_score = min(1.0, base_sentiment + trend_boost)
                    
                    sentiment_data.append({
                        'date': date,
                        'customer': customer,
                        'sku': sku,
                        'sentiment_score': sentiment_score,
                        'review_count': np.random.randint(50, 500),
                        'social_mentions': np.random.randint(100, 2000),
                        'positive_ratio': sentiment_score,
                        'negative_ratio': 1 - sentiment_score,
                        'trending_score': np.random.uniform(0.3, 0.9)
                    })
        
        df_sentiment = pd.DataFrame(sentiment_data)
        print(f"   ✓ Generated {len(df_sentiment)} sentiment records")
        return df_sentiment


# ============================================================================
# PART 2: FEATURE ENGINEERING
# ============================================================================

class FeatureEngineer:
    """Engineer features from multiple data sources"""
    
    def __init__(self, demand_df, campaigns_df, sustainability_df, sentiment_df):
        self.demand_df = demand_df.copy()
        self.campaigns_df = campaigns_df.copy()
        self.sustainability_df = sustainability_df.copy()
        self.sentiment_df = sentiment_df.copy()
        
    def merge_all_features(self):
        """Merge all data sources into a single feature matrix"""
        print("\n" + "="*80)
        print("FEATURE ENGINEERING")
        print("="*80)
        
        # Start with demand data
        df = self.demand_df.copy()
        
        # Add time-based features
        print("\n[1/4] Engineering Time-Based Features...")
        df['year'] = df['date'].dt.year
        df['month'] = df['date'].dt.month
        df['day_of_week'] = df['date'].dt.dayofweek
        df['day_of_year'] = df['date'].dt.dayofyear
        df['week_of_year'] = df['date'].dt.isocalendar().week
        df['is_weekend'] = (df['day_of_week'] >= 5).astype(int)
        df['quarter'] = df['date'].dt.quarter
        print("   ✓ Added 7 time-based features")
        
        # Add promotional features
        print("\n[2/4] Engineering Promotional Features...")
        df['is_promo'] = 0
        df['promo_discount'] = 0.0
        df['promo_expected_lift'] = 1.0
        
        for _, campaign in self.campaigns_df.iterrows():
            mask = (
                (df['customer'] == campaign['customer']) &
                (df['date'] >= campaign['start_date']) &
                (df['date'] <= campaign['end_date'])
            )
            df.loc[mask, 'is_promo'] = 1
            df.loc[mask, 'promo_discount'] = campaign['discount_pct']
            df.loc[mask, 'promo_expected_lift'] = campaign['expected_lift']
        
        print(f"   ✓ Applied {len(self.campaigns_df)} promotional campaigns")
        
        # Add sustainability impact
        print("\n[3/4] Engineering Sustainability Features...")
        df['sustainability_impact'] = 0.0
        df['regulatory_pressure'] = 0.0
        
        for _, event in self.sustainability_df.iterrows():
            mask = df['date'] >= event['date']
            if event['event_type'] == 'regulation':
                df.loc[mask, 'regulatory_pressure'] += event['impact_score'] * 0.1
            else:
                df.loc[mask, 'sustainability_impact'] += event['impact_on_demand']
        
        print(f"   ✓ Applied {len(self.sustainability_df)} sustainability events")
        
        # Merge sentiment data
        print("\n[4/4] Merging Sentiment Features...")
        # Round dates to nearest week for merging
        df['date_week'] = df['date'].dt.to_period('W').dt.start_time
        self.sentiment_df['date_week'] = self.sentiment_df['date'].dt.to_period('W').dt.start_time
        
        df = df.merge(
            self.sentiment_df[['date_week', 'customer', 'sku', 'sentiment_score', 
                              'review_count', 'social_mentions', 'trending_score']],
            on=['date_week', 'customer', 'sku'],
            how='left'
        )
        
        # Fill missing sentiment with neutral values
        df['sentiment_score'].fillna(0.7, inplace=True)
        df['review_count'].fillna(100, inplace=True)
        df['social_mentions'].fillna(500, inplace=True)
        df['trending_score'].fillna(0.5, inplace=True)
        
        print("   ✓ Merged sentiment data")
        
        # Add lag features
        print("\n[5/5] Creating Lag Features...")
        df = df.sort_values(['customer', 'sku', 'date'])
        
        for lag in [7, 14, 30]:
            df[f'demand_lag_{lag}'] = df.groupby(['customer', 'sku'])['actual_demand'].shift(lag)
        
        # Rolling statistics
        for window in [7, 14, 30]:
            df[f'demand_rolling_mean_{window}'] = df.groupby(['customer', 'sku'])['actual_demand'].transform(
                lambda x: x.rolling(window=window, min_periods=1).mean()
            )
            df[f'demand_rolling_std_{window}'] = df.groupby(['customer', 'sku'])['actual_demand'].transform(
                lambda x: x.rolling(window=window, min_periods=1).std()
            )
        
        df.fillna(0, inplace=True)
        print(f"   ✓ Created lag and rolling features")
        
        print(f"\n✓ Total Features Created: {len(df.columns)}")
        
        return df


# ============================================================================
# PART 3: DEMAND FORECASTING MODEL
# ============================================================================

class DemandForecaster:
    """ML-based demand forecasting model"""
    
    def __init__(self):
        self.models = {}
        self.scalers = {}
        self.feature_importance = {}
        
    def prepare_features(self, df):
        """Prepare feature matrix for modeling"""
        # Exclude non-feature columns
        exclude_cols = ['date', 'customer', 'sku', 'actual_demand', 'date_week']
        feature_cols = [col for col in df.columns if col not in exclude_cols]
        
        return feature_cols
    
    def train_model(self, df, customer, sku):
        """Train model for specific customer-SKU combination"""
        # Filter data for this customer-SKU
        df_subset = df[(df['customer'] == customer) & (df['sku'] == sku)].copy()
        df_subset = df_subset.sort_values('date')
        
        # Prepare features
        feature_cols = self.prepare_features(df_subset)
        X = df_subset[feature_cols]
        y = df_subset['actual_demand']
        
        # Split data (last 60 days for testing)
        split_idx = len(df_subset) - 60
        X_train, X_test = X[:split_idx], X[split_idx:]
        y_train, y_test = y[:split_idx], y[split_idx:]
        
        # Scale features
        scaler = StandardScaler()
        X_train_scaled = scaler.fit_transform(X_train)
        X_test_scaled = scaler.transform(X_test)
        
        # Train ensemble of models
        rf_model = RandomForestRegressor(n_estimators=100, max_depth=10, random_state=42)
        gb_model = GradientBoostingRegressor(n_estimators=100, max_depth=5, random_state=42)
        
        rf_model.fit(X_train_scaled, y_train)
        gb_model.fit(X_train_scaled, y_train)
        
        # Make predictions (ensemble average)
        rf_pred = rf_model.predict(X_test_scaled)
        gb_pred = gb_model.predict(X_test_scaled)
        y_pred = (rf_pred + gb_pred) / 2
        
        # Calculate metrics
        mae = mean_absolute_error(y_test, y_pred)
        rmse = np.sqrt(mean_squared_error(y_test, y_pred))
        r2 = r2_score(y_test, y_pred)
        
        # Store models
        model_key = f"{customer}_{sku}"
        self.models[model_key] = {
            'rf': rf_model,
            'gb': gb_model,
            'scaler': scaler,
            'features': feature_cols
        }
        
        # Store feature importance
        self.feature_importance[model_key] = pd.DataFrame({
            'feature': feature_cols,
            'importance': rf_model.feature_importances_
        }).sort_values('importance', ascending=False)
        
        return {
            'mae': mae,
            'rmse': rmse,
            'r2': r2,
            'train_size': len(X_train),
            'test_size': len(X_test)
        }
    
    def predict(self, df, customer, sku):
        """Make predictions for specific customer-SKU"""
        model_key = f"{customer}_{sku}"
        
        if model_key not in self.models:
            raise ValueError(f"Model not trained for {customer} - {sku}")
        
        model_info = self.models[model_key]
        feature_cols = model_info['features']
        
        # Prepare features
        df_subset = df[(df['customer'] == customer) & (df['sku'] == sku)].copy()
        X = df_subset[feature_cols]
        X_scaled = model_info['scaler'].transform(X)
        
        # Ensemble prediction
        rf_pred = model_info['rf'].predict(X_scaled)
        gb_pred = model_info['gb'].predict(X_scaled)
        predictions = (rf_pred + gb_pred) / 2
        
        return predictions


# ============================================================================
# PART 4: MAIN EXECUTION & ANALYSIS
# ============================================================================

def main():
    """Main execution function"""
    
    # Generate data
    print("\n" + "="*80)
    print("DATA GENERATION")
    print("="*80)
    
    generator = DataGenerator()
    demand_df = generator.generate_historical_demand(days=365)
    campaigns_df = generator.generate_promotional_campaigns()
    sustainability_df = generator.generate_sustainability_data()
    sentiment_df = generator.generate_sentiment_data(days=365)
    
    # Feature engineering
    engineer = FeatureEngineer(demand_df, campaigns_df, sustainability_df, sentiment_df)
    feature_df = engineer.merge_all_features()
    
    # Train models
    print("\n" + "="*80)
    print("MODEL TRAINING")
    print("="*80)
    
    forecaster = DemandForecaster()
    results = []
    
    customers = feature_df['customer'].unique()
    
    for customer in customers:
        skus = feature_df[feature_df['customer'] == customer]['sku'].unique()
        
        print(f"\n{customer}:")
        for sku in skus:
            print(f"  Training model for {sku}...", end=" ")
            metrics = forecaster.train_model(feature_df, customer, sku)
            print(f"✓ MAE: {metrics['mae']:.2f}, RMSE: {metrics['rmse']:.2f}, R²: {metrics['r2']:.3f}")
            
            results.append({
                'customer': customer,
                'sku': sku,
                **metrics
            })
    
    # Generate forecasts
    print("\n" + "="*80)
    print("GENERATING FORECASTS")
    print("="*80)
    
    forecast_results = []
    
    # Create future dates (next 30 days)
    last_date = feature_df['date'].max()
    future_dates = pd.date_range(start=last_date + timedelta(days=1), periods=30, freq='D')
    
    print(f"\nForecasting demand for next 30 days ({future_dates[0].date()} to {future_dates[-1].date()})")
    
    for customer in customers:
        skus = feature_df[feature_df['customer'] == customer]['sku'].unique()
        
        for sku in skus:
            # Get last known features
            last_features = feature_df[
                (feature_df['customer'] == customer) & 
                (feature_df['sku'] == sku)
            ].tail(1).copy()
            
            # Generate future feature rows
            future_rows = []
            for future_date in future_dates:
                row = last_features.copy()
                row['date'] = future_date
                row['month'] = future_date.month
                row['day_of_week'] = future_date.dayofweek
                row['day_of_year'] = future_date.dayofyear
                row['week_of_year'] = future_date.isocalendar().week
                row['is_weekend'] = int(future_date.dayofweek >= 5)
                row['quarter'] = (future_date.month - 1) // 3 + 1
                
                # Assume no promotions in forecast period (conservative)
                row['is_promo'] = 0
                row['promo_discount'] = 0.0
                row['promo_expected_lift'] = 1.0
                
                future_rows.append(row)
            
            future_df = pd.concat(future_rows, ignore_index=True)
            
            # Make predictions
            predictions = forecaster.predict(future_df, customer, sku)
            
            for i, (date, pred) in enumerate(zip(future_dates, predictions)):
                forecast_results.append({
                    'forecast_date': datetime.now(),
                    'date': date,
                    'customer': customer,
                    'sku': sku,
                    'forecasted_demand': int(max(0, pred)),
                    'confidence_level': 'high' if i < 7 else 'medium' if i < 21 else 'low'
                })
    
    forecast_df = pd.DataFrame(forecast_results)
    
    # Display results
    print(f"\n✓ Generated {len(forecast_df)} forecast records")
    
    # Detailed analysis for Customer_A
    print("\n" + "="*80)
    print("DETAILED CUSTOMER ANALYSIS: Customer_A")
    print("="*80)
    
    customer_a_forecast = forecast_df[forecast_df['customer'] == 'Customer_A']
    
    print("\n1. DEMAND FORECAST SUMMARY")
    print("-" * 80)
    for sku in customer_a_forecast['sku'].unique():
        sku_data = customer_a_forecast[customer_a_forecast['sku'] == sku]
        total_demand = sku_data['forecasted_demand'].sum()
        avg_daily_demand = sku_data['forecasted_demand'].mean()
        peak_demand = sku_data['forecasted_demand'].max()
        
        print(f"\n{sku}:")
        print(f"  Total 30-day demand: {total_demand:,} units")
        print(f"  Average daily demand: {avg_daily_demand:.1f} units")
        print(f"  Peak daily demand: {peak_demand} units")
    
    print("\n\n2. FEATURE IMPORTANCE ANALYSIS")
    print("-" * 80)
    for sku in customer_a_forecast['sku'].unique():
        model_key = f"Customer_A_{sku}"
        importance_df = forecaster.feature_importance[model_key].head(10)
        
        print(f"\n{sku} - Top 10 Features:")
        for idx, row in importance_df.iterrows():
            print(f"  {row['feature']:.<50} {row['importance']:.4f}")
    
    print("\n\n3. PROMOTIONAL IMPACT ANALYSIS")
    print("-" * 80)
    promo_analysis = campaigns_df[campaigns_df['customer'] == 'Customer_A']
    if len(promo_analysis) > 0:
        for _, campaign in promo_analysis.iterrows():
            print(f"\n{campaign['campaign_id']}:")
            print(f"  Type: {campaign['campaign_type']}")
            print(f"  Duration: {campaign['start_date'].date()} to {campaign['end_date'].date()}")
            print(f"  Discount: {campaign['discount_pct']}%")
            print(f"  Expected lift: {campaign['expected_lift']:.1f}x")
    else:
        print("  No promotional campaigns scheduled for Customer_A")
    
    print("\n\n4. SUSTAINABILITY CONSIDERATIONS")
    print("-" * 80)
    print("  Recent sustainability events impacting demand:")
    for _, event in sustainability_df.tail(3).iterrows():
        print(f"\n  • {event['description']}")
        print(f"    Impact Score: {event['impact_score']:.2f}")
        print(f"    Demand Impact: {event['impact_on_demand']:+.1%}")
    
    print("\n\n5. SENTIMENT TRENDS")
    print("-" * 80)
    recent_sentiment = sentiment_df[sentiment_df['customer'] == 'Customer_A'].tail(3)
    if len(recent_sentiment) > 0:
        avg_sentiment = recent_sentiment['sentiment_score'].mean()
        avg_reviews = recent_sentiment['review_count'].mean()
        avg_mentions = recent_sentiment['social_mentions'].mean()
        
        print(f"  Average Sentiment Score: {avg_sentiment:.2f}/1.00")
        print(f"  Average Weekly Reviews: {avg_reviews:.0f}")
        print(f"  Average Social Mentions: {avg_mentions:.0f}")
    
    # Save outputs
    print("\n\n" + "="*80)
    print("SAVING OUTPUTS")
    print("="*80)
    
    # Save forecast results
    forecast_df.to_csv('forecast_output.csv', index=False)
    print("✓ Saved: forecast_output.csv")
    
    # Save model performance
    performance_df = pd.DataFrame(results)
    performance_df.to_csv('model_performance.csv', index=False)
    print("✓ Saved: model_performance.csv")
    
    # Save feature importance
    all_importance = []
    for key, imp_df in forecaster.feature_importance.items():
        imp_df['model'] = key
        all_importance.append(imp_df)
    
    importance_df = pd.concat(all_importance, ignore_index=True)
    importance_df.to_csv('feature_importance.csv', index=False)
    print("✓ Saved: feature_importance.csv")
    
    print("\n" + "="*80)
    print("SEGMENT 1 COMPLETE")
    print("="*80)
    print("\nDeliverables:")
    print("  ✓ Customer analysis (Customer_A detailed above)")
    print("  ✓ Python script (this file)")
    print("  ✓ Output DataFrame (forecast_output.csv)")
    print("\nKey Features:")
    print("  • Multi-source data integration (promotions, sustainability, sentiment)")
    print("  • Ensemble ML models (Random Forest + Gradient Boosting)")
    print("  • Time series features with lag and rolling statistics")
    print("  • 30-day demand forecasts with confidence levels")
    print("="*80)
    
    return forecast_df, performance_df, importance_df


if __name__ == "__main__":
    forecast_df, performance_df, importance_df = main()
