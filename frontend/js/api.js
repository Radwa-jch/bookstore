const BASE = 'http://127.0.0.1:5000';

__API =  {
  
  getToken: function () {
    return localStorage.getItem('bm_token');
  },

  setToken: function (t) {
    localStorage.setItem('bm_token', t);
  },

  clearToken: function () {
    localStorage.removeItem('bm_token');
  },

  request: async function (path, opts = {}) {
    const method = opts.method || 'GET';
    const body = opts.body;
    const auth = !!opts.auth;

    const headers = { Accept: 'application/json' };
    const fetchOpts = { method, headers };

    if (body) {
      headers['Content-Type'] = 'application/json';
      fetchOpts.body = JSON.stringify(body);
    }

    if (auth) {
      const t = this.getToken();
      if (!t) {
        const err = new Error(`No auth token`);
        err.status = 401;
        throw err;
      }
      headers['Authorization'] = `Token ${t}`;
    }

    const res = await fetch(BASE + path, fetchOpts);
    if (!res.ok) {
      const txt = await res.text();
      const err = new Error(`Request failed ${res.status} ${res.statusText}`);
      err.status = res.status;
      err.body = txt;
      throw err;
    }

    if (res.status === 204) return null;
    return res.json();
  }
};

// Toast utilities
function showToast(message, type='info', timeout=4000) {
  let container = document.querySelector('.toast-container');
  if (!container) {
    container = document.createElement('div');
    container.className = 'toast-container';
    document.body.appendChild(container);
  }
  const t = document.createElement('div');
  t.className = `toast ${type}`;
  t.textContent = message;
  container.appendChild(t);
  // Force reflow for animation
  void t.offsetWidth;
  t.classList.add('show');
  setTimeout(() => { t.classList.remove('show'); setTimeout(() => t.remove(), 240); }, timeout);
}

// helper to convert stored image path/URL to usable src
__API.imgSrc = function (src) {
  if (!src) return './images/books/placeholder.png';
  if (typeof src !== 'string') return './images/books/placeholder.png';
  if (src.startsWith('./') || src.startsWith('/') ) return src; // local path
  if (src.startsWith('http://') || src.startsWith('https://')) return src; // remote url
  // otherwise assume it's a filename under backend uploads
  return `${BASE}/uploads/${src}`;
}



// FOR ADDING IMAGES IN EVERY CATEGORY

function loadBooks(category) {
  fetch(`${BASE}/books?category=${encodeURIComponent(category)}`)
      .then(response => response.json())
      .then(books => {
          const container = document.getElementById("searchResaults");

          if (!books || books.length === 0) {
              container.innerHTML = `
                  <h2 class="NoresaultText">No Books Found in This Category</h2>
              `;
              return;
          }

          container.innerHTML = books.map(book => `
              <div class="card">
                    <div class="BookImgContainer">
                          <img class="BookImg" src="${__API.imgSrc(book.image_url || book.image)}" alt="${book.title}">
                        </div>

                  <div class="details">
                      <h2 class="BookTitle">${book.title}</h2>
                      <h3 class="BookAuthor">${book.author}</h3>
                      <h4 class="BookPrice">$${Number(book.price || 0).toFixed(2)}</h4>
                      <p class="BookPara">${book.description}</p>

                      <div class="cardBtnView">
                          <a class="cardBtn cardBtn1">Buy</a>
                          <a class="cardBtn cardBtn2">Details</a>
                      </div>
                  </div>
              </div>
          `).join('');
      })
      .catch(error => {
          console.error("Error:", error);
      });
}
