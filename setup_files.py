import os

# Get current directory
project_dir = r"C:\Users\pavani\OneDrive\Desktop\pavani project"
os.chdir(project_dir)

# Create folders
os.makedirs('templates', exist_ok=True)
os.makedirs('static', exist_ok=True)

print("✓ Created folders: templates/ and static/")

# Create index.html
html_content = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Traffic Prediction</title>
    <link rel="stylesheet" href="{{ url_for('static', filename='style.css') }}">
</head>
<body>
    <div class="page-container">
        <header class="page-header">
            <h1 class="page-title">TRAFFIC PREDICTION</h1>
        </header>
        <div class="content-wrapper">
            <div class="main-card">
                <form id="predictionForm">
                    <div class="form-row">
                        <div class="form-field">
                            <label class="field-label">VEHICLE COUNT</label>
                            <input type="number" id="vehicle_count" class="field-input" value="150" min="10" max="500">
                        </div>
                        <div class="form-field">
                            <label class="field-label">AVERAGE SPEED (KM/H)</label>
                            <input type="number" id="average_speed" class="field-input" value="45" min="5" max="120">
                        </div>
                        <div class="form-field">
                            <label class="field-label">HOUR</label>
                            <input type="number" id="hour" class="field-input" value="12" min="0" max="23">
                        </div>
                    </div>
                    <div class="form-row">
                        <div class="form-field">
                            <label class="field-label">DAY OF WEEK</label>
                            <select id="day_of_week" class="field-select">
                                <option value="1" selected>Monday</option>
                                <option value="2">Tuesday</option>
                                <option value="3">Wednesday</option>
                                <option value="4">Thursday</option>
                                <option value="5">Friday</option>
                                <option value="6">Saturday</option>
                                <option value="0">Sunday</option>
                            </select>
                        </div>
                        <div class="form-field">
                            <label class="field-label">MONTH</label>
                            <select id="month" class="field-select">
                                <option value="1" selected>January</option>
                                <option value="2">February</option>
                                <option value="3">March</option>
                                <option value="4">April</option>
                                <option value="5">May</option>
                                <option value="6">June</option>
                                <option value="7">July</option>
                                <option value="8">August</option>
                                <option value="9">September</option>
                                <option value="10">October</option>
                                <option value="11">November</option>
                                <option value="12">December</option>
                            </select>
                        </div>
                        <div class="form-field">
                            <label class="field-label">WEATHER</label>
                            <select id="weather" class="field-select">
                                <option value="Clear" selected>Clear</option>
                                <option value="Rain">Rain</option>
                                <option value="Fog">Fog</option>
                                <option value="Snow">Snow</option>
                            </select>
                        </div>
                    </div>
                    <div class="form-row">
                        <div class="form-field">
                            <label class="field-label">ROAD STATUS</label>
                            <select id="road_status" class="field-select">
                                <option value="Good" selected>Good</option>
                                <option value="Fair">Fair</option>
                                <option value="Poor">Poor</option>
                            </select>
                        </div>
                        <div class="form-field">
                            <label class="field-label">TRAFFIC CONGESTION</label>
                            <input type="number" id="traffic_congestion" class="field-input" value="50" min="0" max="100">
                        </div>
                        <div class="form-field"></div>
                    </div>
                    <button type="submit" class="submit-btn">PREDICT TRAFFIC</button>
                </form>
            </div>
            <div id="results-section" class="results-section" style="display: none;">
                <div class="results-card">
                    <h2 class="results-title">PREDICTION RESULTS</h2>
                    <div class="result-item">
                        <span class="result-label">Predicted Route:</span>
                        <span id="predicted_route" class="result-value">--</span>
                    </div>
                    <div class="result-item">
                        <span class="result-label">Model Used:</span>
                        <span id="model_used" class="result-value">Voting Ensemble</span>
                    </div>
                </div>
            </div>
        </div>
        <div id="loading-overlay" class="loading-overlay" style="display: none;">
            <div class="loading-spinner"></div>
            <p class="loading-text">Analyzing...</p>
        </div>
    </div>
    <script src="{{ url_for('static', filename='script.js') }}"></script>
</body>
</html>'''

with open('templates/index.html', 'w', encoding='utf-8') as f:
    f.write(html_content)

print("✓ Created templates/index.html")

# Create style.css
css_content = '''* { margin: 0; padding: 0; box-sizing: border-box; }
body { font-family: Arial, sans-serif; background: linear-gradient(135deg, #6B73FF 0%, #8B5CF6 100%); min-height: 100vh; }
.page-header { background: white; padding: 30px; text-align: center; }
.page-title { font-size: 2.5rem; font-weight: 700; color: #2D3748; letter-spacing: 2px; }
.content-wrapper { padding: 40px 20px; max-width: 1400px; margin: 0 auto; }
.main-card { background: white; border-radius: 24px; padding: 40px; box-shadow: 0 10px 40px rgba(0,0,0,0.15); margin-bottom: 30px; }
.form-row { display: grid; grid-template-columns: repeat(3, 1fr); gap: 25px; margin-bottom: 25px; }
.form-field { display: flex; flex-direction: column; }
.field-label { font-size: 0.75rem; font-weight: 700; color: #4A5568; text-transform: uppercase; margin-bottom: 8px; }
.field-input, .field-select { width: 100%; padding: 14px 18px; border: 2px solid #E2E8F0; border-radius: 12px; font-size: 1rem; background: #F7FAFC; }
.field-input:focus, .field-select:focus { outline: none; border-color: #6B73FF; background: white; }
.submit-btn { width: 100%; padding: 18px; background: linear-gradient(135deg, #6B73FF 0%, #8B5CF6 100%); color: white; border: none; border-radius: 12px; font-size: 1rem; font-weight: 700; cursor: pointer; margin-top: 10px; }
.submit-btn:hover { transform: translateY(-2px); box-shadow: 0 10px 30px rgba(107, 115, 255, 0.4); }
.results-card { background: white; border-radius: 24px; padding: 40px; box-shadow: 0 10px 40px rgba(0,0,0,0.15); }
.results-title { font-size: 1.8rem; font-weight: 700; color: #2D3748; margin-bottom: 30px; text-align: center; }
.result-item { display: flex; justify-content: space-between; padding: 20px; background: #F7FAFC; border-radius: 12px; margin-bottom: 15px; }
.result-label { font-weight: 600; color: #4A5568; }
.result-value { font-weight: 700; color: #6B73FF; font-size: 1.2rem; }
.loading-overlay { position: fixed; top: 0; left: 0; width: 100%; height: 100%; background: rgba(0, 0, 0, 0.7); display: flex; flex-direction: column; justify-content: center; align-items: center; z-index: 9999; }
.loading-spinner { width: 60px; height: 60px; border: 5px solid rgba(255, 255, 255, 0.3); border-top: 5px solid white; border-radius: 50%; animation: spin 1s linear infinite; }
.loading-text { color: white; font-size: 1.2rem; margin-top: 20px; }
@keyframes spin { 0% { transform: rotate(0deg); } 100% { transform: rotate(360deg); } }
@media (max-width: 768px) { .form-row { grid-template-columns: 1fr; } }'''

with open('static/style.css', 'w', encoding='utf-8') as f:
    f.write(css_content)

print("✓ Created static/style.css")

# Create script.js
js_content = '''document.getElementById('predictionForm').addEventListener('submit', async function(e) {
    e.preventDefault();
    document.getElementById('loading-overlay').style.display = 'flex';
    
    const formData = {
        vehicle_count: document.getElementById('vehicle_count').value,
        average_speed: document.getElementById('average_speed').value,
        hour: document.getElementById('hour').value,
        day_of_week: document.getElementById('day_of_week').value,
        month: document.getElementById('month').value,
        weather: document.getElementById('weather').value,
        road_status: document.getElementById('road_status').value,
        traffic_congestion: document.getElementById('traffic_congestion').value,
        model: 'voting'
    };
    
    try {
        const response = await fetch('/predict', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify(formData)
        });
        const data = await response.json();
        document.getElementById('loading-overlay').style.display = 'none';
        
        if (data.success) {
            document.getElementById('results-section').style.display = 'block';
            document.getElementById('predicted_route').textContent = data.predicted_route;
            document.getElementById('results-section').scrollIntoView({ behavior: 'smooth' });
        } else {
            alert('Error: ' + data.error);
        }
    } catch (error) {
        document.getElementById('loading-overlay').style.display = 'none';
        alert('Failed to connect: ' + error.message);
    }
});'''

with open('static/script.js', 'w', encoding='utf-8') as f:
    f.write(js_content)

print("✓ Created static/script.js")

print("\n" + "="*60)
print("✅ ALL FILES CREATED SUCCESSFULLY!")
print("="*60)
print("\nNow run: python app.py")
print("Then open: http://127.0.0.1:5000/")