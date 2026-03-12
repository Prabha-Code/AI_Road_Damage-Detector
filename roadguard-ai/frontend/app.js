// ============================================================================
// RoadGuard AI Frontend Application
// ============================================================================

const API_BASE_URL = "http://127.0.0.1:8000";
let selectedFile = null;
let analysisResult = null;
let map = null;
let markers = [];

// Color mapping for damage types
const DAMAGE_COLORS = {
    "Normal Road": "#10b981",
    "Crack": "#f59e0b",
    "Pothole": "#ef4444",
    "Severe Damage": "#7c2d12"
};

const PRIORITY_COLORS = {
    "CRITICAL": "#ef4444",
    "HIGH": "#f59e0b",
    "MEDIUM": "#3b82f6",
    "LOW": "#10b981"
};

// ============================================================================
// Initialization
// ============================================================================

document.addEventListener("DOMContentLoaded", function () {
    setupEventListeners();
    initializeMap();
    checkAPIStatus();
    loadIssues();
    loadHistory();
    loadAnalytics();
    setupNavigation();
});

function setupNavigation() {
    const navLinks = document.querySelectorAll('.nav-link');
    const sections = {
        'uploadSection': 'uploadSection',
        'batchSection': 'batchSection',
        'mapSection': 'mapSection',
        'analyticsSection': 'analyticsSection',
        'issuesSection': 'issuesSection',
        'historySection': 'historySection'
    };

    navLinks.forEach(link => {
        link.addEventListener('click', (e) => {
            e.preventDefault();
            const target = link.getAttribute('href').substring(1);
            showSection(target);
        });
    });
}

function showSection(sectionId) {
    const sections = ['uploadSection', 'batchSection', 'mapSection', 'analyticsSection', 'issuesSection', 'historySection', 'resultsSection', 'progressSection'];
    sections.forEach(id => {
        const element = document.getElementById(id);
        if (element) {
            element.style.display = id === sectionId ? 'block' : 'none';
        }
    });

    // Update active nav link
    document.querySelectorAll('.nav-link').forEach(link => {
        link.classList.remove('active');
        if (link.getAttribute('href') === `#${sectionId}`) {
            link.classList.add('active');
        }
    });
}

function loadAnalytics() {
    fetch(`${API_BASE_URL}/analytics`)
        .then(response => response.json())
        .then(data => {
            renderCharts(data);
        })
        .catch(error => {
            console.error("Failed to load analytics:", error);
        });
}

function renderCharts(data) {
    // Damage Types Chart
    const damageCtx = document.getElementById('damageChart').getContext('2d');
    new Chart(damageCtx, {
        type: 'pie',
        data: {
            labels: Object.keys(data.damage_types),
            datasets: [{
                data: Object.values(data.damage_types),
                backgroundColor: ['#10b981', '#f59e0b', '#ef4444', '#7c2d12']
            }]
        },
        options: {
            responsive: true,
            plugins: {
                title: {
                    display: true,
                    text: 'Damage Type Distribution'
                }
            }
        }
    });

    // Priority Chart
    const priorityCtx = document.getElementById('priorityChart').getContext('2d');
    new Chart(priorityCtx, {
        type: 'bar',
        data: {
            labels: Object.keys(data.priority_distribution),
            datasets: [{
                label: 'Count',
                data: Object.values(data.priority_distribution),
                backgroundColor: ['#ef4444', '#f59e0b', '#3b82f6', '#10b981']
            }]
        },
        options: {
            responsive: true,
            plugins: {
                title: {
                    display: true,
                    text: 'Priority Distribution'
                }
            }
        }
    });

    // Trend Chart
    const trendCtx = document.getElementById('trendChart').getContext('2d');
    new Chart(trendCtx, {
        type: 'line',
        data: {
            labels: data.monthly_trend.map(item => item.month),
            datasets: [{
                label: 'Analyses',
                data: data.monthly_trend.map(item => item.count),
                borderColor: '#2563eb',
                tension: 0.1
            }]
        },
        options: {
            responsive: true,
            plugins: {
                title: {
                    display: true,
                    text: 'Monthly Analysis Trend'
                }
            }
        }
    });
}

let batchFiles = [];

function setupEventListeners() {
    const dropZone = document.getElementById("dropZone");
    const imageInput = document.getElementById("imageInput");

    // Drag and drop for single
    dropZone.addEventListener("dragover", (e) => {
        e.preventDefault();
        dropZone.classList.add("drag-over");
    });

    dropZone.addEventListener("dragleave", () => {
        dropZone.classList.remove("drag-over");
    });

    dropZone.addEventListener("drop", (e) => {
        e.preventDefault();
        dropZone.classList.remove("drag-over");

        const files = e.dataTransfer.files;
        if (files.length > 0) {
            handleFileSelect(files[0]);
        }
    });

    // File input for single
    imageInput.addEventListener("change", (e) => {
        if (e.target.files.length > 0) {
            handleFileSelect(e.target.files[0]);
        }
    });

    // Batch upload
    const batchDropZone = document.getElementById("batchDropZone");
    const batchImageInput = document.getElementById("batchImageInput");

    batchDropZone.addEventListener("dragover", (e) => {
        e.preventDefault();
        batchDropZone.classList.add("drag-over");
    });

    batchDropZone.addEventListener("dragleave", () => {
        batchDropZone.classList.remove("drag-over");
    });

    batchDropZone.addEventListener("drop", (e) => {
        e.preventDefault();
        batchDropZone.classList.remove("drag-over");

        const files = Array.from(e.dataTransfer.files).filter(file => file.type.startsWith("image/"));
        if (files.length > 0) {
            handleBatchFileSelect(files);
        }
    });

    batchImageInput.addEventListener("change", (e) => {
        if (e.target.files.length > 0) {
            handleBatchFileSelect(Array.from(e.target.files));
        }
    });
}

function handleBatchFileSelect(files) {
    batchFiles = files;
    const batchDropZone = document.getElementById("batchDropZone");
    const batchAnalyzeBtn = document.getElementById("batchAnalyzeBtn");

    batchDropZone.innerHTML = `
        <svg class="upload-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <polyline points="20 6 9 17 4 12"></polyline>
        </svg>
        <p><strong>${files.length} files selected</strong></p>
        <p class="text-muted">${files.map(f => f.name).join(', ')}</p>
    `;

    batchAnalyzeBtn.disabled = false;
}

async function batchAnalyze() {
    if (batchFiles.length === 0) {
        showError("Please select files first");
        return;
    }

    const location = document.getElementById("batchLocationInput").value || "Unknown";

    document.getElementById("progressSection").style.display = "block";

    try {
        const formData = new FormData();
        batchFiles.forEach(file => formData.append("files", file));

        const response = await fetch(`${API_BASE_URL}/batch-analyze`, {
            method: "POST",
            body: formData
        });

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        const result = await response.json();
        displayBatchResults(result, location);

    } catch (error) {
        console.error("Batch analysis error:", error);
        showError("Failed to analyze batch. Please try again.");
    } finally {
        document.getElementById("progressSection").style.display = "none";
    }
}

function displayBatchResults(result, location) {
    const resultsSection = document.getElementById("resultsSection");
    const analysisResults = document.getElementById("analysisResults");

    analysisResults.innerHTML = `
        <h4>Batch Analysis Results</h4>
        <div class="alert alert-info">
            <strong>Total Images:</strong> ${result.total_images}<br>
            <strong>Location:</strong> ${location}<br>
            <strong>Timestamp:</strong> ${new Date(result.timestamp).toLocaleString()}
        </div>
        <div class="table-responsive">
            <table class="table table-striped">
                <thead>
                    <tr>
                        <th>Image</th>
                        <th>Status</th>
                        <th>Damage Type</th>
                        <th>Confidence</th>
                        <th>Priority</th>
                    </tr>
                </thead>
                <tbody>
                    ${result.results.map(r => `
                        <tr>
                            <td>${r.image_name}</td>
                            <td><span class="badge bg-${r.status === 'success' ? 'success' : 'danger'}">${r.status}</span></td>
                            <td>${r.status === 'success' ? r.analysis.damage_type : 'N/A'}</td>
                            <td>${r.status === 'success' ? (r.analysis.confidence * 100).toFixed(1) + '%' : 'N/A'}</td>
                            <td>${r.status === 'success' ? r.priority : 'N/A'}</td>
                        </tr>
                    `).join('')}
                </tbody>
            </table>
        </div>
    `;

    resultsSection.style.display = "block";
}

function initializeMap() {
    map = L.map('map').setView([51.505, -0.09], 13); // Default location

    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '© OpenStreetMap contributors'
    }).addTo(map);
}

// ============================================================================
// API Functions
// ============================================================================

async function checkAPIStatus() {
    try {
        const response = await fetch(`${API_BASE_URL}/health`);
        if (response.ok) {
            console.log("API is online");
        }
    } catch (error) {
        console.error("API offline:", error);
        showError("API is offline. Please check the backend.");
    }
}

async function analyzeImage() {
    if (!selectedFile) {
        showError("Please select an image first");
        return;
    }

    const location = document.getElementById("locationInput").value || "Unknown";

    // Show progress
    document.getElementById("progressSection").style.display = "block";
    document.getElementById("resultsSection").style.display = "none";

    try {
        const formData = new FormData();
        formData.append("file", selectedFile);

        const response = await fetch(`${API_BASE_URL}/analyze-road`, {
            method: "POST",
            body: formData
        });

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        const result = await response.json();
        analysisResult = result;

        displayResults(result, location);
        addToMap(result, location);
        addToIssues(result, location);
        addToHistory(result, location);

    } catch (error) {
        console.error("Analysis error:", error);
        showError("Failed to analyze image. Please try again.");
    } finally {
        document.getElementById("progressSection").style.display = "none";
    }
}

function displayResults(result, location) {
    const resultsSection = document.getElementById("resultsSection");
    const uploadedImage = document.getElementById("uploadedImage");
    const analysisResults = document.getElementById("analysisResults");

    // Display uploaded image
    const reader = new FileReader();
    reader.onload = function (e) {
        uploadedImage.src = e.target.result;
    };
    reader.readAsDataURL(selectedFile);

    // Display analysis results
    analysisResults.innerHTML = `
        <h4>Analysis Results</h4>
        <div class="alert alert-info">
            <strong>Location:</strong> ${location}<br>
            <strong>Total Damages Detected:</strong> ${result.analysis.total_damages}<br>
            <strong>Primary Damage:</strong> <span style="color: ${DAMAGE_COLORS[result.analysis.primary_damage.damage_type] || '#000'}">${result.analysis.primary_damage.damage_type}</span><br>
            <strong>Confidence:</strong> ${(result.analysis.primary_damage.confidence * 100).toFixed(1)}%<br>
            <strong>Severity Score:</strong> ${result.analysis.primary_damage.severity_score}/10
        </div>
        <h5>Detected Damages</h5>
        <div class="table-responsive">
            <table class="table table-striped">
                <thead>
                    <tr>
                        <th>ID</th>
                        <th>Type</th>
                        <th>Confidence</th>
                        <th>Severity</th>
                        <th>Location</th>
                    </tr>
                </thead>
                <tbody>
                    ${result.analysis.damages.map(damage => `
                        <tr>
                            <td>${damage.id}</td>
                            <td><span style="color: ${DAMAGE_COLORS[damage.type] || '#000'}">${damage.type}</span></td>
                            <td>${(damage.confidence * 100).toFixed(1)}%</td>
                            <td>${damage.severity}/10</td>
                            <td>(${damage.location.x}, ${damage.location.y})</td>
                        </tr>
                    `).join('')}
                </tbody>
            </table>
        </div>
        <h5>Recommendations</h5>
        <ul class="list-group">
            ${result.recommendations.repair_guidelines.map(item => `<li class="list-group-item">${item}</li>`).join('')}
        </ul>
        <h5>Action Items</h5>
        <ul class="list-group">
            ${result.recommendations.action_items.map(item => `<li class="list-group-item">${item}</li>`).join('')}
        </ul>
        <div class="alert alert-${getPriorityClass(result.recommendations.priority)}">
            <strong>Priority:</strong> ${result.recommendations.priority}
        </div>
    `;

    resultsSection.style.display = "block";
}

function addToMap(result, location) {
    if (location === "Unknown") return;

    // Simple geocoding (in real app, use a geocoding service)
    const coords = getCoordinatesFromLocation(location);
    if (coords) {
        const marker = L.marker(coords).addTo(map)
            .bindPopup(`
                <strong>${result.analysis.damage_type}</strong><br>
                Confidence: ${(result.analysis.confidence * 100).toFixed(1)}%<br>
                Severity: ${result.analysis.severity_score}/10<br>
                <span style="color: ${PRIORITY_COLORS[result.recommendations.priority.split(' ')[0]]}">Priority: ${result.recommendations.priority}</span>
            `);
        markers.push(marker);
        map.setView(coords, 15);
    }
}

function getCoordinatesFromLocation(location) {
    // Mock coordinates - in real app, use geocoding API
    const mockCoords = {
        "New York": [40.7128, -74.0060],
        "London": [51.5074, -0.1278],
        "Tokyo": [35.6762, 139.6503]
    };
    return mockCoords[location] || null;
}

function addToIssues(result, location) {
    const issuesList = document.getElementById("issuesList");
    const issueItem = document.createElement("div");
    issueItem.className = "list-group-item";
    issueItem.innerHTML = `
        <div class="d-flex w-100 justify-content-between">
            <h5 class="mb-1">${result.analysis.damage_type}</h5>
            <small style="color: ${PRIORITY_COLORS[result.recommendations.priority.split(' ')[0]]}">${result.recommendations.priority}</small>
        </div>
        <p class="mb-1">Location: ${location}</p>
        <small>Confidence: ${(result.analysis.confidence * 100).toFixed(1)}% | Severity: ${result.analysis.severity_score}/10</small>
    `;
    issuesList.appendChild(issueItem);

    // Save to localStorage
    const issues = JSON.parse(localStorage.getItem("roadguard_issues") || "[]");
    issues.push(issueItem.innerHTML);
    localStorage.setItem("roadguard_issues", JSON.stringify(issues));
}

function addToHistory(result, location) {
    const historyList = document.getElementById("historyList");
    const historyItem = document.createElement("div");
    historyItem.className = "list-group-item";
    historyItem.innerHTML = `
        <div class="d-flex w-100 justify-content-between">
            <h5 class="mb-1">${result.analysis.damage_type}</h5>
            <small>${new Date().toLocaleString()}</small>
        </div>
        <p class="mb-1">Location: ${location}</p>
        <small>Confidence: ${(result.analysis.confidence * 100).toFixed(1)}%</small>
    `;
    historyList.appendChild(historyItem);
    document.getElementById("historySection").style.display = "block";

    // Save to localStorage
    const history = JSON.parse(localStorage.getItem("roadguard_history") || "[]");
    history.push(historyItem.innerHTML);
    localStorage.setItem("roadguard_history", JSON.stringify(history));
}

function loadIssues() {
    // Load from localStorage or API
    const issues = JSON.parse(localStorage.getItem("roadguard_issues") || "[]");
    const issuesList = document.getElementById("issuesList");
    issues.forEach(issue => {
        const item = document.createElement("div");
        item.className = "list-group-item";
        item.innerHTML = issue;
        issuesList.appendChild(item);
    });
}

function loadHistory() {
    const history = JSON.parse(localStorage.getItem("roadguard_history") || "[]");
    const historyList = document.getElementById("historyList");
    history.forEach(item => {
        const historyItem = document.createElement("div");
        historyItem.className = "list-group-item";
        historyItem.innerHTML = item;
        historyList.appendChild(historyItem);
    });
    if (history.length > 0) {
        document.getElementById("historySection").style.display = "block";
    }
}

function getPriorityClass(priority) {
    const level = priority.split(' ')[0];
    switch (level) {
        case 'CRITICAL': return 'danger';
        case 'HIGH': return 'warning';
        case 'MEDIUM': return 'info';
        default: return 'success';
    }
}

function showError(message) {
    // Simple alert for now
    alert(message);
}

function exportIssues() {
    const issues = JSON.parse(localStorage.getItem("roadguard_issues") || "[]");
    if (issues.length === 0) {
        showError("No issues to export");
        return;
    }

    const csvContent = "data:text/csv;charset=utf-8," +
        "Issue Details\n" +
        issues.map(issue => `"${issue.replace(/"/g, '""')}"`).join("\n");

    const encodedUri = encodeURI(csvContent);
    const link = document.createElement("a");
    link.setAttribute("href", encodedUri);
    link.setAttribute("download", "road_issues_report.csv");
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
}
document.getElementById("apiStatus").title = "API is offline";
    }
}

async function analyzeImage() {
    if (!selectedFile) {
        showError("Please select an image first");
        return;
    }

    // Show progress
    document.getElementById("uploadSection").style.display = "none";
    document.getElementById("progressSection").style.display = "block";
    document.getElementById("resultsSection").style.display = "none";
    document.getElementById("errorSection").style.display = "none";

    try {
        const formData = new FormData();
        formData.append("file", selectedFile);

        const response = await fetch(`${API_BASE_URL}/analyze-road`, {
            method: "POST",
            body: formData,
            headers: {
                "Accept": "application/json"
            }
        });

        if (!response.ok) {
            throw new Error(`API error: ${response.status}`);
        }

        analysisResult = await response.json();
        displayResults();

    } catch (error) {
        console.error("Analysis error:", error);
        showError(`Error analyzing image: ${error.message}`);
    }
}

// ============================================================================
// Display Results
// ============================================================================

function displayResults() {
    const analysis = analysisResult.analysis;
    const recommendations = analysisResult.recommendations;

    // Hide sections
    document.getElementById("uploadSection").style.display = "none";
    document.getElementById("progressSection").style.display = "none";
    document.getElementById("errorSection").style.display = "none";
    document.getElementById("resultsSection").style.display = "block";

    // 1. Damage Type
    const damageType = analysis.damage_type;
    const confidence = analysis.confidence;
    document.getElementById("damageType").textContent = damageType;
    document.getElementById("damageType").style.borderLeft = `5px solid ${DAMAGE_COLORS[damageType]}`;

    // 2. Confidence Bar
    const confidenceFill = document.getElementById("confidenceFill");
    confidenceFill.style.width = (confidence * 100) + "%";
    confidenceFill.textContent = (confidence * 100).toFixed(1) + "%";
    document.getElementById("confidenceText").textContent =
        `Confidence: ${(confidence * 100).toFixed(1)}%`;

    // 3. Severity
    const severityScore = analysis.severity_score;
    const severityLevel = document.getElementById("severityLevel");
    severityLevel.textContent = severityScore + "/10";
    severityLevel.style.color = getSeverityColor(severityScore);

    const severityText = getSeverityDescription(severityScore);
    document.getElementById("severityText").textContent = severityText;

    // 4. Priority Badge
    const priority = recommendations.priority.split("(")[0].trim();
    const priorityBadge = document.getElementById("priorityBadge");
    priorityBadge.textContent = recommendations.priority;
    priorityBadge.className = `priority-badge ${priority.toLowerCase()}`;

    // 5. Action Items
    const actionItems = document.getElementById("actionItems");
    actionItems.innerHTML = recommendations.action_items
        .map(item => `<li>${item}</li>`)
        .join("");

    // 6. Knowledge Base
    const knowledgeContent = document.getElementById("knowledgeContent");
    knowledgeContent.innerHTML = recommendations.repair_guidelines
        .map(guideline => `<p>${guideline}</p>`)
        .join("");

    // 7. Probabilities
    displayProbabilities(analysis.class_probabilities);

    // Scroll to results
    document.getElementById("resultsSection").scrollIntoView({ behavior: "smooth" });
}

function displayProbabilities(probabilities) {
    const chart = document.getElementById("probabilityChart");
    chart.innerHTML = Object.entries(probabilities)
        .map(([label, prob]) => {
            const percentage = (prob * 100).toFixed(1);
            return `
                <div class="prob-item">
                    <div class="prob-label">${label}</div>
                    <div class="prob-bar">
                        <div class="prob-fill" style="width: ${percentage}%"></div>
                    </div>
                    <div class="prob-value">${percentage}%</div>
                </div>
            `;
        })
        .join("");
}

function getSeverityColor(score) {
    if (score >= 8) return "#7c2d12";  // Severe
    if (score >= 5) return "#f59e0b";  // Medium
    if (score >= 2) return "#3b82f6";  // Low
    return "#10b981";                   // Normal
}

function getSeverityDescription(score) {
    if (score === 0) return "No visible damage";
    if (score <= 3) return "Minor damage - Monitor closely";
    if (score <= 6) return "Moderate damage - Plan repairs soon";
    if (score <= 9) return "Significant damage - Urgent repair needed";
    return "Critical damage - Emergency intervention required";
}

// ============================================================================
// Action Handlers
// ============================================================================

function resetAnalysis() {
    selectedFile = null;
    analysisResult = null;

    // Reset UI
    document.getElementById("uploadSection").style.display = "block";
    document.getElementById("progressSection").style.display = "none";
    document.getElementById("resultsSection").style.display = "none";
    document.getElementById("errorSection").style.display = "none";

    const dropZone = document.getElementById("dropZone");
    dropZone.innerHTML = `
        <svg class="upload-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path>
            <polyline points="17 8 12 3 7 8"></polyline>
            <line x1="12" y1="3" x2="12" y2="15"></line>
        </svg>
        <p>Drag and drop your road image here</p>
        <p class="or-text">or</p>
        <input type="file" id="imageInput" accept="image/*" style="display: none;">
        <button class="btn btn-primary" onclick="document.getElementById('imageInput').click()">
            Choose File
        </button>
    `;

    document.getElementById("analyzeBtn").disabled = true;

    // Re-setup event listeners
    setupEventListeners();

    // Scroll to top
    document.querySelector(".upload-section").scrollIntoView({ behavior: "smooth" });
}

function downloadReport() {
    if (!analysisResult) return;

    const analysis = analysisResult.analysis;
    const recommendations = analysisResult.recommendations;

    const reportContent = `
RoadGuard AI - Road Damage Analysis Report
==========================================
Generated: ${analysisResult.timestamp}

DAMAGE CLASSIFICATION
---------------------
Damage Type: ${analysis.damage_type}
Confidence: ${(analysis.confidence * 100).toFixed(1)}%
Severity Score: ${analysis.severity_score}/10

CLASS PROBABILITIES
-------------------
${Object.entries(analysis.class_probabilities)
            .map(([cls, prob]) => `${cls}: ${(prob * 100).toFixed(1)}%`)
            .join('\n')}

RECOMMENDATIONS
----------------
Priority: ${recommendations.priority}

Action Items:
${recommendations.action_items.map(item => `- ${item}`).join('\n')}

REPAIR GUIDELINES
-----------------
${recommendations.repair_guidelines.map((g, i) => `${i + 1}. ${g}`).join('\n\n')}

---
Report generated by RoadGuard AI v1.0.0
    `;

    downloadFile(reportContent, `roadguard_report_${Date.now()}.txt`);
}

function downloadFile(content, filename) {
    const element = document.createElement("a");
    element.setAttribute("href", "data:text/plain;charset=utf-8," + encodeURIComponent(content));
    element.setAttribute("download", filename);
    element.style.display = "none";
    document.body.appendChild(element);
    element.click();
    document.body.removeChild(element);
}

function showError(message) {
    document.getElementById("uploadSection").style.display = "none";
    document.getElementById("progressSection").style.display = "none";
    document.getElementById("resultsSection").style.display = "none";
    document.getElementById("errorSection").style.display = "block";
    document.getElementById("errorMessage").textContent = message;
}
