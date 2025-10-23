document.getElementById('predictionForm').addEventListener('submit', async function(e) {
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
});