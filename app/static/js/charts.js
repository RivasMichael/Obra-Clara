const canvas = document.querySelector('#avanceChart');
if (canvas && window.Chart) new Chart(canvas, {type:'bar', data:{labels:['Programado','Ejecutado'],datasets:[{label:'Avance (%)',data:[Number(canvas.dataset.programado),Number(canvas.dataset.ejecutado)],backgroundColor:['#9db3c7','#18a27b']}]},options:{responsive:true,scales:{y:{beginAtZero:true,max:100}},plugins:{legend:{display:false}}}});
