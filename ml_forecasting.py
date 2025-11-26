# ml_traffic_forecasting_fixed.py
# STEP 8: ML-BASED TRAFFIC FORECASTING (UNDIRECTED + NO PAGERANK)
# ✅ FIXED: NaN handling, feature selection, unnamed columns

import pandas as pd
import numpy as np
from pathlib import Path
import pickle
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.metrics import mean_squared_error, r2_score, mean_absolute_error
import warnings
warnings.filterwarnings('ignore')

print("\n" + "="*70)
print("STEP 8: ML-BASED TRAFFIC FORECASTING (UNDIRECTED)")
print("Network Features: Degree, Betweenness, Closeness, Eigenvector")
print("="*70 + "\n")

# =========================================================================
# STEP 1: LOAD AND PREPARE DATA
# =========================================================================

print("[LOG] Loading centrality metrics and route data...")

try:
    # Load centrality metrics for all nodes
    centrality_df = pd.read_csv('data/processed_data/centrality_metrics.csv')
    print(f"✓ Loaded centrality metrics: {len(centrality_df)} airports")
    
    # Load routes (with actual passenger volume as labels)
    edges_df = pd.read_csv('data/processed_data/network_edges.csv')
    print(f"✓ Loaded routes data: {len(edges_df)} routes")
    
except Exception as e:
    print(f"ERROR: Could not load data: {str(e)}")
    print("Make sure you've run main.py first to generate network_edges.csv and centrality_metrics.csv")
    exit(1)

print("\nData Sample:")
print("\nCentrality metrics columns:", list(centrality_df.columns))
print("\nRoutes columns:", list(edges_df.columns))

# =========================================================================
# STEP 2: CLEAN CENTRALITY DATA
# =========================================================================

print("\n" + "-"*70)
print("STEP 2: DATA CLEANING AND FEATURE ENGINEERING")
print("-"*70)

print("\n[LOG] Cleaning centrality metrics...")

# ✅ FIX: Remove unnamed columns
centrality_df = centrality_df.loc[:, ~centrality_df.columns.str.contains('^Unnamed')]
print(f"✓ Removed unnamed columns. Columns now: {list(centrality_df.columns)}")

# ✅ FIX: Select only numeric centrality columns (exclude IDs and names)
valid_centrality_cols = [col for col in centrality_df.columns 
                         if col not in ['node_id', 'iata_code', 'airport_name']]

# Filter out pagerank
valid_centrality_cols = [col for col in valid_centrality_cols 
                        if 'pagerank' not in col.lower()]

print(f"[LOG] Valid centrality metrics: {valid_centrality_cols}")

# =========================================================================
# STEP 3: FEATURE ENGINEERING
# =========================================================================

print("\n[LOG] Creating feature matrix for ML...")

df = edges_df.copy()

# ✅ FIX: Handle undirected column names
if 'airport_1_id' in df.columns:
    df['source_id'] = df['airport_1_id']
    df['dest_id'] = df['airport_2_id']
elif 'source_airport_id' not in df.columns:
    if 'source_id' not in df.columns:
        print("ERROR: Cannot find source/destination airport columns")
        exit(1)
else:
    df['source_id'] = df['source_airport_id']
    df['dest_id'] = df['destination_airport_id']

print(f"\nBase routes dataframe shape: {df.shape}")
print(f"Using source_id/dest_id for merging")

# Merge centrality metrics for SOURCE airport
print("\n[LOG] Merging centrality features for SOURCE airports...")
source_centrality = centrality_df[['node_id'] + valid_centrality_cols].copy()
source_centrality.columns = ['source_id'] + [f'source_{col}' for col in valid_centrality_cols]

df = df.merge(source_centrality, on='source_id', how='left')
print(f"✓ Source features merged")

# Merge centrality metrics for DESTINATION airport
print("[LOG] Merging centrality features for DESTINATION airports...")
dest_centrality = centrality_df[['node_id'] + valid_centrality_cols].copy()
dest_centrality.columns = ['dest_id'] + [f'dest_{col}' for col in valid_centrality_cols]

df = df.merge(dest_centrality, on='dest_id', how='left')
print(f"✓ Destination features merged")

print(f"\n✓ After merging centrality features: {df.shape[1]} columns")

# =========================================================================
# STEP 4: CREATE ENGINEERED FEATURES
# =========================================================================

print("\n[LOG] Creating engineered features...")

engineered_features = []

# Create pairwise interactions for centrality metrics only
for metric in valid_centrality_cols:
    src_col = f'source_{metric}'
    dst_col = f'dest_{metric}'
    
    if src_col in df.columns and dst_col in df.columns:
        df[f'{metric}_product'] = df[src_col] * df[dst_col]
        df[f'{metric}_sum'] = df[src_col] + df[dst_col]
        df[f'{metric}_diff'] = np.abs(df[src_col] - df[dst_col])
        
        engineered_features.extend([f'{metric}_product', f'{metric}_sum', f'{metric}_diff'])

print(f"✓ Created {len(engineered_features)} engineered features")
print(f"✓ Total features now: {df.shape[1]}")

# =========================================================================
# STEP 5: DATA CLEANING - HANDLE NaNs
# =========================================================================

print("\n" + "-"*70)
print("STEP 3: COMPREHENSIVE NaN HANDLING")
print("-"*70)

print(f"\n[LOG] Initial shape: {df.shape}")

# ✅ FIX: Check for NaN values
nan_counts = df.isnull().sum()
if nan_counts.sum() > 0:
    print(f"\n[LOG] NaN values detected:")
    for col, count in nan_counts[nan_counts > 0].items():
        print(f"  {col}: {count} NaN values")
    
    # ✅ FIX: Drop rows with ANY NaN values (safest approach)
    print(f"\n[LOG] Dropping rows with ANY NaN values...")
    initial_len = len(df)
    df = df.dropna()
    removed = initial_len - len(df)
    print(f"  Removed {removed} rows with NaN")
    print(f"  Final shape: {df.shape}")
else:
    print("✓ No NaN values")

# Remove duplicates
print(f"\n[LOG] Checking for duplicate routes...")
initial_len = len(df)
df = df.drop_duplicates(subset=['source_id', 'dest_id'])
removed = initial_len - len(df)
if removed > 0:
    print(f"✓ Removed {removed} duplicate routes")
else:
    print("✓ No duplicates found")

print(f"\nFinal dataset for ML: {df.shape[0]} routes × {df.shape[1]} columns")

# =========================================================================
# STEP 6: SELECT FEATURES AND TARGET
# =========================================================================

print("\n" + "-"*70)
print("STEP 4: FEATURE SELECTION")
print("-"*70)

# ✅ FIX: Select only numeric centrality features (not IDs)
feature_cols = []

# Add source centrality features
source_features = [col for col in df.columns if col.startswith('source_') 
                  and col not in ['source_id', 'source_airport_id', 'source_iata']]
feature_cols.extend(source_features)

# Add dest centrality features
dest_features = [col for col in df.columns if col.startswith('dest_') 
                and col not in ['dest_id', 'dest_airport_id', 'dest_iata']]
feature_cols.extend(dest_features)

# Add engineered features
feature_cols.extend(engineered_features)

# ✅ FIX: Validate all features exist and are numeric
final_features = []
for col in feature_cols:
    if col in df.columns:
        try:
            # Try to convert to numeric
            df[col] = pd.to_numeric(df[col], errors='coerce')
            # Check if has any valid values
            if df[col].notna().sum() > 0:
                final_features.append(col)
        except:
            pass

feature_cols = final_features

# Target variable
target_col = 'passenger_volume'

print(f"\n[LOG] Selected {len(feature_cols)} VALID numeric features for ML:")
print(f"  Source features: {len(source_features)}")
print(f"  Dest features: {len(dest_features)}")
print(f"  Engineered features: {len(engineered_features)}")

print(f"\nFeature list:")
for i, col in enumerate(feature_cols, 1):
    print(f"  {i:2d}. {col}")

print(f"\n[LOG] Target variable: {target_col}")
print(f"Target statistics:")
print(f"  - Mean: {df[target_col].mean():,.2f} passengers")
print(f"  - Median: {df[target_col].median():,.2f} passengers")
print(f"  - Std Dev: {df[target_col].std():,.2f}")
print(f"  - Min: {df[target_col].min():,.2f} passengers")
print(f"  - Max: {df[target_col].max():,.2f} passengers")

# =========================================================================
# STEP 7: PREPARE TRAINING AND TEST SETS
# =========================================================================

print("\n" + "-"*70)
print("STEP 5: TRAIN-TEST SPLIT")
print("-"*70)

X = df[feature_cols].copy()
y = df[target_col].copy()

# ✅ FIX: Ensure no NaN in X or y
print(f"\n[LOG] Final NaN check before train-test split...")
X_nan = X.isnull().sum().sum()
y_nan = y.isnull().sum()
print(f"  NaN in X: {X_nan}, NaN in y: {y_nan}")

if X_nan > 0 or y_nan > 0:
    print(f"  Dropping remaining NaN rows...")
    mask = ~(X.isnull().any(axis=1) | y.isnull())
    X = X[mask]
    y = y[mask]
    print(f"  Final shape: X={X.shape}, y={y.shape}")

# Split data: 80% train, 20% test
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

print(f"\n[LOG] Data split:")
print(f"  Training set: {len(X_train)} routes ({len(X_train)/len(X)*100:.1f}%)")
print(f"  Test set:     {len(X_test)} routes ({len(X_test)/len(X)*100:.1f}%)")

# Standardize features
print(f"\n[LOG] Standardizing features...")
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)
print("✓ Features standardized")

# =========================================================================
# STEP 8: TRAIN MULTIPLE MODELS
# =========================================================================

print("\n" + "-"*70)
print("STEP 6: TRAINING ML MODELS")
print("-"*70)

models = {}
results = {}

# ---- Model 1: Linear Regression ----
print("\n[LOG] Training Linear Regression...")
try:
    lr_model = LinearRegression()
    lr_model.fit(X_train_scaled, y_train)
    y_pred_lr = lr_model.predict(X_test_scaled)
    mse_lr = mean_squared_error(y_test, y_pred_lr)
    rmse_lr = np.sqrt(mse_lr)
    r2_lr = r2_score(y_test, y_pred_lr)
    mae_lr = mean_absolute_error(y_test, y_pred_lr)
    
    models['Linear Regression'] = lr_model
    results['Linear Regression'] = {
        'RMSE': rmse_lr,
        'R2': r2_lr,
        'MAE': mae_lr,
        'predictions': y_pred_lr
    }
    
    print(f"✓ Linear Regression - RMSE: {rmse_lr:,.2f}, R²: {r2_lr:.4f}, MAE: {mae_lr:,.2f}")
except Exception as e:
    print(f"✗ Linear Regression failed: {str(e)}")

# ---- Model 2: Random Forest ----
print("\n[LOG] Training Random Forest Regressor...")
try:
    rf_model = RandomForestRegressor(n_estimators=100, max_depth=15, random_state=42, n_jobs=-1)
    rf_model.fit(X_train, y_train)
    y_pred_rf = rf_model.predict(X_test)
    mse_rf = mean_squared_error(y_test, y_pred_rf)
    rmse_rf = np.sqrt(mse_rf)
    r2_rf = r2_score(y_test, y_pred_rf)
    mae_rf = mean_absolute_error(y_test, y_pred_rf)
    
    models['Random Forest'] = rf_model
    results['Random Forest'] = {
        'RMSE': rmse_rf,
        'R2': r2_rf,
        'MAE': mae_rf,
        'predictions': y_pred_rf
    }
    
    print(f"✓ Random Forest - RMSE: {rmse_rf:,.2f}, R²: {r2_rf:.4f}, MAE: {mae_rf:,.2f}")
except Exception as e:
    print(f"✗ Random Forest failed: {str(e)}")

# ---- Model 3: Gradient Boosting ----
print("\n[LOG] Training Gradient Boosting Regressor...")
try:
    gb_model = GradientBoostingRegressor(n_estimators=100, max_depth=5, learning_rate=0.1, random_state=42)
    gb_model.fit(X_train, y_train)
    y_pred_gb = gb_model.predict(X_test)
    mse_gb = mean_squared_error(y_test, y_pred_gb)
    rmse_gb = np.sqrt(mse_gb)
    r2_gb = r2_score(y_test, y_pred_gb)
    mae_gb = mean_absolute_error(y_test, y_pred_gb)
    
    models['Gradient Boosting'] = gb_model
    results['Gradient Boosting'] = {
        'RMSE': rmse_gb,
        'R2': r2_gb,
        'MAE': mae_gb,
        'predictions': y_pred_gb
    }
    
    print(f"✓ Gradient Boosting - RMSE: {rmse_gb:,.2f}, R²: {r2_gb:.4f}, MAE: {mae_gb:,.2f}")
except Exception as e:
    print(f"✗ Gradient Boosting failed: {str(e)}")

# =========================================================================
# STEP 9: MODEL COMPARISON
# =========================================================================

print("\n" + "-"*70)
print("STEP 7: MODEL COMPARISON")
print("-"*70)

if len(results) == 0:
    print("\n✗ ERROR: No models trained successfully!")
    exit(1)

comparison_df = pd.DataFrame(results).T
comparison_df = comparison_df[['RMSE', 'MAE', 'R2']].sort_values('R2', ascending=False)

print("\n[LOG] Model Performance Comparison:")
print("="*60)
print(comparison_df.to_string())
print("="*60)

best_model_name = comparison_df['R2'].idxmax()
best_model = models[best_model_name]
print(f"\n✓ Best performing model: {best_model_name}")
print(f"  R² Score: {comparison_df.loc[best_model_name, 'R2']:.4f}")
print(f"  RMSE: {comparison_df.loc[best_model_name, 'RMSE']:,.2f} passengers")

# =========================================================================
# STEP 10: FEATURE IMPORTANCE ANALYSIS
# =========================================================================

print("\n" + "-"*70)
print("STEP 8: FEATURE IMPORTANCE ANALYSIS")
print("-"*70)

if hasattr(best_model, 'feature_importances_'):
    print(f"\n[LOG] Feature importances from {best_model_name}:")
    
    feature_importance = pd.DataFrame({
        'feature': feature_cols,
        'importance': best_model.feature_importances_
    }).sort_values('importance', ascending=False)
    
    print("\nTop 15 Most Important Features:")
    print("="*60)
    for idx, row in feature_importance.head(15).iterrows():
        print(f"  {row['feature']:35s} {row['importance']:.4f}")
    print("="*60)
    
    Path('data/results').mkdir(parents=True, exist_ok=True)
    feature_importance.to_csv('data/results/feature_importance.csv', index=False)
    print(f"\n✓ Feature importance saved to data/results/feature_importance.csv")

elif hasattr(best_model, 'coef_'):
    print(f"\n[LOG] Feature coefficients from {best_model_name}:")
    
    feature_importance = pd.DataFrame({
        'feature': feature_cols,
        'coefficient': best_model.coef_
    }).sort_values('coefficient', key=abs, ascending=False)
    
    print("\nTop 15 Most Important Features (by abs coefficient):")
    print("="*60)
    for idx, row in feature_importance.head(15).iterrows():
        print(f"  {row['feature']:35s} {row['coefficient']:+.6f}")
    print("="*60)
    
    Path('data/results').mkdir(parents=True, exist_ok=True)
    feature_importance.to_csv('data/results/feature_importance.csv', index=False)
    print(f"\n✓ Feature importance saved to data/results/feature_importance.csv")

# =========================================================================
# STEP 11: PREDICTIONS AND RESIDUAL ANALYSIS
# =========================================================================

print("\n" + "-"*70)
print("STEP 9: PREDICTION ANALYSIS")
print("-"*70)

y_pred_best = results[best_model_name]['predictions']

prediction_results = pd.DataFrame({
    'actual_volume': y_test.values,
    'predicted_volume': y_pred_best,
    'error': y_test.values - y_pred_best,
    'error_percent': ((y_test.values - y_pred_best) / y_test.values * 100).round(2),
    'abs_error': np.abs(y_test.values - y_pred_best)
})

prediction_results = prediction_results.sort_values('abs_error', ascending=False)

print(f"\n[LOG] Prediction Errors (on test set):")
print(f"  Mean Absolute Error: {prediction_results['abs_error'].mean():,.2f} passengers")
print(f"  Median Absolute Error: {prediction_results['abs_error'].median():,.2f} passengers")
print(f"  Max Absolute Error: {prediction_results['abs_error'].max():,.2f} passengers")
print(f"  Mean Error %: {prediction_results['error_percent'].mean():.2f}%")

print(f"\n[LOG] Worst Predictions (hardest routes to predict):")
print("="*80)
print(prediction_results.head(10).to_string(index=False))
print("="*80)

Path('data/results').mkdir(parents=True, exist_ok=True)
prediction_results.to_csv('data/results/ml_predictions.csv', index=False)
print(f"\n✓ Predictions saved to data/results/ml_predictions.csv")

# =========================================================================
# STEP 12: MODEL PERSISTENCE
# =========================================================================

print("\n" + "-"*70)
print("STEP 10: SAVING MODELS")
print("-"*70)

Path('data/results').mkdir(parents=True, exist_ok=True)

model_path = f'data/results/traffic_forecast_model_{best_model_name.lower().replace(" ", "_")}.pkl'
with open(model_path, 'wb') as f:
    pickle.dump(best_model, f)

scaler_path = 'data/results/feature_scaler.pkl'
with open(scaler_path, 'wb') as f:
    pickle.dump(scaler, f)

feature_path = 'data/results/model_features.pkl'
with open(feature_path, 'wb') as f:
    pickle.dump(feature_cols, f)

print(f"\n✓ Best model saved: {model_path}")
print(f"✓ Scaler saved: {scaler_path}")
print(f"✓ Feature list saved: {feature_path}")

# =========================================================================
# STEP 13: SUMMARY
# =========================================================================

print("\n" + "="*70)
print("ML FORECASTING SUMMARY (UNDIRECTED)")
print("="*70)

print(f"\n✓ Best Model: {best_model_name}")
print(f"  - R² Score (explains {comparison_df.loc[best_model_name, 'R2']*100:.1f}% of variance)")
print(f"  - RMSE: {comparison_df.loc[best_model_name, 'RMSE']:,.2f} passengers")
print(f"  - MAE: {comparison_df.loc[best_model_name, 'MAE']:,.2f} passengers")

print(f"\n✓ Network Features Used (NO PAGERANK):")
print(f"  - {len(source_features)} source centrality metrics")
print(f"  - {len(dest_features)} destination centrality metrics")
print(f"  - {len(engineered_features)} engineered features (products, sums, differences)")

print(f"\n✓ Model Applications:")
print(f"  1. Forecast traffic on new/modified routes")
print(f"  2. Identify under/over-utilized route segments")
print(f"  3. Plan capacity and resource allocation")
print(f"  4. Detect anomalies in traffic patterns")

print(f"\n✓ Output Files Generated:")
print(f"  - data/results/feature_importance.csv")
print(f"  - data/results/ml_predictions.csv")
print(f"  - data/results/traffic_forecast_model_*.pkl")

print("\n" + "="*70)
print("✓ ML FORECASTING COMPLETE")
print("="*70 + "\n")