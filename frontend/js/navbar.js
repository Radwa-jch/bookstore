window.onscroll = function () {
  scrollFunction();
};

function changeColorOfLinks(color) {
  const navlinks = document.getElementsByClassName("navbar-links");

  for (let i = 0; i < navlinks.length; i++) {
    navlinks[i].style.color = color;
  }
}
function scrollFunction() {
  if (document.body.scrollTop > 80 || document.documentElement.scrollTop > 80) {
    document.getElementById("navbar-content").style.background = "#f6eac7";
    changeColorOfLinks("#7c5245");
    document.getElementById("login-btn").style.background = "none";
    document.getElementById("login-btn").style.color = "black";
    document
      .getElementById("login-btn")
      .addEventListener(
        "mouseover",
        () =>
          (document.getElementById("login-btn").style.background = "#f6eac7")
      );
    document
      .getElementById("login-btn")
      .addEventListener(
        "mouseout",
        () => (document.getElementById("login-btn").style.background = "white")
      );
  } else {
    document.getElementById("navbar-content ").style.background = "transparent";
    changeColorOfLinks("white");
    document.getElementById("login-btn").style.background = "white";
  }
}


function updateAuthNavbar() {
  var token = null;
  if (__API && __API.getToken) {
    token = __API.getToken();
  }
  if (!token && window.localStorage) {
    token = window.localStorage.getItem('bm_token');
  }

  var loginBtn = document.getElementById('login-btn');
  var regBtn = document.getElementById('reg-btn');

  if (token) {

    // --- NEW CODING ---
  __API.request('/auth/me', { method: 'GET', auth: true })
  .then(function(res) {
    if (res.user && res.user.role === 'admin') {
      if (loginBtn) {
        loginBtn.textContent = 'ADMIN PANEL';
        loginBtn.setAttribute('href', './admin_panel.html');
      }
    }
  })
  .catch(function(err) {
    console.error("Failed to load user info", err);
  });
// --- END NEW CODING ---


    if (loginBtn) {
      loginBtn.textContent = 'MY CART';
      loginBtn.setAttribute('href', './cart.html');
      loginBtn.id = 'cart-btn';
    }

    if (regBtn) {
      regBtn.textContent = 'LOGOUT';
      regBtn.removeAttribute('href');
      regBtn.style.cursor = 'pointer';
      regBtn.onclick = function (e) {
        e.preventDefault();
        if (__API) {
          __API.request('/auth/logout', { method: 'POST', auth: true })
            .then(function () {
               try { __API.clearToken(); } catch (err) {}
               try { showToast('Logged out', 'success'); } catch (err) {}
               setTimeout(function () { window.location.reload(); }, 4200);
            })
            .catch(function (err) {
              console.error('Logout failed', err);
              try { __API.clearToken(); } catch (err) {}
              try { showToast('Logged out (local)', 'info'); } catch (e) {}
              setTimeout(function () { window.location.reload(); }, 4200);
            });
        } else {
          try { window.localStorage.removeItem('bm_token'); } catch (e) {}
          window.location.reload();
        }
      };
    }
  } else {
    if (loginBtn) {
      loginBtn.textContent = 'LOGIN';
      loginBtn.setAttribute('href', './login.html');
      loginBtn.id = 'login-btn';
    }
    if (regBtn) {
      regBtn.textContent = 'REGISTER';
      regBtn.setAttribute('href', './register.html');
      regBtn.id = 'reg-btn';
      regBtn.onclick = null;
    }
  }
}

document.addEventListener('DOMContentLoaded', updateAuthNavbar);
document.addEventListener('auth-changed', updateAuthNavbar);
