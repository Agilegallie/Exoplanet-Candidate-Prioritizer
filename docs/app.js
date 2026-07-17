document.addEventListener('DOMContentLoaded', () => {
  initCountdown();
  initPrioritizer();
  initApiSandbox();
});

/* ==========================================================================
   1. Roman Launch Countdown Timer
   ========================================================================== */
function initCountdown() {
  const launchDate = new Date('August 30, 2026 00:00:00 UTC').getTime();

  function updateTimer() {
    const now = new Date().getTime();
    const distance = launchDate - now;

    if (distance < 0) {
      document.getElementById('countdown').innerHTML = "<div class='countdown-title'>🎉 NANCY GRACE ROMAN HAS LAUNCHED!</div>";
      return;
    }

    const days = Math.floor(distance / (1000 * 60 * 60 * 24));
    const hours = Math.floor((distance % (1000 * 60 * 60 * 24)) / (1000 * 60 * 60));
    const minutes = Math.floor((distance % (1000 * 60 * 60)) / (1000 * 60));
    const seconds = Math.floor((distance % (1000 * 60)) / 1000);

    document.getElementById('days').textContent = String(days).padStart(2, '0');
    document.getElementById('hours').textContent = String(hours).padStart(2, '0');
    document.getElementById('minutes').textContent = String(minutes).padStart(2, '0');
    document.getElementById('seconds').textContent = String(seconds).padStart(2, '0');
  }

  updateTimer();
  setInterval(updateTimer, 1000);
}

/* ==========================================================================
   2. Interactive Search & Vetting Widget
   ========================================================================== */
const TARGET_DATABASE = {
  toi700: {
    name: 'TOI-700 d',
    classification: 'Habitable Zone Planet',
    radius: '1.19 R_Earth',
    snr: '28.4 dB',
    habitability: '92.0%',
    confidence: '99.8%',
    priority: 'HIGH',
    score: 94,
    color: '#00ff66',
    narrative: 'Target is a rocky, Earth-sized candidate orbiting in the habitable zone of an M-dwarf host star. Transit signals fit perfectly with BLS periodic templates. Stellar activity is low. Highly recommended for targeted SETI radio and optical scans due to low stellar wind and liquid water potential.',
    lcType: 'clean-transit'
  },
  tic150: {
    name: 'TIC 150428135',
    classification: 'Eclipsing Binary Companion',
    radius: '14.5 R_Earth',
    snr: '65.2 dB',
    habitability: '1.5%',
    confidence: '99.2%',
    priority: 'LOW',
    score: 5,
    color: '#ec38bc',
    narrative: 'Signal shows alternating primary and secondary eclipses. Estimated radius indicates a massive stellar companion rather than a planet. Vetted as Eclipsing Binary. Deprioritized for SETI biosegment listening programs.',
    lcType: 'binary-transit'
  },
  kepler22: {
    name: 'Kepler-22 b',
    classification: 'Super-Earth / Ocean World',
    radius: '2.40 R_Earth',
    snr: '35.1 dB',
    habitability: '78.4%',
    confidence: '98.5%',
    priority: 'MEDIUM',
    score: 76,
    color: '#00f2fe',
    narrative: 'Target is a Super-Earth in the habitable zone of a G-type Sun-like host star. Radius indicates a gas-dwarf or ocean-world structure. Moderate priority for SETI scans due to potential liquid water ocean, though gaseous envelope may be thick.',
    lcType: 'moderate-transit'
  },
  noisy: {
    name: 'TIC 27281075',
    classification: 'Instrumental Noise / Jitter',
    radius: '0.2 R_Earth',
    snr: '3.5 dB',
    habitability: '0.0%',
    confidence: '82.4%',
    priority: 'LOW',
    score: 1,
    color: '#8a84a6',
    narrative: 'Vetting detects high-frequency random fluctuations with no stable periodic BLS fit. Identified as instrumental jitter or stellar scintillation. Discarded from SETI scan candidates.',
    lcType: 'noise'
  }
};

function initPrioritizer() {
  const searchInput = document.getElementById('tic-search-input');
  const searchBtn = document.getElementById('tic-search-btn');
  const presets = document.querySelectorAll('.preset-tag');
  
  const lcCanvas = document.getElementById('lc-plot-canvas');
  const ctx = lcCanvas.getContext('2d');

  // Elements to update
  const radiusEl = document.getElementById('val-radius');
  const snrEl = document.getElementById('val-snr');
  const habitabilityEl = document.getElementById('val-habitability');
  const confidenceEl = document.getElementById('val-confidence');
  
  const ringEl = document.getElementById('priority-ring');
  const priorityTextEl = document.getElementById('priority-text');
  
  const targetNameEl = document.getElementById('target-name-display');
  const classEl = document.getElementById('class-display');
  const scoreEl = document.getElementById('score-display');
  const narrativeEl = document.getElementById('narrative-text');
  const statusEl = document.getElementById('lc-status');

  let currentTarget = TARGET_DATABASE.toi700;

  function resizePlot() {
    lcCanvas.width = lcCanvas.clientWidth * window.devicePixelRatio;
    lcCanvas.height = lcCanvas.clientHeight * window.devicePixelRatio;
    lcCanvas.getContext('2d').scale(window.devicePixelRatio, window.devicePixelRatio);
    drawLightCurve();
  }

  window.addEventListener('resize', resizePlot);
  setTimeout(resizePlot, 100);

  // Switch Target Function
  function switchTarget(data) {
    currentTarget = data;
    
    // Update labels
    radiusEl.innerHTML = data.radius.replace('R_Earth', 'R<sub>&oplus;</sub>');
    snrEl.textContent = data.snr;
    habitabilityEl.textContent = data.habitability;
    confidenceEl.textContent = data.confidence;
    priorityTextEl.textContent = data.priority;
    targetNameEl.textContent = data.name;
    classEl.textContent = data.classification;
    scoreEl.textContent = `${data.score}/100`;
    narrativeEl.textContent = data.narrative;
    statusEl.textContent = data.lcType === 'noise' ? 'Noisy Scatter' : 'BLS Orbit Match';
    
    // Update gauge ring
    const radius = 40;
    const circumference = 2 * Math.PI * radius; // 251.2
    const offset = circumference * (1 - (data.score / 100));
    ringEl.style.strokeDashoffset = offset;
    
    // Update gauge colors
    ringEl.style.stroke = data.color;
    priorityTextEl.style.color = data.color;
    
    if (data.priority === 'HIGH') {
      habitabilityEl.className = 'param-val text-neon';
    } else if (data.priority === 'MEDIUM') {
      habitabilityEl.className = 'param-val';
      habitabilityEl.style.color = '#00f2fe';
    } else {
      habitabilityEl.className = 'param-val';
      habitabilityEl.style.color = data.color;
    }

    drawLightCurve();
  }

  // Draw light curve profile on canvas
  function drawLightCurve() {
    const w = lcCanvas.width / window.devicePixelRatio;
    const h = lcCanvas.height / window.devicePixelRatio;
    
    ctx.clearRect(0, 0, w, h);

    // Grid lines
    ctx.strokeStyle = 'rgba(255, 255, 255, 0.03)';
    ctx.lineWidth = 1;
    for (let i = 1; i < 4; i++) {
      const yVal = (h / 4) * i;
      ctx.beginPath();
      ctx.moveTo(0, yVal);
      ctx.lineTo(w, yVal);
      ctx.stroke();
    }

    // Generate scatter data points (reproducible seed-like randoms)
    let seed = 42;
    function random() {
      const x = Math.sin(seed++) * 10000;
      return x - Math.floor(x);
    }

    ctx.fillStyle = 'rgba(255, 255, 255, 0.2)';
    const pointsCount = 120;
    const points = [];

    // Calculate transit profile function
    function getTransitDepth(xRatio) {
      const type = currentTarget.lcType;
      
      if (type === 'clean-transit') {
        if (xRatio > 0.4 && xRatio < 0.6) {
          return 0.15; // Clean dip
        }
      } else if (type === 'binary-transit') {
        if (xRatio > 0.15 && xRatio < 0.3) {
          return 0.28; // Deep primary eclipse
        }
        if (xRatio > 0.65 && xRatio < 0.8) {
          return 0.07; // Shallow secondary eclipse
        }
      } else if (type === 'moderate-transit') {
        if (xRatio > 0.38 && xRatio < 0.62) {
          return 0.08; // Shallow Super-Earth transit
        }
      }
      return 0.0;
    }

    // Generate points
    for (let i = 0; i < pointsCount; i++) {
      const xRatio = i / pointsCount;
      const noise = (random() - 0.5) * (currentTarget.lcType === 'noise' ? 0.22 : 0.03);
      const dip = getTransitDepth(xRatio);
      const yRatio = 0.5 + dip + noise; // base flux at center
      
      const x = xRatio * w;
      const y = h - (yRatio * h * 0.7 + h * 0.15); // scaled
      
      points.push({ x, y });
      
      // Draw scatter dots
      ctx.beginPath();
      ctx.arc(x, y, 1.5, 0, Math.PI * 2);
      ctx.fill();
    }

    // Draw transit model fit line
    if (currentTarget.lcType !== 'noise') {
      ctx.strokeStyle = currentTarget.color;
      ctx.lineWidth = 2.5;
      ctx.beginPath();
      
      for (let i = 0; i < w; i++) {
        const xRatio = i / w;
        const dip = getTransitDepth(xRatio);
        const yRatio = 0.5 + dip;
        const y = h - (yRatio * h * 0.7 + h * 0.15);
        
        if (i === 0) {
          ctx.moveTo(0, y);
        } else {
          ctx.lineTo(i, y);
        }
      }
      ctx.stroke();
    }
  }

  // Preset button clicks
  presets.forEach(btn => {
    btn.addEventListener('click', () => {
      presets.forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      
      const key = btn.getAttribute('data-model') || btn.getAttribute('data-target');
      switchTarget(TARGET_DATABASE[key]);
    });
  });

  // Search Logic
  function handleSearch() {
    const query = searchInput.value.trim().toLowerCase();
    if (!query) return;

    // Check if query is in presets
    let matched = null;
    if (query.includes('700') || query.includes('toi700') || query.includes('d')) {
      matched = TARGET_DATABASE.toi700;
    } else if (query.includes('150') || query.includes('binary')) {
      matched = TARGET_DATABASE.tic150;
    } else if (query.includes('22') || query.includes('kepler')) {
      matched = TARGET_DATABASE.kepler22;
    } else if (query.includes('272') || query.includes('noise')) {
      matched = TARGET_DATABASE.noisy;
    }

    if (matched) {
      // Deactivate presets and highlight matching tag if applicable
      presets.forEach(b => {
        b.classList.remove('active');
        const key = b.getAttribute('data-target');
        if (TARGET_DATABASE[key] === matched) {
          b.classList.add('active');
        }
      });
      switchTarget(matched);
    } else {
      // Dynamic Mock Exoplanet Generation!
      const idStr = query.replace(/[^\w\s-]/g, '').toUpperCase();
      
      // Calculate seed-like values based on query string length
      const hash = query.split('').reduce((acc, char) => acc + char.charCodeAt(0), 0);
      const isHabitable = hash % 2 === 0;
      const isLarge = hash % 3 === 0;
      
      const randRadius = (1.0 + (hash % 15) * 0.25).toFixed(2);
      const snrVal = (15 + (hash % 40)).toFixed(1);
      const confidenceVal = (85 + (hash % 15)).toFixed(1);
      const habitabilityVal = isHabitable ? (70 + (hash % 28)).toFixed(1) : (hash % 45).toFixed(1);
      
      let priority = 'LOW';
      let score = 10;
      let color = '#ec38bc';
      
      if (isHabitable) {
        if (parseFloat(randRadius) < 2.0) {
          priority = 'HIGH';
          score = 80 + (hash % 19);
          color = '#00ff66';
        } else {
          priority = 'MEDIUM';
          score = 55 + (hash % 20);
          color = '#00f2fe';
        }
      } else {
        score = 5 + (hash % 40);
        color = score > 30 ? '#00f2fe' : '#ec38bc';
        priority = score > 30 ? 'MEDIUM' : 'LOW';
      }

      const mockData = {
        name: idStr.startsWith('TIC') || idStr.startsWith('TOI') || idStr.startsWith('KEPLER') ? idStr : `TIC ${hash}042`,
        classification: isHabitable ? (parseFloat(randRadius) < 1.5 ? 'Habitable Earth-like Planet' : 'Habitable Ocean World') : (isLarge ? 'Gas Giant / Jovian Companion' : 'Hot Sub-Neptune / Lava Planet'),
        radius: `${randRadius} R_Earth`,
        snr: `${snrVal} dB`,
        habitability: `${habitabilityVal}%`,
        confidence: `${confidenceVal}%`,
        priority: priority,
        score: score,
        color: color,
        narrative: `Dynamically analyzed custom target ${idStr.toUpperCase()}. Transit verification pipeline detects a periodic signal with ${confidenceVal}% ML confidence. Incident stellar flux estimates place this planet ${isHabitable ? 'within' : 'outside'} the habitable zone boundary of its host star. Vetted as a ${priority}-priority candidate for SETI listening priority list.`,
        lcType: isLarge ? 'binary-transit' : 'clean-transit'
      };

      // Unhighlight presets
      presets.forEach(b => b.classList.remove('active'));
      switchTarget(mockData);
    }
  }

  searchBtn.addEventListener('click', handleSearch);
  searchInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') handleSearch();
  });

  // Init
  switchTarget(TARGET_DATABASE.toi700);
}

/* ==========================================================================
   3. Developer API Sandbox
   ========================================================================== */
const API_DATA = {
  analyze: {
    desc: 'Runs transit searches, estimates planetary radius, computes habitable zone boundaries, scores SETI priorities, and creates the narrative vetting log.',
    response: `{
  "status": "success",
  "tic_id": "TOI-700",
  "results": {
    "period_days": 37.426,
    "depth_ppm": 1200,
    "estimated_radius_r_earth": 1.19,
    "habitability_score": 0.920,
    "vetting_score": 0.998,
    "seti_priority": "HIGH",
    "seti_rank_score": 94,
    "narrative": "Target is a rocky, Earth-sized candidate orbiting in the habitable zone..."
  }
}`
  },
  plot: {
    desc: 'Generates folded light curve plots in canvas formats or returns array sequences of folded phase and relative flux points for chart rendering.',
    response: `{
  "status": "success",
  "tic_id": "TOI-700",
  "plot_format": "canvas_points",
  "data_points": [
    {"phase": -0.098, "relative_flux": 1.0004},
    {"phase": -0.051, "relative_flux": 0.9984},
    {"phase": 0.002, "relative_flux": 0.9854},
    {"phase": 0.052, "relative_flux": 0.9981},
    {"phase": 0.099, "relative_flux": 1.0002}
  ],
  "bls_model_fit": {
    "transit_depth_ppm": 1200,
    "duration_hours": 2.45
  }
}`
  },
  featured: {
    desc: 'Lists predefined target catalogs containing high-priority habitable-zone exoplanets and reference binary models for benchmarking.',
    response: `{
  "status": "success",
  "count": 4,
  "targets": [
    {
      "tic_id": "TOI-700",
      "name": "TOI-700 d",
      "type": "Habitable Zone Planet",
      "priority": "HIGH"
    },
    {
      "tic_id": "TIC_150428135",
      "name": "TIC 150428135",
      "type": "Eclipsing Binary",
      "priority": "LOW"
    },
    {
      "tic_id": "Kepler-22",
      "name": "Kepler-22 b",
      "type": "Super-Earth",
      "priority": "MEDIUM"
    }
  ]
}`
  }
};

function initApiSandbox() {
  const tabs = document.querySelectorAll('.api-endpoint-btn');
  const triggerBtn = document.getElementById('api-trigger-btn');
  const apiDesc = document.getElementById('api-description');
  const consoleCode = document.getElementById('api-response-code');

  let activeEndpoint = 'analyze';

  tabs.forEach(tab => {
    tab.addEventListener('click', () => {
      tabs.forEach(t => t.classList.remove('active'));
      tab.classList.add('active');

      activeEndpoint = tab.getAttribute('data-endpoint');
      apiDesc.textContent = API_DATA[activeEndpoint].desc;
      
      // Reset console with placeholder
      consoleCode.textContent = '// Click "Send Request" to trigger endpoint';
      consoleCode.style.color = '#8a84a6';
    });
  });

  triggerBtn.addEventListener('click', () => {
    consoleCode.textContent = '// Fetching from microservice...';
    consoleCode.style.color = '#00f2fe';
    
    setTimeout(() => {
      consoleCode.textContent = API_DATA[activeEndpoint].response;
      consoleCode.style.color = '#a5e844';
    }, 450);
  });
}
