document.addEventListener('DOMContentLoaded', function () {
  const form = document.getElementById('generate-form');
  if (!form) return;

  form.addEventListener('submit', async function (e) {
    e.preventDefault();
    const text = document.getElementById('text').value;
    if (!text.trim()) {
      alert('請輸入內容');
      return;
    }

    try {
      const resp = await fetch('/api/generate/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text }),
      });
      if (!resp.ok) {
        const err = await resp.json();
        alert('伺服器錯誤: ' + (err.error || resp.status));
        return;
      }
      const data = await resp.json();
      document.getElementById('res-subject').textContent = data.subject;
      const descDiv = document.getElementById('res-descriptions');
      descDiv.innerHTML = '';
      (data.description || []).forEach(p => {
        const pEl = document.createElement('p');
        pEl.textContent = p;
        descDiv.appendChild(pEl);
      });
      // show result and export links
      document.getElementById('result').style.display = '';
      document.getElementById('download-pdf').href = '/api/export/' + data.id + '/?format=pdf';
      document.getElementById('download-docx').href = '/api/export/' + data.id + '/?format=docx&template=' + encodeURIComponent('/path/to/template.docx');
    } catch (err) {
      alert('發生錯誤: ' + err.message);
    }
  });
});
