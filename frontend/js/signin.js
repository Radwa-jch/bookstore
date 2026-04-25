async function signin_f() {
  var name1 = document.getElementById("f_name").value;
  var pwd1 = document.getElementById("n_pwd").value;
  if (name1.length == 0 || pwd1.length == 0) {
    alert("Some fields are empty!");
    return;
  }

  try { 
    const res = await __API.request('/auth/login', { method: 'POST', body: { email: name1, password: pwd1 } });
    __API.setToken(res.token);

    // NEW CODING

 
    console.log(res);
    console.log("ROLE = ", res.user.role);
    
   

 if (res.user.role === 'admin') {
  window.location = './index_admin.html';
 } else {
  window.location = './index.html';
}
// END CODING
    
    // window.setTimeout(() => {
    // window.location = './index.html';
    // }, 100);

  } catch (err) {
    console.error(err);
    alert('Login failed: ' + (err.body || err.message));
  }
}


