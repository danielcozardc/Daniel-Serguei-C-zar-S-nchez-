// Menú móvil
const t=document.querySelector('.nav-toggle'),n=document.getElementById('nav');
if(t&&n){
  t.addEventListener('click',()=>{const o=n.classList.toggle('open');t.setAttribute('aria-expanded',o);t.setAttribute('aria-label',o?'Cerrar menú':'Abrir menú')});
  n.querySelectorAll('a').forEach(a=>a.addEventListener('click',()=>{n.classList.remove('open');t.setAttribute('aria-expanded',false);t.setAttribute('aria-label','Abrir menú')}));
}

// Formulario (Netlify Forms): envío sin recargar con mensajes de éxito/error.
// Sin JS, el formulario se envía igual y Netlify redirige a gracias.html.
const f=document.getElementById('form-boceto');
if(f){
  const ok=f.querySelector('.form-ok'),err=f.querySelector('.form-err'),btn=f.querySelector('button[type="submit"]');
  f.addEventListener('submit',e=>{
    e.preventDefault();
    ok.hidden=true;err.hidden=true;btn.disabled=true;
    fetch('/',{method:'POST',headers:{'Content-Type':'application/x-www-form-urlencoded'},body:new URLSearchParams(new FormData(f)).toString()})
      .then(r=>{if(!r.ok)throw new Error(r.status);f.reset();ok.hidden=false;ok.scrollIntoView({block:'nearest'})})
      .catch(()=>{err.hidden=false})
      .finally(()=>{btn.disabled=false});
  });
}
