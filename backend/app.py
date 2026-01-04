from flask import Flask, request, jsonify
from flask_cors import CORS
import pandas as pd
import joblib
import os
import numpy as np
from body_analysis import BodyAnalyzer

app = Flask(__name__)
CORS(app)

# Initialize Body Analyzer
body_analyzer = BodyAnalyzer()

# Load Model Assets
MODEL_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'model_assets.pkl')
try:
    assets = joblib.load(MODEL_PATH)
    model = assets['model']
    encoders = assets['encoders']
    feature_names = assets['feature_names']
    print("Model assets loaded successfully.")
    print("Features expected:", feature_names)
except Exception as e:
    print(f"Error loading model: {e}")
    model = None

@app.route('/predict', methods=['POST'])
def predict():
    if not model:
        return jsonify({'error': 'Model not loaded'}), 500

    data = request.json
    print(f"Received data: {data}")

    try:
        # Prepare input dataframe
        input_data = {}
        
        # Mapping frontend fields to model features
        # Frontend might send: age, gender, height, weight, etc.
        # Model expects: Gender, Age, Height, Weight, family_history, FAVC, FCVC, NCP, CAEC, SMOKE, CH2O, SCC, FAF, TUE, CALC, MTRANS
        
        # 1. Numerical Fields (Direct mapping)
        input_data['Age'] = float(data.get('age', 0))
        input_data['Height'] = float(data.get('height', 0))
        input_data['Weight'] = float(data.get('weight', 0))
        input_data['FCVC'] = float(data.get('fcvc', 2.0)) # Vegetable consumption (1-3)
        input_data['NCP'] = float(data.get('ncp', 3.0))   # Main meals (1-4)
        input_data['CH2O'] = float(data.get('ch2o', 2.0)) # Water (1-3)
        input_data['FAF'] = float(data.get('faf', 1.0))   # Physical activity (0-3)
        input_data['TUE'] = float(data.get('tue', 1.0))   # Technology use (0-2)

        # 2. Categorical Fields (Need Encoding)
        # We need to ensure the incoming string matches what the encoder expects.
        # It's safer to map common UI strings to the specific dataset strings.
        
        # Gender: 'Male', 'Female'
        gender_val = data.get('gender', 'Male')
        input_data['Gender'] = encoders['Gender'].transform([gender_val])[0]
        
        # family_history: 'yes', 'no'
        fam_val = 'yes' if data.get('family_history', False) else 'no'
        input_data['family_history'] = encoders['family_history'].transform([fam_val])[0]

        # FAVC (High Caloric): 'yes', 'no'
        favc_val = 'yes' if data.get('favc', False) else 'no'
        input_data['FAVC'] = encoders['FAVC'].transform([favc_val])[0]

        # CAEC (Food between meals): 'no', 'Sometimes', 'Frequently', 'Always'
        caec_val = data.get('caec', 'Sometimes')
        input_data['CAEC'] = encoders['CAEC'].transform([caec_val])[0]

        # SMOKE: 'yes', 'no'
        smoke_val = 'yes' if data.get('smoke', False) else 'no'
        input_data['SMOKE'] = encoders['SMOKE'].transform([smoke_val])[0]

        # SCC (Calorie Monitoring): 'yes', 'no'
        scc_val = 'yes' if data.get('scc', False) else 'no'
        input_data['SCC'] = encoders['SCC'].transform([scc_val])[0]

        # CALC (Alcohol): 'no', 'Sometimes', 'Frequently', 'Always'
        calc_val = data.get('calc', 'Sometimes')
        input_data['CALC'] = encoders['CALC'].transform([calc_val])[0]

        # MTRANS (Transport): 'Automobile', 'Motorbike', 'Bike', 'Public_Transportation', 'Walking'
        mtrans_val = data.get('mtrans', 'Public_Transportation')
        input_data['MTRANS'] = encoders['MTRANS'].transform([mtrans_val])[0]

        # Create DataFrame in correct order
        df = pd.DataFrame([input_data])
        df = df[feature_names] # Ensure column order matches training

        # Predict
        prediction_idx = model.predict(df)[0]
        prediction_label = encoders['Obesity'].inverse_transform([prediction_idx])[0]
        
        # User requested nice display, let's format the label a bit
        formatted_label = prediction_label.replace('_', ' ')

        return jsonify({
            'prediction': formatted_label,
            'raw_prediction': prediction_label
        })

    except Exception as e:
        print(f"Prediction error: {e}")
        return jsonify({'error': str(e)}), 400

@app.route('/analyze_body_fat', methods=['POST'])
def analyze_body_fat():
    try:
        if 'image' not in request.files:
            return jsonify({'error': 'No image uploaded'}), 400
        
        file = request.files['image']
        image_bytes = file.read()
        
        result = body_analyzer.analyze_image(image_bytes)
        
        if result['success']:
            return jsonify(result)
        else:
            return jsonify({'error': result['message']}), 400
            
    except Exception as e:
        print(f"Analysis error: {e}")
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)
