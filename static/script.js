const selectedSkills = new Set();
const chips = document.querySelectorAll('.skill-chip');
const countLabel = document.getElementById('skill-count');
const runBtn = document.getElementById('run-btn');
const resultsEl = document.getElementById('results');
const pipelineSteps = document.querySelectorAll('.pipeline-step');

chips.forEach(chip => {
  chip.addEventListener('click', () => {
    const skill = chip.dataset.skill;
    if (selectedSkills.has(skill)) {
      selectedSkills.delete(skill);
      chip.classList.remove('selected');
    } else {
      selectedSkills.add(skill);
      chip.classList.add('selected');
    }
    countLabel.textContent = `${selectedSkills.size} selected`;
  });
});

async function animatePipeline() {
  for (const step of pipelineSteps) {
    step.classList.add('active');
    await new Promise(r => setTimeout(r, 260));
  }
}

function resetPipeline() {
  pipelineSteps.forEach(s => s.classList.remove('active'));
}

runBtn.addEventListener('click', async () => {
  if (selectedSkills.size === 0) {
    resultsEl.innerHTML = `<div class="cold-start-banner">Select at least one skill to run the engine.</div>`;
    return;
  }

  runBtn.disabled = true;
  runBtn.querySelector('span').textContent = 'Running...';
  resultsEl.innerHTML = '';
  resetPipeline();

  await animatePipeline();

  const res = await fetch('/recommend', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ skills: Array.from(selectedSkills), top_n: 3 })
  });
  const data = await res.json();

  runBtn.disabled = false;
  runBtn.querySelector('span').textContent = 'Run Matching Engine';

  resultsEl.innerHTML = '';

  if (data.cold_start) {
    const banner = document.createElement('div');
    banner.className = 'cold-start-banner';
    banner.textContent = '⚠ ' + data.message;
    resultsEl.appendChild(banner);
  }

  data.results.forEach((r, i) => {
    const card = document.createElement('div');
    card.className = 'result-card';
    card.style.animationDelay = `${i * 0.08}s`;

    const skillTags = (r.all_skills || []).map(s => {
      const isMatched = r.matched_skills && r.matched_skills.includes(s);
      return `<span class="skill-tag ${isMatched ? 'matched' : ''}">${s}</span>`;
    }).join('');

    card.innerHTML = `
      <div class="result-left">
        <div class="result-rank">RANK ${i + 1}</div>
        <div class="result-role">${r.job_role}</div>
        <div class="result-skills">${skillTags}</div>
      </div>
      <div class="result-score">
        ${r.score !== null ? r.score + '%' : '—'}
        <div class="result-score-label">MATCH SCORE</div>
      </div>
    `;
    resultsEl.appendChild(card);
  });

  setTimeout(resetPipeline, 1200);
});
