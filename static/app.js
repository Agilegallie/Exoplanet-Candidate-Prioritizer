const state = {
  mode: "tess",
  currentView: "global",
  tessQuery: "",
  archiveIndex: 0,
  archiveCandidates: [],
};

const els = {
  statMode: document.getElementById("statMode"),
  statPriority: document.getElementById("statPriority"),
  candidateTitle: document.getElementById("candidateTitle"),
  candidateMeta: document.getElementById("candidateMeta"),
  scoreGrid: document.getElementById("scoreGrid"),
  plotImage: document.getElementById("plotImage"),
  plotPlaceholder: document.getElementById("plotPlaceholder"),
  plotLoading: document.getElementById("plotLoading"),
  narrative: document.getElementById("narrative"),
  shapSection: document.getElementById("shapSection"),
  shapTable: document.querySelector("#shapTable tbody"),
  tessMetrics: document.getElementById("tessMetrics"),
  tessMetricGrid: document.getElementById("tessMetricGrid"),
  archiveList: document.getElementById("archiveList"),
  archiveNav: document.getElementById("archiveNav"),
  tessHint: document.getElementById("tessHint"),
  tessSearchForm: document.getElementById("tessSearchForm"),
  tessQuery: document.getElementById("tessQuery"),
  featuredChips: document.getElementById("featuredChips"),
  prevBtn: document.getElementById("prevBtn"),
  nextBtn: document.getElementById("nextBtn"),
};

function renderScoreCards(metadata, habitability) {
  els.scoreGrid.innerHTML = `
    <div class="score-card"><span>Transit confidence</span><strong>${(habitability.transit_confidence * 100).toFixed(1)}%</strong></div>
    <div class="score-card"><span>Habitability index</span><strong>${habitability.habitability_index}</strong></div>
    <div class="score-card"><span>SETI priority</span><strong>${habitability.seti_priority}</strong></div>
    <div class="score-card"><span>HZ status</span><strong>${habitability.hz_status.replaceAll("_", " ")}</strong></div>
    <div class="score-card"><span>Planet type</span><strong>${habitability.planet_type.replaceAll("_", " ")}</strong></div>
    <div class="score-card"><span>Orbital distance</span><strong>${habitability.orbital_distance_au} AU</strong></div>
    <div class="score-card"><span>Stellar Teff</span><strong>${metadata.stellar_teff_k} K</strong></div>
    <div class="score-card"><span>Planet radius</span><strong>${metadata.planet_radius_rearth} R⊕</strong></div>
  `;
  els.statPriority.textContent = habitability.seti_priority;
}

function setPlotLoading(isLoading) {
  els.plotLoading.classList.toggle("hidden", !isLoading);
  if (isLoading) els.plotPlaceholder.classList.add("hidden");
}

async function loadTessPlot(query, view) {
  setPlotLoading(true);
  const response = await fetch(`/api/tess/plot?q=${encodeURIComponent(query)}&view=${view}`);
  setPlotLoading(false);
  if (!response.ok) {
    const err = await response.json();
    throw new Error(err.detail || "Failed to load TESS plot");
  }
  const data = await response.json();
  els.plotImage.src = `data:image/png;base64,${data.image_base64}`;
  els.plotImage.classList.remove("hidden");
  els.plotPlaceholder.classList.add("hidden");
}

async function analyzeTess(query) {
  state.tessQuery = query;
  els.tessQuery.value = query;
  setPlotLoading(true);
  els.narrative.textContent = "Fetching TESS data from MAST and running transit detection…";

  const response = await fetch(`/api/tess/analyze?q=${encodeURIComponent(query)}`);
  setPlotLoading(false);
  if (!response.ok) {
    const err = await response.json();
    els.narrative.textContent = err.detail || "TESS analysis failed.";
    return;
  }

  const data = await response.json();
  els.candidateTitle.textContent = `${data.target_name} · TIC ${data.tic_id}`;
  els.candidateMeta.textContent = `${data.sectors_observed.length} sectors · P=${data.detected_period_days} d · BLS SNR ${data.bls_snr}`;
  renderScoreCards(data.metadata, data.habitability);
  els.narrative.textContent = data.narrative;

  els.tessMetrics.classList.remove("hidden");
  els.tessMetricGrid.innerHTML = `
    <div class="score-card"><span>BLS period</span><strong>${data.detected_period_days} d</strong></div>
    <div class="score-card"><span>BLS SNR</span><strong>${data.bls_snr}</strong></div>
    <div class="score-card"><span>Transit depth</span><strong>${data.transit_depth_ppm} ppm</strong></div>
    <div class="score-card"><span>Est. radius</span><strong>${data.estimated_radius_rearth} R⊕</strong></div>
  `;

  await loadTessPlot(query, state.currentView);
}

async function loadArchivePlot(index, view) {
  setPlotLoading(true);
  const response = await fetch(`/api/archive/candidates/${index}/plot?view=${view}`);
  setPlotLoading(false);
  if (!response.ok) throw new Error("Failed to load plot");
  const data = await response.json();
  els.plotImage.src = `data:image/png;base64,${data.image_base64}`;
  els.plotImage.classList.remove("hidden");
  els.plotPlaceholder.classList.add("hidden");
}

async function selectArchiveCandidate(index) {
  state.archiveIndex = index;
  const response = await fetch(`/api/archive/candidates/${index}`);
  if (!response.ok) throw new Error("Failed to load archive candidate");
  const data = await response.json();

  els.candidateTitle.textContent = `${data.metadata.name} · Case ${data.index}`;
  els.candidateMeta.textContent = `${data.metadata.tic_id || "TIC —"} · P=${data.metadata.orbital_period_days} d`;
  renderScoreCards(data.metadata, data.habitability);
  els.narrative.textContent = data.narrative;
  els.shapTable.innerHTML = data.shap_features
    .map((f) => `<tr><td>${f.feature}</td><td>${f.value.toFixed(4)}</td></tr>`)
    .join("");

  els.prevBtn.disabled = index <= 0;
  els.nextBtn.disabled = index >= data.total_cases - 1;
  renderArchiveList();
  await loadArchivePlot(index, state.currentView);
}

function renderArchiveList() {
  els.archiveList.innerHTML = state.archiveCandidates
    .map(
      (item) => `
      <button class="candidate-item ${item.index === state.archiveIndex ? "active" : ""}" data-index="${item.index}">
        <div class="candidate-item-top">
          <h3>${item.name}</h3>
          <span class="badge ${item.seti_priority}">${item.seti_priority}</span>
        </div>
        <p>Habitability ${item.habitability_index} · ${(item.transit_confidence * 100).toFixed(1)}% transit</p>
      </button>`
    )
    .join("");

  document.querySelectorAll(".candidate-item").forEach((button) => {
    button.addEventListener("click", () => selectArchiveCandidate(Number(button.dataset.index)));
  });
}

function setMode(mode) {
  state.mode = mode;
  document.querySelectorAll(".mode-btn").forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.mode === mode);
  });

  const isTess = mode === "tess";
  els.statMode.textContent = isTess ? "TESS" : "Archive";
  els.tessHint.classList.toggle("hidden", !isTess);
  els.tessSearchForm.classList.toggle("hidden", !isTess);
  els.featuredChips.classList.toggle("hidden", !isTess);
  els.archiveList.classList.toggle("hidden", isTess);
  els.archiveNav.classList.toggle("hidden", isTess);
  els.shapSection.classList.toggle("hidden", isTess);
  els.tessMetrics.classList.toggle("hidden", !isTess || !state.tessQuery);
  document.querySelector(".shap-tab").classList.toggle("hidden", isTess);

  if (isTess && state.currentView === "shap") {
    state.currentView = "global";
    document.querySelectorAll(".tab").forEach((tab) => {
      tab.classList.toggle("active", tab.dataset.view === "global");
    });
  }

  if (!isTess && state.archiveCandidates.length > 0) {
    selectArchiveCandidate(state.archiveIndex);
  }
}

async function bootstrap() {
  const featured = await fetch("/api/tess/featured").then((r) => r.json());
  els.featuredChips.innerHTML = featured.targets
    .map((t) => `<button type="button" class="chip" data-query="${t.label}">${t.label}</button>`)
    .join("");
  document.querySelectorAll(".chip").forEach((chip) => {
    chip.addEventListener("click", () => analyzeTess(chip.dataset.query));
  });

  const archive = await fetch("/api/archive/candidates").then((r) => r.json());
  state.archiveCandidates = archive.candidates;
  renderArchiveList();
}

els.tessSearchForm.addEventListener("submit", (event) => {
  event.preventDefault();
  const query = els.tessQuery.value.trim();
  if (query) analyzeTess(query);
});

els.prevBtn.addEventListener("click", () => selectArchiveCandidate(state.archiveIndex - 1));
els.nextBtn.addEventListener("click", () => selectArchiveCandidate(state.archiveIndex + 1));

document.querySelectorAll(".mode-btn").forEach((btn) => {
  btn.addEventListener("click", () => setMode(btn.dataset.mode));
});

document.querySelectorAll(".tab").forEach((tab) => {
  tab.addEventListener("click", async () => {
    document.querySelectorAll(".tab").forEach((node) => node.classList.remove("active"));
    tab.classList.add("active");
    state.currentView = tab.dataset.view;

    if (state.mode === "tess" && state.tessQuery) {
      await loadTessPlot(state.tessQuery, state.currentView);
    } else if (state.mode === "archive") {
      await loadArchivePlot(state.archiveIndex, state.currentView);
    }
  });
});

bootstrap().catch((error) => {
  console.error(error);
  els.narrative.textContent = "Unable to start. Run ./run.sh and refresh.";
});
