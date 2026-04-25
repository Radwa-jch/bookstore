async function register_f(e) {
  if (e && e.preventDefault) e.preventDefault();
  var ema1 = document.getElementById("ema").value;
  var paw1 = document.getElementById("pwd2").value;
  var re1 = document.getElementById("re_pwd").value;
  var ag1 = document.getElementById("n_age").value;
  // NEW CODING
  var role = document.getElementById("user_type").value; 
  // END CODING
  if (
    ema1.length == 0 ||
    paw1.length == 0 ||
    re1.length == 0 ||
    ag1.length == 0
  ) {
    alert("Some fields are empty");
    return;
  }

  if (paw1 != re1) {
    alert("password must be same");
    return;
  }

  try {
    const submitBtn = document.getElementById('sub_n1');
    if (submitBtn) submitBtn.disabled = true;
    const res = await __API.request('/auth/register', { method: 'POST', body: { email: ema1, password: paw1, birthday: ag1 ,  role: role} });
    __API.setToken(res.token);
    try { showToast('Registration successful', 'success'); } catch (e) {}
    window.setTimeout(() => {
      window.location = './index.html';
    }, 4200);
  } catch (err) {
    console.error(err);
    alert('Registration failed: ' + (err.body || err.message));
    const submitBtn = document.getElementById('sub_n1');
    if (submitBtn) submitBtn.disabled = false;
  }
}
