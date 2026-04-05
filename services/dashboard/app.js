document.getElementById('sidebarCollapse').onclick = () => document.getElementById('sidebar').classList.toggle('active');

function showSection(id, btn) {
    document.querySelectorAll('.content-section').forEach(s => s.classList.add('d-none'));
    document.getElementById(id).classList.remove('d-none');
    document.querySelectorAll('.components li').forEach(li => li.classList.remove('active'));
    if(btn) btn.parentElement.classList.add('active');
}

function jumpToInventory() {
    let inventoryBtn = document.querySelectorAll('.components li a')[1];
    showSection('products-sec', inventoryBtn);
}

// Port 5500: direct API on host 9000. Port 80 (gateway): same-origin /api
const API_URL = window.location.port === "5500"
    ? `${window.location.protocol}//${window.location.hostname}:9000/api`
    : "/api";
let categories = ['Hardware', 'Accessories', 'Display', 'Software'];
let products = []; 
let mainLineChart, donutChart, barChart;

function loadCategories() {
    const catSelect = document.getElementById('pCat');
    if (catSelect) {
        catSelect.innerHTML = categories.map(c => `<option value="${c}">${c}</option>`).join('');
    }
}

function addNewCategory() {
    let newCat = prompt("Enter new category name:");
    if (newCat && newCat.trim() !== '') {
        newCat = newCat.trim();
        if (!categories.includes(newCat)) {
            categories.push(newCat);
            loadCategories(); 
        }
        document.getElementById('pCat').value = newCat; 
    }
}

// === دالة جلب البيانات المصححة لجلب كل المنتجات ===
async function fetchProducts() {
    try {
        const response = await fetch(`${API_URL}/products`);
        if (!response.ok) throw new Error("Network response was not ok");
        products = await response.json();
    } catch (error) {
        console.error("⚠️ Connection to Backend failed!", error);
        products = []; 
    } finally {
        refreshData(); 
        fetchActivities(); // تشغيل تحديث الرسم البياني بعد جلب المنتجات
    }
}

// === دالة جلب النشاطات لتشغيل الرسم البياني (التعديل الجديد) ===
async function fetchActivities() {
    try {
        const response = await fetch(`${API_URL}/activities`);
        const activities = await response.json();
        
        // توزيع النشاطات على أيام الأسبوع (حساب عدد الحركات لكل يوم)
        const dayCounts = [0, 0, 0, 0, 0, 0, 0]; // Sun to Sat
        activities.forEach(act => {
            const day = new Date(act.timestamp).getDay();
            dayCounts[day]++;
        });

        if (mainLineChart) {
            mainLineChart.data.datasets[0].data = dayCounts;
            mainLineChart.update();
        }
    } catch (error) {
        console.error("⚠️ Failed to fetch activities for chart", error);
    }
}

document.getElementById('addForm').onsubmit = async (e) => {
    e.preventDefault();
    const newProduct = { 
        name: document.getElementById('pName').value, 
        price: parseFloat(document.getElementById('pPrice').value), 
        stock: parseInt(document.getElementById('pStock').value), 
        category: document.getElementById('pCat').value 
    };

    try {
        await fetch(`${API_URL}/products`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(newProduct)
        });
        const modalElement = document.getElementById('addModal');
        if (modalElement) {
            bootstrap.Modal.getInstance(modalElement).hide();
        }
        e.target.reset();
        fetchProducts(); 
    } catch (error) {
        console.error("Error adding product:", error);
        alert("Failed to connect to the database.");
    }
};

async function del(id) {
    if(confirm('Are you sure you want to delete this item?')) { 
        try {
            await fetch(`${API_URL}/products/${id}`, { method: 'DELETE' });
            fetchProducts(); 
        } catch (error) {
            console.error("Error deleting product:", error);
        }
    } 
}

function initCharts() {
    Chart.defaults.font.family = "'Inter', sans-serif";
    Chart.defaults.color = '#94a3b8'; 

    const chartLine = document.getElementById('mainLineChart');
    if (chartLine) {
        const ctx1 = chartLine.getContext('2d');
        mainLineChart = new Chart(ctx1, { 
            type: 'line', 
            data: { 
                labels: ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'], 
                datasets: [{ 
                    label: 'Stock Movement', 
                    data: [0, 0, 0, 0, 0, 0, 0], 
                    borderColor: '#0ea5e9', 
                    backgroundColor: 'rgba(14, 165, 233, 0.1)', 
                    fill: true, 
                    tension: 0.4, 
                    borderWidth: 3, 
                    pointBackgroundColor: '#1e293b', 
                    pointBorderColor: '#0ea5e9', 
                    pointBorderWidth: 2, 
                    pointRadius: 4 
                }] 
            }, 
            options: { responsive: true, maintainAspectRatio: false, plugins: { legend: { display: false } }, scales: { x: { grid: { display: false } }, y: { beginAtZero: true, grid: { color: '#334155', drawBorder: false } } } } 
        });
    }

    const chartDonut = document.getElementById('donutChart');
    if (chartDonut) {
        const ctx2 = chartDonut.getContext('2d');
        donutChart = new Chart(ctx2, { type: 'doughnut', data: { labels: ['Healthy', 'Low Stock'], datasets: [{ data: [0, 0], backgroundColor: ['#10b981', '#ef4444'], borderWidth: 0, hoverOffset: 5 }] }, options: { cutout: '75%', responsive: true, maintainAspectRatio: false, plugins: { legend: { position: 'bottom', labels: { padding: 20, usePointStyle: true, color: '#f8fafc' } } } } });
    }

    const chartBar = document.getElementById('barChart');
    if (chartBar) {
        const ctx3 = chartBar.getContext('2d');
        barChart = new Chart(ctx3, { type: 'bar', data: { labels: [], datasets: [{ label: 'Quantity', data: [], backgroundColor: '#3b82f6', borderRadius: 6, maxBarThickness: 35 }] }, options: { responsive: true, maintainAspectRatio: false, plugins: { legend: { display: false } }, scales: { x: { grid: { display: false } }, y: { beginAtZero: true, grid: { color: '#334155', drawBorder: false } } } } });
    }
}

function refreshData() {
    const tableBody = document.getElementById('products-table-body');
    const stats = document.getElementById('stats-container');
    const alerts = document.getElementById('alerts-list');
    const badge = document.getElementById('alert-badge');
    
    if (tableBody) tableBody.innerHTML = ''; 
    if (alerts) alerts.innerHTML = '';
    
    let lowStock = 0; let totalStock = 0; let healthyCount = 0; let totalValue = 0; 
    let barLabels = []; let barData = [];

    products.forEach((p) => {
        totalStock += parseInt(p.stock);
        totalValue += (p.stock * p.price); 
        barLabels.push(p.name);
        barData.push(p.stock);

        let status = p.stock <= 5 ? '<span class="badge px-3 py-2 rounded-pill shadow-sm" style="background: linear-gradient(135deg, #ef4444, #b91c1c);">Low Stock</span>' : '<span class="badge px-3 py-2 rounded-pill shadow-sm" style="background: linear-gradient(135deg, #10b981, #047857);">In Stock</span>';
            
        if(p.stock <= 5) {
            lowStock++;
            if (alerts) {
                alerts.innerHTML += `
                    <div class="alert-custom animate__animated animate__fadeInUp">
                        <div class="alert-body">
                            <div class="alert-icon"><i class="fas fa-exclamation-triangle"></i></div>
                            <div class="alert-meta">
                                <span class="alert-title">Critical Stock: ${p.name}</span>
                                <span class="alert-desc">Only <strong>${p.stock}</strong> items remaining.</span>
                            </div>
                        </div>
                    </div>`;
            }
        } else { healthyCount++; }

        if (tableBody) {
            tableBody.innerHTML += `
                <tr class="animate__animated animate__fadeInUp">
                    <td><span class="fw-bold" style="color: #cbd5e1;"><span style="color: #0ea5e9;">#</span>${p.id}</span></td>
                    <td class="fw-bold text-white fs-6 text-start">${p.name}</td>
                    <td><span class="badge-cat">${p.category}</span></td>
                    <td class="text-success fw-bold">$${p.price.toLocaleString()}</td>
                    <td><span class="fs-5 fw-bold text-info">${p.stock}</span></td>
                    <td class="text-warning fw-bold">$${(p.stock * p.price).toLocaleString()}</td>
                    <td>${status}</td>
                    <td>
                        <button class="btn btn-sm" style="color: #ef4444;" onclick="del(${p.id})"><i class="fas fa-trash"></i></button>
                    </td>
                </tr>`;
        }
    });

    if (badge) badge.innerText = lowStock;
    let displayValue = '$' + totalValue.toLocaleString();

    if (stats) {
        stats.innerHTML = `
            <div class="col-md-3"><div class="f-card bg-cyan"><h3>${products.length}</h3><p>Products</p></div></div>
            <div class="col-md-3"><div class="f-card bg-red"><h3>${lowStock}</h3><p>Low Stock</p></div></div>
            <div class="col-md-3"><div class="f-card bg-green"><h3>${totalStock}</h3><p>Total Items</p></div></div>
            <div class="col-md-3"><div class="f-card bg-orange"><h3>${displayValue}</h3><p>Total Value</p></div></div>
        `;
    }

    if(donutChart) { donutChart.data.datasets[0].data = [healthyCount, lowStock]; donutChart.update(); }
    if(barChart) { barChart.data.labels = barLabels; barChart.data.datasets[0].data = barData; barChart.update(); }
}

function initApp() {
    loadCategories();
    initCharts(); 
    refreshData(); 
    fetchProducts(); 
}

initApp();