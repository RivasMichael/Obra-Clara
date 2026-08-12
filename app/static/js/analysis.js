const form = document.querySelector('#analysis-form');
const textarea = document.querySelector('#technical-text');
const counter = document.querySelector('#counter');
const errorBox = document.querySelector('#form-error');
const result = document.querySelector('#analysis-result');
textarea.addEventListener('input', () => counter.textContent = `${textarea.value.length} / 8,000`);
document.querySelector('#load-example').addEventListener('click', () => {
  textarea.value = 'La obra se encuentra paralizada debido a una interferencia técnica registrada. Se encuentra pendiente la evaluación del expediente y la actualización del cronograma.';
  textarea.dispatchEvent(new Event('input')); textarea.focus();
});
form.addEventListener('submit', async (event) => {
  event.preventDefault(); errorBox.textContent = ''; result.classList.add('d-none');
  const text = textarea.value.trim();
  if (text.length < 30 || text.length > 8000) { errorBox.textContent = 'El texto debe contener entre 30 y 8,000 caracteres.'; return; }
  const button = form.querySelector('button[type=submit]'); button.disabled = true;
  button.querySelector('.normal-label').classList.add('d-none'); button.querySelector('.loading-label').classList.remove('d-none');
  try {
    const response = await fetch('/api/analizar', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({texto:text})});
    const data = await response.json(); if (!response.ok) throw new Error(data.error || 'No se pudo completar el análisis.');
    const r = data.resultado; document.querySelector('#r-estado').textContent=r.estado_identificado; document.querySelector('#r-causa').textContent=r.causa_registrada; document.querySelector('#r-accion').textContent=r.accion_pendiente; document.querySelector('#r-evidencia').textContent=r.evidencia_textual; document.querySelector('#r-resumen').textContent=r.resumen_ciudadano;
    const mode=document.querySelector('#mode'); mode.textContent=r.modo==='real'?'Gemma':'Demostrativo'; mode.className=`badge ${r.modo==='real'?'text-bg-success':'text-bg-warning'}`; result.classList.remove('d-none'); result.scrollIntoView({behavior:'smooth'});
  } catch(error) { errorBox.textContent=error.message; }
  finally { button.disabled=false; button.querySelector('.normal-label').classList.remove('d-none'); button.querySelector('.loading-label').classList.add('d-none'); }
});
