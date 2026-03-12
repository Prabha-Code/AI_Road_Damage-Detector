"""
RoadGuard AI Advanced - Enhanced React Dashboard
This is the advanced frontend with map integration and real-time analytics
"""

import os

# File: frontend/advanced-dashboard.html
ADVANCED_DASHBOARD_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>RoadGuard AI - Advanced Dashboard</title>
    <link rel="stylesheet" href="advanced-style.css">
    <!-- Leaflet for maps -->
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.css" />
    <!-- Chart.js for analytics -->
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
</head>
<body>
    <div class="dashboard">
        <!-- Sidebar Navigation -->
        <aside class="sidebar">
            <div class="logo">
                <h2>🚧 RoadGuard AI</h2>
                <p>Advanced Dashboard v2.0</p>
            </div>
            <nav class="nav-menu">
                <a href="#overview" class="nav-item active">📊 Overview</a>
                <a href="#map" class="nav-item">🗺️ Map View</a>
                <a href="#upload" class="nav-item">📤 Upload</a>
                <a href="#analytics" class="nav-item">📈 Analytics</a>
                <a href="#reports" class="nav-item">📋 Reports</a>
                <a href="#settings" class="nav-item">⚙️ Settings</a>
            </nav>
        </aside>

        <!-- Main Content -->
        <main class="main-content">
            <!-- Overview Section -->
            <section id="overview" class="content-section">
                <h1>Dashboard Overview</h1>
                <div class="stats-grid">
                    <div class="stat-card">
                        <h3>Total Scans</h3>
                        <p class="stat-value" id="totalScans">0</p>
                        <p class="stat-label">Today</p>
                    </div>
                    <div class="stat-card critical">
                        <h3>Critical Issues</h3>
                        <p class="stat-value" id="criticalCount">0</p>
                        <p class="stat-label">Urgent</p>
                    </div>
                    <div class="stat-card warning">
                        <h3>Areas Covered</h3>
                        <p class="stat-value" id="areasCovered">0</p>
                        <p class="stat-label">km²</p>
                    </div>
                    <div class="stat-card">
                        <h3>Avg Confidence</h3>
                        <p class="stat-value" id="avgConfidence">0%</p>
                        <p class="stat-label">Model</p>
                    </div>
                </div>
            </section>

            <!-- Map Section -->
            <section id="map" class="content-section">
                <h2>Road Damage Map</h2>
                <div id="map-container" class="map-container"></div>
                <div class="map-legend">
                    <div class="legend-item">
                        <span class="legend-color" style="background: #10b981;"></span>
                        <span>Normal</span>
                    </div>
                    <div class="legend-item">
                        <span class="legend-color" style="background: #3b82f6;"></span>
                        <span>Minor</span>
                    </div>
                    <div class="legend-item">
                        <span class="legend-color" style="background: #f59e0b;"></span>
                        <span>Moderate</span>
                    </div>
                    <div class="legend-item">
                        <span class="legend-color" style="background: #ef4444;"></span>
                        <span>Critical</span>
                    </div>
                </div>
            </section>

            <!-- Upload Section -->
            <section id="upload" class="content-section">
                <h2>Analyze Images</h2>
                <div class="upload-area">
                    <input type="file" id="bulkUpload" multiple accept="image/*" style="display:none;">
                    <button class="btn-primary" onclick="document.getElementById('bulkUpload').click()">
                        Select Images
                    </button>
                </div>
                <div id="uploadProgress" class="upload-progress" style="display:none;"></div>
                <div id="uploadResults" class="upload-results"></div>
            </section>

            <!-- Analytics Section -->
            <section id="analytics" class="content-section">
                <h2>Analytics & Reports</h2>
                <div class="charts-grid">
                    <div class="chart-container">
                        <h3>Damage Distribution</h3>
                        <canvas id="damageChart"></canvas>
                    </div>
                    <div class="chart-container">
                        <h3>Severity Over Time</h3>
                        <canvas id="severityChart"></canvas>
                    </div>
                </div>
            </section>

            <!-- Reports Section -->
            <section id="reports" class="content-section">
                <h2>Recent Reports</h2>
                <div id="reportsList" class="reports-list"></div>
            </section>
        </main>
    </div>

    <script src="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.js"></script>
    <script src="advanced-app.js"></script>
</body>
</html>
"""

# File: frontend/advanced-app.js
ADVANCED_APP_JS = """
// RoadGuard AI Advanced Dashboard
// Real-time monitoring, mapping, and analytics

const API_BASE = "http://127.0.0.1:8000";
let map = null;
let scannedLocations = [];
let analysisHistory = [];

// Initialize dashboard
document.addEventListener("DOMContentLoaded", () => {
    initializeMap();
    setupNavigation();
    loadAnalyticsData();
    setupEventListeners();
});

function initializeMap() {
    map = L.map('map-container').setView([40.7128, -74.0060], 13);

    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '© OpenStreetMap contributors',
        maxZoom: 19
    }).addTo(map);

    addSampleMarkers();
}

function addSampleMarkers() {
    // Example markers (replace with real data)
    const locations = [
        { lat: 40.7128, lon: -74.0060, severity: 8, type: "Pothole" },
        { lat: 40.7505, lon: -73.9972, severity: 5, type: "Crack" },
        { lat: 40.7282, lon: -73.7949, severity: 9, type: "Severe Damage" }
    ];

    locations.forEach(loc => {
        const color = getSeverityColor(loc.severity);
        L.circleMarker([loc.lat, loc.lon], {
            radius: Math.sqrt(loc.severity) * 3,
            fillColor: color,
            color: '#000',
            weight: 1,
            opacity: 0.8,
            fillOpacity: 0.7
        }).bindPopup(`<b>${loc.type}</b><br>Severity: ${loc.severity}/10`)
         .addTo(map);
    });
}

function getSeverityColor(severity) {
    if (severity >= 9) return '#ef4444';  // Critical - Red
    if (severity >= 7) return '#f59e0b';  // Severe - Orange
    if (severity >= 5) return '#3b82f6';  // Moderate - Blue
    if (severity >= 2) return '#10b981';  // Minor - Green
    return '#94a3b8';                     // Normal - Gray
}

function setupNavigation() {
    document.querySelectorAll('.nav-item').forEach(item => {
        item.addEventListener('click', (e) => {
            e.preventDefault();
            const target = item.getAttribute('href');

            document.querySelectorAll('.content-section').forEach(s => s.style.display = 'none');
            document.querySelector(target).style.display = 'block';

            document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
            item.classList.add('active');

            if (target === '#map') {
                setTimeout(() => map.invalidateSize(), 100);
            }
        });
    });
}

function setupEventListeners() {
    document.getElementById('bulkUpload').addEventListener('change', handleBulkUpload);
}

async function handleBulkUpload(e) {
    const files = Array.from(e.target.files);
    const progressContainer = document.getElementById('uploadProgress');
    const resultsContainer = document.getElementById('uploadResults');

    progressContainer.style.display = 'block';
    resultsContainer.innerHTML = '';

    const results = [];

    for (let i = 0; i < files.length; i++) {
        const file = files[i];
        const progress = (i / files.length) * 100;
        progressContainer.innerHTML = `<div class="progress-bar"><div class="progress-fill" style="width: ${progress}%"></div></div><p>${i + 1}/${files.length} files processed</p>`;

        try {
            const formData = new FormData();
            formData.append('file', file);

            const response = await fetch(`${API_BASE}/analyze-road`, {
                method: 'POST',
                body: formData
            });

            if (response.ok) {
                const data = await response.json();
                results.push(data);
                analysisHistory.push(data);
            }
        } catch (error) {
            console.error('Upload error:', error);
        }
    }

    progressContainer.style.display = 'none';
    displayUploadResults(results);
    updateAnalytics();
}

function displayUploadResults(results) {
    const container = document.getElementById('uploadResults');
    container.innerHTML = results.map(r => `
        <div class="result-item ${r.analysis.severity_score >= 8 ? 'critical' : ''}">
            <h4>${r.analysis.damage_type}</h4>
            <p>Severity: ${r.analysis.severity_score}/10</p>
            <p>Confidence: ${(r.analysis.confidence * 100).toFixed(1)}%</p>
        </div>
    `).join('');
}

function loadAnalyticsData() {
    // This would load from API in production
    updateStatistics();
}

function updateStatistics() {
    document.getElementById('totalScans').textContent = analysisHistory.length;
    const criticalCount = analysisHistory.filter(
        a => a.analysis.severity_score >= 8
    ).length;
    document.getElementById('criticalCount').textContent = criticalCount;

    const avgConfidence = analysisHistory.length > 0
        ? (analysisHistory.reduce((sum, a) => sum + a.analysis.confidence, 0) / analysisHistory.length * 100).toFixed(1)
        : 0;
    document.getElementById('avgConfidence').textContent = avgConfidence + '%';
}

function updateAnalytics() {
    updateStatistics();

    // Update damage distribution chart
    const damageTypes = {};
    analysisHistory.forEach(a => {
        const type = a.analysis.damage_type;
        damageTypes[type] = (damageTypes[type] || 0) + 1;
    });

    updateDamageChart(damageTypes);
}

function updateDamageChart(damageTypes) {
    const ctx = document.getElementById('damageChart').getContext('2d');

    new Chart(ctx, {
        type: 'pie',
        data: {
            labels: Object.keys(damageTypes),
            datasets: [{
                data: Object.values(damageTypes),
                backgroundColor: [
                    '#10b981', '#f59e0b', '#ef4444', '#7c2d12'
                ]
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true
        }
    });
}
"""

print("Advanced Dashboard files created:")
print("- frontend/advanced-dashboard.html")
print("- frontend/advanced-app.js")
