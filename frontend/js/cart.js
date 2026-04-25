function el(id) {
  return document.getElementById(id);
}

function formatPrice(p) {
  var n = Number(p || 0);
  return n.toFixed(2);
}

async function loadCart() {
  var list = el('cart-list');
  if (!list) return;
  list.innerHTML = 'Loading...';

  try {
    var items = await window.__API.request('/cart', { auth: true });
    if (!items) items = [];
    renderCart(items);
  } catch (err) {
    console.error('Failed to load cart', err);
    list.innerHTML = '<div class="empty">Please log in to view your cart.</div>';
    var totalEl = el('cart-total');
    if (totalEl) totalEl.innerText = '0.00';
  }
}

function renderCart(items) {
  var list = el('cart-list');
  if (!list) return;
  list.innerHTML = '';

  if (!items || items.length === 0) {
    list.innerHTML = '<div class="empty">Your cart is empty.</div>';
    var totalEl = el('cart-total');
    if (totalEl) totalEl.innerText = '0.00';
    return;
  }

  var total = 0;
  for (var i = 0; i < items.length; i++) {
    var it = items[i];

    var node = document.createElement('div');
    node.className = 'cart-item';

    var img = document.createElement('img');
    img.src = (typeof __API !== 'undefined' && __API.imgSrc) ? __API.imgSrc(it.image_url || it.image) : (it.image_url || it.image || './images/books/placeholder.png');

    var meta = document.createElement('div');
    meta.className = 'meta';
    meta.innerHTML = '<div><strong>' + (it.title || '') + '</strong></div>' +
      '<div style="color:#666">' + (it.author || '') + '</div>';

    var price = document.createElement('div');
    price.innerText = formatPrice(it.price || 0);

    var qty = document.createElement('input');
    qty.type = 'number';
    qty.min = 1;
    qty.value = it.quantity || 1;
    qty.className = 'qty';

    var actions = document.createElement('div');
    actions.className = 'actions';

    // Auto-update quantity when changed (update button removed)
    qty.addEventListener('change', async function () {
      var q = Number(qty.value) || 1;
      try {
        await __API.request('/cart/' + it.cart_item_id, { method: 'PUT', auth: true, body: { quantity: q } });
        await loadCart();
      } catch (e) {
        console.error('Failed to update cart', e);
        alert('Failed to update cart');
      }
    });

    var removeBtn = document.createElement('button');
    removeBtn.textContent = 'Remove';
    removeBtn.onclick = async function () {
      if (!confirm('Remove this item from cart?')) return;
      try {
        await __API.request('/cart/' + it.cart_item_id, { method: 'DELETE', auth: true });
        await loadCart();
      } catch (e) {
        console.error('Failed to remove from cart', e);
        alert('Failed to remove');
      }
    };

    actions.appendChild(removeBtn);

    node.appendChild(img);
    node.appendChild(meta);
    node.appendChild(price);
    node.appendChild(qty);
    node.appendChild(actions);

    list.appendChild(node);

    total += (Number(it.price) || 0) * (Number(it.quantity) || 1);
  }

  var totalEl2 = el('cart-total');
  if (totalEl2) totalEl2.innerText = formatPrice(total);
}

addToCart = async function (bookId, qty) {
  qty = qty || 1;
  if (!window.__API) return { success: false, status: null };
  try {
    await window.__API.request('/cart', { method: 'POST', auth: true, body: { book_id: bookId, quantity: qty } });
    return { success: true };
  } catch (err) {
    console.error('Add to cart failed', err);
    var status = err && err.status ? err.status : null;
    return { success: false, status: status };
  }
};


document.addEventListener('DOMContentLoaded', function () {
  loadCart();
});


const orderBtn = document.getElementById('place-order-btn');
const modal = document.getElementById('order-modal');
const confirmBtn = document.getElementById('confirm-order');
const cancelBtn = document.getElementById('cancel-order');

if (orderBtn) {
  orderBtn.addEventListener('click', function () {
    modal.style.display = 'flex';
  });
}

if (cancelBtn) {
  cancelBtn.addEventListener('click', function () {
    modal.style.display = 'none';
  });
}

if (confirmBtn) {
  confirmBtn.addEventListener('click', async function () {
    const address = document.getElementById('order-address').value.trim();
    const phone = document.getElementById('order-phone').value.trim();

    if (!address || !phone) {
      alert('Please add address and phone number');
      return;
    }

    try {
      await __API.request('/orders', {
        method: 'POST',
        auth: true,
        body: {
          address: address,
          phone: phone
        }
      });

      alert('Order placed successfully ✅');
      modal.style.display = 'none';

   
      await __API.request('/cart/clear', { method: 'POST', auth: true });
      await loadCart();

    } catch (err) {
      console.error('Order failed', err);
      alert('Failed to place order');
    }
  });
}