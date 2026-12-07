/**
 * SmartTrafficRL 3D Interactive Visualizer Controller
 *
 * Manages synchronized dual-viewport WebGL rendering (single WebGLRenderer using
 * setScissor/setViewport), scenario loading, 60 FPS timeline interpolation,
 * live Q-value HUD telemetry, camera presets, and Day/Night themes.
 */

import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { IntersectionWorld } from './scene_world.js';

const CAMERA_PRESETS = {
  iso: { pos: [52, 46, 52], target: [0, 0, 0] },
  top: { pos: [0.01, 96, 0.01], target: [0, 0, 0] },
  street: { pos: [26, 13, 30], target: [0, 2, 0] },
};

class SmartTraffic3DApp {
  constructor() {
    this.manifest = null;
    this.scenarioCache = new Map();
    this.currentScenarioData = null;

    this.leftKey = 'fixed';
    this.rightKey = 'dqn';
    this.scenarioKey = 'asymmetric';

    this.splitMode = true;
    this.playing = true;
    this.speed = 4.0;
    this.simTime = 0.0;
    this.autoOrbit = false;
    this.isNight = true;
    this.heatmapMode = true;
    this.lastTimestamp = performance.now();

    this._initRenderer();
    this._initWorlds();
    this._bindUI();
    this._bootstrap();
  }

  _initRenderer() {
    this.canvas = document.getElementById('webgl-canvas');
    this.renderer = new THREE.WebGLRenderer({ canvas: this.canvas, antialias: true });
    this.renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    this.renderer.shadowMap.enabled = true;
    this.renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    this.renderer.toneMapping = THREE.ACESFilmicToneMapping;
    this.renderer.toneMappingExposure = 1.1;

    this.camera = new THREE.PerspectiveCamera(45, 1, 0.5, 450);
    this.camera.position.set(...CAMERA_PRESETS.iso.pos);

    this.controls = new OrbitControls(this.camera, this.canvas);
    this.controls.enableDamping = true;
    this.controls.dampingFactor = 0.07;
    this.controls.maxPolarAngle = Math.PI / 2 - 0.06;
    this.controls.minDistance = 18;
    this.controls.maxDistance = 175;
    this.controls.target.set(...CAMERA_PRESETS.iso.target);

    window.addEventListener('resize', () => this._handleResize());
    this._handleResize();
  }

  _initWorlds() {
    this.worldLeft = new IntersectionWorld();
    this.worldRight = new IntersectionWorld();
  }

  _handleResize() {
    const w = window.innerWidth;
    const h = window.innerHeight;
    this.renderer.setSize(w, h, false);
  }

  _bindUI() {
    this.elLoading = document.getElementById('loading-overlay');
    this.elScenario = document.getElementById('scenario-select');
    this.elLeftSel = document.getElementById('left-controller');
    this.elRightSel = document.getElementById('right-controller');
    this.elWaveBanner = document.getElementById('wave-banner');
    this.elScrubber = document.getElementById('time-scrubber');
    this.elTimeReadout = document.getElementById('time-readout');
    this.elBtnPlay = document.getElementById('btn-play');
    this.elBtnReset = document.getElementById('btn-reset');
    this.elBtnSplit = document.getElementById('btn-split');
    this.elBtnTheme = document.getElementById('btn-theme');
    this.elBtnColor = document.getElementById('btn-color');
    this.elBtnOrbit = document.getElementById('btn-orbit');

    this.elScenario.addEventListener('change', async (e) => {
      await this.loadScenario(e.target.value);
    });

    this.elLeftSel.addEventListener('change', (e) => {
      this.leftKey = e.target.value;
    });

    this.elRightSel.addEventListener('change', (e) => {
      this.rightKey = e.target.value;
    });

    this.elBtnPlay.addEventListener('click', () => {
      this.playing = !this.playing;
      this.elBtnPlay.textContent = this.playing ? 'Pause' : 'Play';
      this.elBtnPlay.classList.toggle('active', this.playing);
    });

    this.elBtnReset.addEventListener('click', () => {
      this.simTime = 0.0;
      this.elScrubber.value = '0';
    });

    this.elScrubber.addEventListener('input', (e) => {
      this.simTime = parseFloat(e.target.value);
    });

    document.querySelectorAll('[data-speed]').forEach((btn) => {
      btn.addEventListener('click', () => {
        this.speed = parseFloat(btn.dataset.speed);
        document.querySelectorAll('[data-speed]').forEach((b) => b.classList.remove('active'));
        btn.classList.add('active');
      });
    });

    document.querySelectorAll('[data-cam]').forEach((btn) => {
      btn.addEventListener('click', () => {
        const preset = CAMERA_PRESETS[btn.dataset.cam];
        if (!preset) return;
        this.autoOrbit = false;
        this.elBtnOrbit.classList.remove('active');
        this.camera.position.set(...preset.pos);
        this.controls.target.set(...preset.target);
        this.controls.update();
        document.querySelectorAll('[data-cam]').forEach((b) => b.classList.remove('active'));
        btn.classList.add('active');
      });
    });

    this.elBtnOrbit.addEventListener('click', () => {
      this.autoOrbit = !this.autoOrbit;
      this.elBtnOrbit.classList.toggle('active', this.autoOrbit);
    });

    this.elBtnSplit.addEventListener('click', () => {
      this.splitMode = !this.splitMode;
      document.body.classList.toggle('single-mode', !this.splitMode);
      this.elBtnSplit.textContent = this.splitMode ? 'Split Duel' : 'Single View';
      this.elBtnSplit.classList.toggle('active', this.splitMode);
    });

    this.elBtnTheme.addEventListener('click', () => {
      this.isNight = !this.isNight;
      this.worldLeft.setTheme(this.isNight);
      this.worldRight.setTheme(this.isNight);
      this.elBtnTheme.textContent = this.isNight ? 'Night' : 'Day';
    });

    this.elBtnColor.addEventListener('click', () => {
      this.heatmapMode = !this.heatmapMode;
      this.worldLeft.setHeatmapMode(this.heatmapMode);
      this.worldRight.setHeatmapMode(this.heatmapMode);
      this.elBtnColor.textContent = this.heatmapMode ? 'Wait Heatmap' : 'City Colors';
      this.elBtnColor.classList.toggle('active', this.heatmapMode);
    });
  }

  async _bootstrap() {
    try {
      const res = await fetch('data/manifest.json');
      this.manifest = await res.json();

      // Populate scenario selector
      this.elScenario.innerHTML = '';
      for (const s of this.manifest.scenarios) {
        const opt = document.createElement('option');
        opt.value = s.key;
        opt.textContent = s.title;
        if (s.key === this.scenarioKey) opt.selected = true;
        this.elScenario.appendChild(opt);
      }

      // Populate controller selectors
      for (const [sel, defKey] of [[this.elLeftSel, this.leftKey], [this.elRightSel, this.rightKey]]) {
        sel.innerHTML = '';
        for (const c of this.manifest.controllers) {
          const opt = document.createElement('option');
          opt.value = c.key;
          opt.textContent = `${c.name} — ${c.tag}`;
          if (c.key === defKey) opt.selected = true;
          sel.appendChild(opt);
        }
      }

      await this.loadScenario(this.scenarioKey);
      this.elLoading.classList.add('hidden');
      this._animate(performance.now());
    } catch (err) {
      this.elLoading.innerHTML = `<div style="color:#fca5a5;max-width:460px;text-align:center;">
        Failed to load replay data: ${err.message}<br/><br/>
        Serve via <code>python3 -m http.server 8765</code> inside <code>SmartTrafficRL/web_3d</code>.
      </div>`;
    }
  }

  async loadScenario(key) {
    this.elLoading.classList.remove('hidden');
    this.scenarioKey = key;
    if (!this.scenarioCache.has(key)) {
      const res = await fetch(`data/${key}.json`);
      const data = await res.json();
      this.scenarioCache.set(key, data);
    }
    this.currentScenarioData = this.scenarioCache.get(key);
    this.simTime = 0.0;
    this.elScrubber.max = String(this.currentScenarioData.duration_s - 1);
    this.elScrubber.value = '0';
    this.elLoading.classList.add('hidden');
  }

  _waveBannerText(key, t) {
    if (key === 'wave_shift') {
      if (t < 200) return { text: 'Phase 1 (0-200s): Heavy N-S Arterial Rush', cls: '' };
      if (t < 400) return { text: 'Phase 2 (200-400s): SUDDEN SHIFT -> Heavy E-W Rush!', cls: 'shift' };
      return { text: 'Phase 3 (400-600s): Shift Back -> Heavy N-S Rush', cls: '' };
    }
    if (key === 'asymmetric') {
      return { text: 'Asymmetric Rush Hour: Heavy N-S (0.34/s) vs Light E-W (0.07/s)', cls: '' };
    }
    if (key === 'heavy_surge') {
      if (t < 120) return { text: 'Unseen Stress Test: Moderate Warmup', cls: '' };
      if (t < 300) return { text: 'Unseen Stress Test: INTENSE E-W SPIKE (0.42/s)!', cls: 'shift' };
      if (t < 480) return { text: 'Unseen Stress Test: INTENSE N-S SPIKE (0.42/s)!', cls: 'shift' };
      return { text: 'Unseen Stress Test: Recovery Cooldown', cls: '' };
    }
    if (key === 'oversaturated') {
      return { text: 'Failure Mode: Physical Oversaturation (Arrival 1.60/s > Capacity)', cls: 'alert' };
    }
    return { text: 'Balanced Normal Traffic: Symmetric Moderate Flow (0.16/s per lane)', cls: '' };
  }

  _updateHudSide(prefix, frame, refWaitForDelta) {
    const sigEl = document.getElementById(`${prefix}-signal`);
    const waitEl = document.getElementById(`${prefix}-wait`);
    const deltaEl = document.getElementById(`${prefix}-delta`);
    const nqEl = document.getElementById(`${prefix}-nq`);
    const eqEl = document.getElementById(`${prefix}-eq`);
    const clEl = document.getElementById(`${prefix}-cl`);
    const swEl = document.getElementById(`${prefix}-sw`);
    const ovEl = document.getElementById(`${prefix}-ov`);
    const qBox = document.getElementById(`${prefix}-qbox`);

    if (frame.y === 1) {
      sigEl.textContent = `YELLOW`;
      sigEl.className = 'signal-pill yellow';
    } else if (frame.p === 0) {
      sigEl.textContent = `N-S GREEN (${frame.eg}s)`;
      sigEl.className = 'signal-pill ns';
    } else {
      sigEl.textContent = `E-W GREEN (${frame.eg}s)`;
      sigEl.className = 'signal-pill ew';
    }

    waitEl.textContent = `${frame.aw.toFixed(1)}s`;
    nqEl.textContent = String(frame.nq);
    eqEl.textContent = String(frame.eq);
    clEl.textContent = String(frame.cl);
    swEl.textContent = String(frame.sw);

    if (deltaEl && refWaitForDelta !== null && refWaitForDelta > 0.5) {
      const pct = ((refWaitForDelta - frame.aw) / refWaitForDelta) * 100;
      if (pct >= 0) {
        deltaEl.textContent = `-${pct.toFixed(0)}% wait`;
        deltaEl.className = 'delta-badge good';
      } else {
        deltaEl.textContent = `+${Math.abs(pct).toFixed(0)}% wait`;
        deltaEl.className = 'delta-badge bad';
      }
      deltaEl.style.display = 'inline-block';
    } else if (deltaEl) {
      deltaEl.style.display = 'none';
    }

    const totOv = frame.ov.reduce((a, b) => a + b, 0);
    if (totOv > 0) {
      ovEl.style.display = 'block';
      ovEl.textContent = `Entry Overflow Queue: +${totOv} cars (N:${frame.ov[0]} S:${frame.ov[1]} E:${frame.ov[2]} W:${frame.ov[3]})`;
    } else {
      ovEl.style.display = 'none';
    }

    if (frame.q && Array.isArray(frame.q)) {
      qBox.style.display = 'block';
      const [qk, qs] = frame.q;
      const diff = qs - qk;
      const keepPct = Math.max(8, Math.min(92, 50 - diff * 8));
      const swPct = 100 - keepPct;
      document.getElementById(`${prefix}-qkeep-bar`).style.width = `${keepPct}%`;
      document.getElementById(`${prefix}-qsw-bar`).style.width = `${swPct}%`;
      document.getElementById(`${prefix}-qkeep-val`).textContent = qk.toFixed(2);
      document.getElementById(`${prefix}-qsw-val`).textContent = qs.toFixed(2);
      document.getElementById(`${prefix}-qchoice`).textContent =
        frame.act === 1 ? 'Decision: SWITCH' : 'Decision: KEEP';
    } else {
      qBox.style.display = 'none';
    }
  }

  _animate(now) {
    requestAnimationFrame((t) => this._animate(t));
    const dtReal = Math.min(0.1, (now - this.lastTimestamp) / 1000.0);
    this.lastTimestamp = now;

    if (!this.currentScenarioData) return;
    const maxSec = this.currentScenarioData.duration_s - 1;

    if (this.playing) {
      this.simTime += dtReal * this.speed;
      if (this.simTime >= maxSec) {
        this.simTime = 0.0; // smooth loop for live demos
      }
      this.elScrubber.value = String(Math.floor(this.simTime));
    }

    const idxA = Math.min(maxSec, Math.floor(this.simTime));
    const idxB = Math.min(maxSec, idxA + 1);
    const alpha = this.simTime - idxA;

    this.elTimeReadout.textContent = `${String(idxA + 1).padStart(3, '0')}s / ${this.currentScenarioData.duration_s}s`;

    const wb = this._waveBannerText(this.scenarioKey, idxA + 1);
    this.elWaveBanner.textContent = wb.text;
    this.elWaveBanner.className = `wave-banner ${wb.cls}`;

    const leftFrames = this.currentScenarioData.controllers[this.leftKey].frames;
    const rightFrames = this.currentScenarioData.controllers[this.rightKey].frames;

    const lA = leftFrames[idxA];
    const lB = leftFrames[idxB];
    const rA = rightFrames[idxA];
    const rB = rightFrames[idxB];

    this.worldLeft.updateFromFrames(lA, lB, alpha);
    if (this.splitMode) {
      this.worldRight.updateFromFrames(rA, rB, alpha);
    }

    this._updateHudSide('left', lA, null);
    if (this.splitMode) {
      this._updateHudSide('right', rA, lA.aw);
    }

    if (this.autoOrbit) {
      const radius = Math.hypot(this.camera.position.x, this.camera.position.z);
      const angle = Math.atan2(this.camera.position.z, this.camera.position.x) + dtReal * 0.22;
      this.camera.position.x = Math.cos(angle) * radius;
      this.camera.position.z = Math.sin(angle) * radius;
      this.camera.lookAt(this.controls.target);
    }
    this.controls.update();

    // Render either Split-Screen Duel (2 synchronized viewports) or Single Fullscreen 3D
    const w = window.innerWidth;
    const h = window.innerHeight;
    this.renderer.setScissorTest(true);

    if (this.splitMode) {
      const halfW = Math.floor(w / 2);
      this.camera.aspect = halfW / h;
      this.camera.updateProjectionMatrix();

      // Left viewport
      this.renderer.setViewport(0, 0, halfW, h);
      this.renderer.setScissor(0, 0, halfW, h);
      this.renderer.render(this.worldLeft.scene, this.camera);

      // Right viewport
      this.renderer.setViewport(halfW, 0, w - halfW, h);
      this.renderer.setScissor(halfW, 0, w - halfW, h);
      this.renderer.render(this.worldRight.scene, this.camera);
    } else {
      this.camera.aspect = w / h;
      this.camera.updateProjectionMatrix();
      this.renderer.setViewport(0, 0, w, h);
      this.renderer.setScissor(0, 0, w, h);
      this.renderer.render(this.worldLeft.scene, this.camera);
    }

    this.renderer.setScissorTest(false);
  }
}

new SmartTraffic3DApp();
