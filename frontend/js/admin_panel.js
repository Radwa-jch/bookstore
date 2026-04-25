

document.getElementById('image').addEventListener('change', function(event) {
    const file = event.target.files[0];
    if (file) {
        const reader = new FileReader();
        reader.onload = function(e) {
            const preview = document.getElementById('imagePreview');
            preview.src = e.target.result;
            preview.style.display = 'block';
        };
        reader.readAsDataURL(file);
    }
});

document.getElementById('bookForm').addEventListener('submit', async function(event) {
    event.preventDefault();
    const title = document.getElementById('title').value.trim();
    const author = document.getElementById('author').value.trim();
    const description = document.getElementById('description').value.trim();
    const price = document.getElementById('price').value;
    const category = document.getElementById('category').value;
    const rating = document.getElementById('rating') ? document.getElementById('rating').value : null;
    const image_file = document.getElementById('image').files[0];
    const image_url_input = document.getElementById('image_url').value.trim();

    if (!title || !author || !description || !price || price <= 0) {
        alert('Please fill all fields correctly.');
        return;
    }

    const submitBtn = this.querySelector('button[type="submit"]');
    if (submitBtn) { submitBtn.disabled = true; submitBtn.innerText = 'Adding...'; }

    try {
        const fd = new FormData();
        fd.append('title', title);
        fd.append('author', author);
        fd.append('description', description);
        fd.append('price', price);
        if (category) fd.append('category', category);
        if (rating) fd.append('rating', rating);
        if (image_file) fd.append('image', image_file);
        if (image_url_input) fd.append('image_url', image_url_input);

        const headers = {};
        if (typeof __API !== 'undefined' && __API.getToken) {
            const t = __API.getToken(); if (t) headers['Authorization'] = 'Token ' + t;
        }

        const res = await fetch('http://127.0.0.1:5000/books', { method: 'POST', body: fd, headers });
        if (!res.ok) {
            const txt = await res.text();
            throw new Error('Failed to add book: ' + res.status + ' ' + txt);
        }
        const json = await res.json();
        showToast('Book added', 'success');
        // redirect to new book detail page if we have the id
        if (json && json.id) {
            setTimeout(function(){ window.location.href = './book.html?id=' + json.id; }, 800);
        } else {
            setTimeout(function(){ window.location.reload(); }, 800);
        }
    } catch (err) {
        console.error('Failed to add book', err);
        showToast('Failed to add book', 'error');
        if (submitBtn) { submitBtn.disabled = false; submitBtn.innerText = 'Add Book'; }
    }
});

// Admin logout handler
function adminLogoutHandler(e) {
    if (e && e.preventDefault) e.preventDefault();
    if (typeof __API !== 'undefined' && __API.request) {
        __API.request('/auth/logout', { method: 'POST', auth: true })
            .then(function () {
                try { __API.clearToken(); } catch (e) {}
                try { showToast('Logged out', 'success'); } catch (e) {}
                setTimeout(function () { window.location.href = './login.html'; }, 4200);
            })
            .catch(function (err) {
                console.error('Admin logout failed', err);
                try { __API.clearToken(); } catch (e) {}
                try { showToast('Logged out (local)', 'info'); } catch (e) {}
                setTimeout(function () { window.location.href = './login.html'; }, 4200);
            });
    } else {
        try { window.localStorage.removeItem('bm_token'); } catch (e) {}
        try { showToast('Logged out', 'success'); } catch (e) {}
        setTimeout(function () { window.location.href = './login.html'; }, 4200);
    }
}

var adminLogoutBtn = document.getElementById('admin-logout');
if (adminLogoutBtn) adminLogoutBtn.addEventListener('click', adminLogoutHandler);

// Verify admin access and show/hide logout
document.addEventListener('DOMContentLoaded', function () {
    if (typeof __API !== 'undefined' && __API.getToken) {
        const token = __API.getToken();
        if (!token) {
            window.location.href = './login.html';
            return;
        }
        __API.request('/auth/me', { method: 'GET', auth: true })
            .then(function (res) {
                if (!res.user || res.user.role !== 'admin') {
                    // Not an admin - redirect to login
                    window.location.href = './login.html';
                    return;
                }
                // show logout button
                if (adminLogoutBtn) adminLogoutBtn.style.display = 'inline-block';
                loadOrders(); 
                // Hide login/register buttons on admin page
                const loginBtn = document.getElementById('login-btn');
                const regBtn = document.getElementById('reg-btn');
                if (loginBtn) loginBtn.style.display = 'none';
                if (regBtn) regBtn.style.display = 'none';
            })
            .catch(function (err) {
                console.error('Failed to verify admin', err);
                window.location.href = './login.html';
            });
    } else {
        window.location.href = './login.html';
    }
});

async function loadOrders() {
    const container = document.getElementById('orders-list');
    if (!container) return;

    container.innerHTML = 'Loading orders...';

    try {
        const orders = await __API.request('/admin/orders', { auth: true });
        if (!orders.length) {
            container.innerHTML = '<p>No orders yet.</p>';
            return;
        }

        container.innerHTML = orders.map(o => `
            <div class="order-card">
                <h3>Order #${o.id} (${o.status})</h3>
                <p><strong>User:</strong> ${o.email}</p>
                <p><strong>Address:</strong> ${o.address}</p>
                <p><strong>Phone:</strong> ${o.phone}</p>

                <ul class="order-items">
  ${o.items.map(i =>
    `<li>
      <span>${i.title} × ${i.quantity}</span>
      <span>$${(i.price * i.quantity).toFixed(2)}</span>
    </li>`
  ).join('')}
</ul>

<div class="order-total">
  Total: $
  ${o.items
    .reduce((sum, i) => sum + i.price * i.quantity, 0)
    .toFixed(2)}
</div>

<div class="order-actions">
<button class="accept" onclick="updateOrder(${o.id}, 'accepted')">Accept</button>
<button class="reject" onclick="updateOrder(${o.id}, 'rejected')">Reject</button>
<button class="shipped" onclick="updateOrder(${o.id}, 'shipped')">Shipped</button>
</div>
            </div>
        `).join('');
    } catch (e) {
        console.error(e);
        container.innerHTML = 'Failed to load orders';
    }
}

async function updateOrder(id, status) {
    if (!confirm(`Change order #${id} to ${status}?`)) return;

    try {
        await __API.request('/admin/orders/' + id, {
            method: 'PUT',
            auth: true,
            body: { status }
        });
        showToast('Order updated', 'success');
        loadOrders();
    } catch (e) {
        console.error(e);
        showToast('Failed to update order', 'error');
    }
}