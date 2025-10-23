from flask import Flask, render_template, request, jsonify
import numpy as np
import pandas as pd
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')


from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier, VotingClassifier
from sklearn.svm import SVC
from sklearn.metrics import (accuracy_score, precision_score, recall_score, 
                            f1_score, confusion_matrix, classification_report)


import xgboost as xgb
import lightgbm as lgb

app = Flask(__name__)


models = {}
scaler = None
le_weather = LabelEncoder()
le_road = LabelEncoder()
le_direction = LabelEncoder()

feature_names = ['vehicle_count', 'average_speed', 'hour', 'day_of_week', 
                 'month', 'weather_encoded', 'road_status_encoded', 'traffic_congestion']

directions = ['NB', 'SB', 'EB', 'WB', 'SE', 'NW', 'NE', 'SW']

def generate_traffic_data(n_samples=10000):
    """
    Generate synthetic traffic data similar to the paper's Kaggle dataset
    Features: vehicle_count, average_speed, hour, day_of_week, month, 
              weather, road_status, traffic_congestion
    Target: direction (route prediction)
    """
    np.random.seed(42)
    
    data = {
        'vehicle_count': np.random.randint(10, 500, n_samples),
        'average_speed': np.random.uniform(5, 80, n_samples),
        'hour': np.random.randint(0, 24, n_samples),
        'day_of_week': np.random.randint(0, 7, n_samples),
        'month': np.random.randint(1, 13, n_samples),
        'weather': np.random.choice(['Clear', 'Rain', 'Fog', 'Snow'], n_samples),
        'road_status': np.random.choice(['Good', 'Fair', 'Poor'], n_samples),
        'traffic_congestion': np.random.uniform(0, 100, n_samples),
        'direction': np.random.choice(directions, n_samples)
    }
    
    return pd.DataFrame(data)


def train_all_models():
    """
    Train all ML models:
    - Paper models: Decision Tree, Random Forest, SVM
    - Additional models: XGBoost, LightGBM, Voting Ensemble
    """
    global models, scaler, le_weather, le_road, le_direction
    
    print("\n" + "="*80)
    print("TRAINING ALL MODELS")
    print("="*80)
    
    # Generate dataset
    print("\n[1/7] Generating traffic dataset...")
    df = generate_traffic_data(10000)
    print(f"✓ Dataset created: {df.shape[0]} samples, {df.shape[1]} features")
    
    # Encode categorical variables
    print("\n[2/7] Encoding categorical variables...")
    df['weather_encoded'] = le_weather.fit_transform(df['weather'])
    df['road_status_encoded'] = le_road.fit_transform(df['road_status'])
    df['direction_encoded'] = le_direction.fit_transform(df['direction'])
    print("✓ Encoding complete")
    
    # Prepare features and target
    X = df[feature_names]
    y = df['direction_encoded']
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    print(f"✓ Train set: {X_train.shape[0]}, Test set: {X_test.shape[0]}")
    
    # Scale features (required for SVM)
    print("\n[3/7] Scaling features...")
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    print("✓ Feature scaling complete")
    
    # Train models
    print("\n[4/7] Training models from paper...")
    
    # 1. Decision Tree (from paper)
    print("  → Training Decision Tree...")
    models['decision_tree'] = DecisionTreeClassifier(
        random_state=42, 
        max_depth=10,
        min_samples_split=5
    )
    models['decision_tree'].fit(X_train, y_train)
    print("    ✓ Decision Tree trained")
    
    # 2. Random Forest (from paper)
    print("  → Training Random Forest...")
    models['random_forest'] = RandomForestClassifier(
        n_estimators=100, 
        random_state=42, 
        max_depth=10,
        n_jobs=-1
    )
    models['random_forest'].fit(X_train, y_train)
    print("    ✓ Random Forest trained")
    
    # 3. SVM (from paper)
    print("  → Training SVM...")
    models['svm'] = SVC(
        kernel='rbf', 
        random_state=42, 
        probability=True,
        C=1.0,
        gamma='scale'
    )
    models['svm'].fit(X_train_scaled, y_train)
    print("    ✓ SVM trained")
    
    print("\n[5/7] Training additional contribution models...")
    
    # 4. XGBoost (contribution)
    print("  → Training XGBoost...")
    models['xgboost'] = xgb.XGBClassifier(
        n_estimators=100, 
        random_state=42, 
        max_depth=6,
        learning_rate=0.1,
        eval_metric='mlogloss'
    )
    models['xgboost'].fit(X_train, y_train)
    print("    ✓ XGBoost trained")
    
    # 5. LightGBM (contribution)
    print("  → Training LightGBM...")
    models['lightgbm'] = lgb.LGBMClassifier(
        n_estimators=100, 
        random_state=42, 
        max_depth=6,
        learning_rate=0.1,
        verbose=-1
    )
    models['lightgbm'].fit(X_train, y_train)
    print("    ✓ LightGBM trained")
    
    # 6. Voting Ensemble (contribution)
    print("\n[6/7] Creating Voting Ensemble...")
    models['voting'] = VotingClassifier(
        estimators=[
            ('rf', models['random_forest']),
            ('xgb', models['xgboost']),
            ('lgb', models['lightgbm'])
        ],
        voting='soft'
    )
    models['voting'].fit(X_train, y_train)
    print("    ✓ Voting Ensemble created")
    
    # Evaluate all models
    print("\n[7/7] Evaluating models...")
    results = []
    
    for name, model in models.items():
        # Get predictions
        if name == 'svm':
            y_pred = model.predict(X_test_scaled)
        else:
            y_pred = model.predict(X_test)
        
        # Calculate metrics
        accuracy = accuracy_score(y_test, y_pred) * 100
        precision = precision_score(y_test, y_pred, average='weighted', zero_division=0) * 100
        recall = recall_score(y_test, y_pred, average='weighted', zero_division=0) * 100
        f1 = f1_score(y_test, y_pred, average='weighted', zero_division=0) * 100
        
        results.append({
            'model': name,
            'accuracy': accuracy,
            'precision': precision,
            'recall': recall,
            'f1_score': f1
        })
        
        print(f"  ✓ {name.replace('_', ' ').title()}: {accuracy:.2f}% accuracy")
    
    print("\n" + "="*80)
    print("ALL MODELS TRAINED SUCCESSFULLY")
    print("="*80)
    
    return results


@app.route('/')
def index():
    """Render main page"""
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    """
    Predict traffic route based on input parameters
    Returns: predicted route, probabilities, congestion level
    """
    try:
        data = request.json
        
        # Extract input features
        vehicle_count = float(data.get('vehicle_count', 100))
        average_speed = float(data.get('average_speed', 50))
        hour = int(data.get('hour', 12))
        day_of_week = int(data.get('day_of_week', 1))
        month = int(data.get('month', 1))
        weather = data.get('weather', 'Clear')
        road_status = data.get('road_status', 'Good')
        traffic_congestion = float(data.get('traffic_congestion', 50))
        selected_model = data.get('model', 'voting')
        
        # Encode categorical variables
        weather_encoded = le_weather.transform([weather])[0]
        road_status_encoded = le_road.transform([road_status])[0]
        
        # Create feature vector
        features = np.array([[
            vehicle_count, average_speed, hour, day_of_week,
            month, weather_encoded, road_status_encoded, traffic_congestion
        ]])
        
        # Scale features if using SVM
        if selected_model == 'svm':
            features = scaler.transform(features)
        
        # Get model and make prediction
        model = models.get(selected_model, models['voting'])
        prediction = model.predict(features)[0]
        predicted_direction = le_direction.inverse_transform([prediction])[0]
        
        # Get probabilities
        probabilities = {}
        if hasattr(model, 'predict_proba'):
            proba = model.predict_proba(features)[0]
            for i, direction in enumerate(directions):
                probabilities[direction] = float(proba[i] * 100)
        
        # Determine congestion level
        if traffic_congestion > 70:
            congestion_level = 'High'
        elif traffic_congestion > 40:
            congestion_level = 'Medium'
        else:
            congestion_level = 'Low'
        
        return jsonify({
            'success': True,
            'predicted_route': predicted_direction,
            'probabilities': probabilities,
            'model_used': selected_model,
            'congestion_level': congestion_level,
            'input_data': {
                'vehicle_count': vehicle_count,
                'average_speed': average_speed,
                'hour': hour,
                'weather': weather,
                'congestion': traffic_congestion
            }
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400

@app.route('/compare_models', methods=['POST'])
def compare_models():
    """
    Compare all models performance
    Returns: accuracy, precision, recall, F1-score for each model
    """
    try:
        # Generate test dataset
        df_test = generate_traffic_data(1000)
        df_test['weather_encoded'] = le_weather.transform(df_test['weather'])
        df_test['road_status_encoded'] = le_road.transform(df_test['road_status'])
        df_test['direction_encoded'] = le_direction.transform(df_test['direction'])
        
        X_test = df_test[feature_names]
        y_test = df_test['direction_encoded']
        X_test_scaled = scaler.transform(X_test)
        
        results = []
        
        # Evaluate each model
        for name, model in models.items():
            # Get predictions
            if name == 'svm':
                y_pred = model.predict(X_test_scaled)
            else:
                y_pred = model.predict(X_test)
            
            # Calculate metrics
            accuracy = accuracy_score(y_test, y_pred) * 100
            precision = precision_score(y_test, y_pred, average='weighted', zero_division=0) * 100
            recall = recall_score(y_test, y_pred, average='weighted', zero_division=0) * 100
            f1 = f1_score(y_test, y_pred, average='weighted', zero_division=0) * 100
            
            # Determine source (paper or contribution)
            if name in ['decision_tree', 'random_forest', 'svm']:
                source = 'Paper'
            else:
                source = 'Contribution'
            
            results.append({
                'model': name.replace('_', ' ').title(),
                'accuracy': round(accuracy, 2),
                'precision': round(precision, 2),
                'recall': round(recall, 2),
                'f1_score': round(f1, 2),
                'source': source
            })
        
        # Sort by accuracy (descending)
        results.sort(key=lambda x: x['accuracy'], reverse=True)
        
        return jsonify({
            'success': True,
            'results': results
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400

@app.route('/get_traffic_stats', methods=['GET'])
def get_traffic_stats():
    """
    Get traffic statistics for visualization
    Returns: hourly congestion, direction distribution, weather impact
    """
    try:
        df = generate_traffic_data(1000)
        
        stats = {
            'hourly_congestion': df.groupby('hour')['traffic_congestion'].mean().to_dict(),
            'direction_distribution': df['direction'].value_counts().to_dict(),
            'weather_impact': df.groupby('weather')['traffic_congestion'].mean().to_dict(),
            'avg_speed_by_hour': df.groupby('hour')['average_speed'].mean().to_dict(),
            'congestion_by_day': df.groupby('day_of_week')['traffic_congestion'].mean().to_dict()
        }
        
        return jsonify({
            'success': True,
            'stats': stats
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400

# ============================================================================
# MAIN EXECUTION
# ============================================================================
if __name__ == '__main__':
    print("\n" + "="*80)
    print("TRAFFIC ROUTE PREDICTION SYSTEM")
    print("Based on: Traffic Route Prediction using Machine Learning (IEEE ICICCS-2025)")
    print("="*80)
    
    # Train all models on startup
    training_results = train_all_models()
    
    # Print results table
    print("\n" + "="*80)
    print("MODEL PERFORMANCE COMPARISON")
    print("="*80)
    print(f"{'Model':<20} {'Accuracy':<12} {'Precision':<12} {'Recall':<12} {'F1-Score':<12}")
    print("-" * 80)
    
    for result in sorted(training_results, key=lambda x: x['accuracy'], reverse=True):
        print(f"{result['model'].replace('_', ' ').title():<20} "
              f"{result['accuracy']:<12.2f} "
              f"{result['precision']:<12.2f} "
              f"{result['recall']:<12.2f} "
              f"{result['f1_score']:<12.2f}")
    
    print("="*80)
    print("\n🚀 Starting Flask server...")
    print("📍 Access the application at: http://127.0.0.1:5000/")
    print("="*80 + "\n")
    
    # Run Flask app
    app.run(debug=True, port=5000, host='0.0.0.0')