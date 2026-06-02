const importForm = document.getElementById('import-form');
const importResult = document.getElementById('import-result');
const questionBody = document.getElementById('question-body');
const loadQuestionsBtn = document.getElementById('load-questions');
const editForm = document.getElementById('edit-form');
const editResult = document.getElementById('edit-result');
const generateTestBtn = document.getElementById('generate-test');
const testOutput = document.getElementById('test-output');
const solutionOutput = document.getElementById('solution-output');

let questionCache = [];

async function fetchQuestions() {
  const fachgebiet = document.getElementById('filter-fachgebiet').value;
  const search = document.getElementById('search').value.trim();
  const params = new URLSearchParams();
  if (fachgebiet) params.append('fachgebiet', fachgebiet);
  if (search) params.append('search', search);

  const response = await fetch(`/api/questions?${params.toString()}`);
  if (!response.ok) {
    alert('Fehler beim Laden der Fragen');
    return;
  }

  questionCache = await response.json();
  renderQuestions();
}

function renderQuestions() {
  questionBody.innerHTML = '';
  for (const question of questionCache) {
    const tr = document.createElement('tr');
    tr.innerHTML = `
      <td>${question.id}</td>
      <td>${question.fachgebiet}</td>
      <td>${question.frage}</td>
      <td>${question.richtige_option}</td>
      <td><button data-id="${question.id}" class="edit-btn">Bearbeiten</button></td>
    `;
    questionBody.appendChild(tr);
  }

  document.querySelectorAll('.edit-btn').forEach((button) => {
    button.addEventListener('click', () => fillEditForm(Number(button.dataset.id)));
  });
}

function fillEditForm(id) {
  const question = questionCache.find((item) => item.id === id);
  if (!question) return;

  document.getElementById('edit-id').value = question.id;
  document.getElementById('edit-fachgebiet').value = question.fachgebiet;
  document.getElementById('edit-frage').value = question.frage;
  document.getElementById('edit-a').value = question.option_a;
  document.getElementById('edit-b').value = question.option_b;
  document.getElementById('edit-c').value = question.option_c;
  document.getElementById('edit-d').value = question.option_d;
  document.getElementById('edit-richtig').value = question.richtige_option;
  document.getElementById('edit-erklaerung').value = question.erklaerung ?? '';
}

importForm.addEventListener('submit', async (event) => {
  event.preventDefault();
  const fileInput = document.getElementById('xlsx-file');
  const replaceExisting = document.getElementById('replace-existing').checked;

  if (!fileInput.files || fileInput.files.length === 0) {
    importResult.textContent = 'Bitte eine Datei auswählen.';
    return;
  }

  const formData = new FormData();
  formData.append('file', fileInput.files[0]);
  formData.append('replace_existing', replaceExisting ? 'true' : 'false');

  const response = await fetch('/api/import/xlsx', {
    method: 'POST',
    body: formData,
  });

  const payload = await response.json();
  if (!response.ok) {
    importResult.textContent = `Import fehlgeschlagen: ${payload.detail ?? 'Unbekannter Fehler'}`;
    return;
  }

  importResult.textContent = `Import erfolgreich: ${payload.imported} importiert, ${payload.skipped} übersprungen.`;
  await fetchQuestions();
});

loadQuestionsBtn.addEventListener('click', async () => {
  await fetchQuestions();
});

editForm.addEventListener('submit', async (event) => {
  event.preventDefault();
  const id = document.getElementById('edit-id').value;

  const body = {
    fachgebiet: Number(document.getElementById('edit-fachgebiet').value),
    frage: document.getElementById('edit-frage').value.trim(),
    option_a: document.getElementById('edit-a').value.trim(),
    option_b: document.getElementById('edit-b').value.trim(),
    option_c: document.getElementById('edit-c').value.trim(),
    option_d: document.getElementById('edit-d').value.trim(),
    richtige_option: document.getElementById('edit-richtig').value.trim().toUpperCase(),
    erklaerung: document.getElementById('edit-erklaerung').value.trim() || null,
  };

  const response = await fetch(`/api/questions/${id}`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  });

  const payload = await response.json();
  if (!response.ok) {
    editResult.textContent = `Speichern fehlgeschlagen: ${payload.detail ?? 'Unbekannter Fehler'}`;
    return;
  }

  editResult.textContent = `Frage ${payload.id} gespeichert.`;
  await fetchQuestions();
});

generateTestBtn.addEventListener('click', async () => {
  const response = await fetch('/api/tests/generate', { method: 'POST' });
  const payload = await response.json();

  if (!response.ok) {
    testOutput.textContent = `Fehler: ${payload.detail ?? 'Unbekannter Fehler'}`;
    solutionOutput.textContent = '';
    return;
  }

  testOutput.textContent = payload.questions
    .map((question) => {
      return `${question.position}. [FG ${question.fachgebiet}] ${question.frage}\nA) ${question.option_a}\nB) ${question.option_b}\nC) ${question.option_c}\nD) ${question.option_d}`;
    })
    .join('\n\n');

  const solutionResponse = await fetch(`/api/tests/${payload.test_id}/solution`);
  const solutionPayload = await solutionResponse.json();
  if (!solutionResponse.ok) {
    solutionOutput.textContent = `Lösung konnte nicht geladen werden: ${solutionPayload.detail ?? 'Fehler'}`;
    return;
  }

  solutionOutput.textContent = solutionPayload.answers
    .map((answer) => `${answer.position}. Frage-ID ${answer.question_id}: ${answer.richtige_option}`)
    .join('\n');
});

fetchQuestions();
