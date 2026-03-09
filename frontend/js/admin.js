let currentPage = 1;
let map = null;
let markers = [];

document.addEventListener('DOMContentLoaded', async function() {
    const loginPage = document.getElementById('loginPage');
    const dashboard = document.getElementById('dashboard');

    const authResponse = await fetch('/api/auth/check');
    const authData = await authResponse.json();

    if (authData.authenticated) {
        loginPage.style.display = 'none';
        dashboard.style.display = 'block';
        initializeDashboard();
    } else {
        loginPage.style.display = 'flex';
    }

    document.getElementById('loginForm').addEventListener('submit', async function(e) {
        e.preventDefault();
        const username = document.getElementById('username').value;
        const password = document.getElementById('password').value;

        document.getElementById('loginText').textContent = 'Logging in...';
        document.getElementById('loginSpinner').style.display = 'inline-block';

        const response = await fetch('/api/auth/login', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ username, password })
        });

        const data = await response.json();

        if (response.ok) {
            loginPage.style.display = 'none';
            dashboard.style.display = 'block';
            initializeDashboard();
        } else {
            showToast(data.error || 'Login failed', 'error');
            document.getElementById('loginText').textContent = 'Login';
            document.getElementById('loginSpinner').style.display = 'none';
        }
    });

    document.getElementById('logoutBtn').addEventListener('click', async function(e) {
        e.preventDefault();
        await fetch('/api/auth/logout', { method: 'POST' });
        window.location.reload();
    });

    document.querySelectorAll('.sidebar-nav a[data-view]').forEach(link => {
        link.addEventListener('click', function(e) {
            e.preventDefault();
            const view = this.dataset.view;
            switchView(view);
        });
    });

    document.getElementById('searchBtn').addEventListener('click', () => loadStudents(1));
    document.getElementById('searchInput').addEventListener('keypress', (e) => {
        if (e.key === 'Enter') loadStudents(1);
    });

    document.getElementById('editForm').addEventListener('submit', async function(e) {
        e.preventDefault();
        await updateStudent();
    });

    document.getElementById('exportCsv').addEventListener('click', () => {
        window.location.href = '/api/export/csv';
    });

    document.getElementById('exportExcel').addEventListener('click', () => {
        window.location.href = '/api/export/excel';
    });

    document.getElementById('exportPdfAll').addEventListener('click', () => {
        window.location.href = '/api/export/all-pdf';
    });
});

async function initializeDashboard() {
    await loadStats();
    await loadStudents(1);
}

async function loadStats() {
    try {
        const response = await fetch('/api/students/stats');
        const data = await response.json();
        
        document.getElementById('totalStudents').textContent = data.total;
        document.getElementById('todayStudents').textContent = data.today;
        document.getElementById('withLocation').textContent = data.with_location;
    } catch (error) {
        console.error('Failed to load stats:', error);
    }
}

async function loadStudents(page = 1) {
    currentPage = page;
    const search = document.getElementById('searchInput').value;
    
    try {
        const url = `/api/students?page=${page}&per_page=20${search ? `&search=${encodeURIComponent(search)}` : ''}`;
        const response = await fetch(url);
        const data = await response.json();

        const tbody = document.getElementById('studentsBody');
        
        if (data.students.length === 0) {
            tbody.innerHTML = '<tr><td colspan="8" style="text-align: center; padding: 2rem;">No students found</td></tr>';
            return;
        }

        tbody.innerHTML = data.students.map(student => `
            <tr>
                <td>
                    <img src="${student.photo_path ? '/api/students/photo/' + student.photo_path : '/data:image/svg+xml,<svg xmlns=\'http://www.w3.org/2000/svg\' width=\'40\' height=\'40\' viewBox=\'0 0 24 24\' fill=\'none\' stroke=\'%23ccc\' stroke-width=\'2\'><circle cx=\'12\' cy=\'8\' r=\'4\'/><path d=\'M4 20c0-4 4-6 8-6s8 2 8 6\'/></svg>'}" 
                         alt="${student.name}" class="avatar" onerror="this.src='data:image/svg+xml,<svg xmlns=\'http://www.w3.org/2000/svg\' width=\'40\' height=\'40\' viewBox=\'0 0 24 24\' fill=\'none\' stroke=\'%23ccc\' stroke-width=\'2\'><circle cx=\'12\' cy=\'8\' r=\'4\'/><path d=\'M4 20c0-4 4-6 8-6s8 2 8 6\'/></svg>'">
                </td>
                <td><strong>${student.name}</strong></td>
                <td>${student.mobile}</td>
                <td>${student.email}</td>
                <td>${student.instagram_id ? '@' + student.instagram_id : '-'}</td>
                <td>
                    ${student.latitude && student.longitude 
                        ? `<span class="badge badge-success">✓</span>` 
                        : `<span class="badge badge-warning">-</span>`}
                </td>
                <td>${new Date(student.created_at).toLocaleDateString()}</td>
                <td>
                    <button class="btn btn-sm btn-secondary" onclick="viewProfile(${student.id})">View</button>
                    <button class="btn btn-sm btn-primary" onclick="editStudent(${student.id})">Edit</button>
                    <button class="btn btn-sm btn-danger" onclick="deleteStudent(${student.id})">Delete</button>
                </td>
            </tr>
        `).join('');

        renderPagination(data.page, data.pages);
    } catch (error) {
        console.error('Failed to load students:', error);
        showToast('Failed to load students', 'error');
    }
}

function renderPagination(page, pages) {
    const pagination = document.getElementById('pagination');
    
    if (pages <= 1) {
        pagination.innerHTML = '';
        return;
    }

    let html = '';
    
    if (page > 1) {
        html += `<button class="btn btn-sm btn-secondary" onclick="loadStudents(${page - 1})">Prev</button>`;
    }
    
    for (let i = Math.max(1, page - 2); i <= Math.min(pages, page + 2); i++) {
        html += `<button class="btn btn-sm ${i === page ? 'btn-primary' : 'btn-secondary'}" onclick="loadStudents(${i})">${i}</button>`;
    }
    
    if (page < pages) {
        html += `<button class="btn btn-sm btn-secondary" onclick="loadStudents(${page + 1})">Next</button>`;
    }

    pagination.innerHTML = html;
}

function switchView(view) {
    document.querySelectorAll('.sidebar-nav a').forEach(a => a.classList.remove('active'));
    document.querySelector(`.sidebar-nav a[data-view="${view}"]`).classList.add('active');

    document.getElementById('studentsView').style.display = view === 'students' ? 'block' : 'none';
    document.getElementById('mapView').style.display = view === 'map' ? 'block' : 'none';
    document.getElementById('exportView').style.display = view === 'export' ? 'block' : 'none';

    if (view === 'map' && !map) {
        setTimeout(() => initMap(), 100);
    }
}

async function initMap() {
    map = L.map('map').setView([20, 0], 2);
    
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '© OpenStreetMap'
    }).addTo(map);

    try {
        const response = await fetch('/api/students?per_page=1000');
        const data = await response.json();
        
        const studentsWithLocation = data.students.filter(s => s.latitude && s.longitude);
        
        studentsWithLocation.forEach(student => {
            const marker = L.marker([student.latitude, student.longitude])
                .addTo(map)
                .bindPopup(`
                    <strong>${student.name}</strong><br>
                    ${student.mobile}<br>
                    <a href="/profile.html?id=${student.id}" target="_blank">View Profile</a>
                `);
            markers.push(marker);
        });

        if (studentsWithLocation.length > 0) {
            const bounds = L.latLngBounds(studentsWithLocation.map(s => [s.latitude, s.longitude]));
            map.fitBounds(bounds, { padding: [50, 50] });
        }
    } catch (error) {
        console.error('Failed to load map markers:', error);
    }
}

function viewProfile(id) {
    window.location.href = `/profile.html?id=${id}`;
}

async function editStudent(id) {
    try {
        const response = await fetch(`/api/students/${id}`);
        const student = await response.json();

        document.getElementById('editId').value = student.id;
        document.getElementById('editName').value = student.name;
        document.getElementById('editMobile').value = student.mobile;
        document.getElementById('editEmail').value = student.email;
        document.getElementById('editDob').value = student.dob || '';
        document.getElementById('editAddress').value = student.address || '';
        document.getElementById('editFacebook').value = student.facebook_url || '';

        document.getElementById('editModal').style.display = 'flex';
    } catch (error) {
        showToast('Failed to load student data', 'error');
    }
}

function closeModal() {
    document.getElementById('editModal').style.display = 'none';
}

async function updateStudent() {
    const id = document.getElementById('editId').value;
    
    const formData = {
        name: document.getElementById('editName').value,
        mobile: document.getElementById('editMobile').value,
        email: document.getElementById('editEmail').value,
        dob: document.getElementById('editDob').value || null,
        address: document.getElementById('editAddress').value,
        facebook_url: document.getElementById('editFacebook').value
    };

    try {
        const response = await fetch(`/api/students/${id}`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(formData)
        });

        if (response.ok) {
            showToast('Student updated successfully', 'success');
            closeModal();
            loadStudents(currentPage);
            loadStats();
        } else {
            const data = await response.json();
            showToast(data.error || 'Failed to update student', 'error');
        }
    } catch (error) {
        showToast('Network error', 'error');
    }
}

async function deleteStudent(id) {
    if (!confirm('Are you sure you want to delete this student?')) return;

    try {
        const response = await fetch(`/api/students/${id}`, { method: 'DELETE' });

        if (response.ok) {
            showToast('Student deleted successfully', 'success');
            loadStudents(currentPage);
            loadStats();
        } else {
            const data = await response.json();
            showToast(data.error || 'Failed to delete student', 'error');
        }
    } catch (error) {
        showToast('Network error', 'error');
    }
}

function showToast(message, type = 'success') {
    const toast = document.getElementById('toast');
    toast.textContent = message;
    toast.className = 'toast ' + type;
    toast.style.display = 'block';
    
    setTimeout(() => {
        toast.style.display = 'none';
    }, 4000);
}

window.closeModal = closeModal;
window.viewProfile = viewProfile;
window.editStudent = editStudent;
window.deleteStudent = deleteStudent;
window.loadStudents = loadStudents;
