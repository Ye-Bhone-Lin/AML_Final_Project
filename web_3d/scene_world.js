/**
 * Procedural 3D City Intersection World built with Three.js.
 *
 * Each IntersectionWorld instance owns an independent Three.js Scene containing:
 * - Raised sidewalks, dark asphalt roads, zebra crosswalks, stop bars, yellow dividers
 * - Stylized urban architecture with procedurally lit window textures & street trees
 * - 4 cantilevered traffic-light gantries with emissive R/Y/G lenses + ground glow
 * - A reusable 3D vehicle pool (sedan, hatchback, SUV) with glowing headlights,
 *   reactive crimson brake lights, and Wait-Time Heatmap vs. City Paint modes.
 */

import * as THREE from 'three';

const CITY_CAR_PALETTE = [
  0xe2e8f0, // pearl white
  0x94a3b8, // silver
  0x3b82f6, // cobalt blue
  0xf59e0b, // taxi amber
  0x14b8a6, // teal
  0x6366f1, // indigo
  0xf43f5e, // crimson
];

function createWindowTexture(isNight) {
  const canvas = document.createElement('canvas');
  canvas.width = 128;
  canvas.height = 256;
  const ctx = canvas.getContext('2d');

  ctx.fillStyle = isNight ? '#111827' : '#cbd5e1';
  ctx.fillRect(0, 0, canvas.width, canvas.height);

  const cols = 6;
  const rows = 14;
  const padX = 5;
  const padY = 5;
  const w = (canvas.width - padX * (cols + 1)) / cols;
  const h = (canvas.height - padY * (rows + 1)) / rows;

  // Deterministic pseudo-random lit windows
  let seed = 1337;
  const rand = () => {
    seed = (seed * 16807) % 2147483647;
    return (seed - 1) / 2147483646;
  };

  for (let r = 0; r < rows; r++) {
    for (let c = 0; c < cols; c++) {
      const lit = rand();
      if (isNight) {
        if (lit > 0.62) {
          ctx.fillStyle = lit > 0.85 ? '#38bdf8' : '#fde68a';
        } else {
          ctx.fillStyle = '#1e293b';
        }
      } else {
        ctx.fillStyle = lit > 0.5 ? '#64748b' : '#94a3b8';
      }
      ctx.fillRect(padX + c * (w + padX), padY + r * (h + padY), w, h);
    }
  }

  const tex = new THREE.CanvasTexture(canvas);
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  return tex;
}

function createRoadLabelTexture(letter) {
  const canvas = document.createElement('canvas');
  canvas.width = 128;
  canvas.height = 128;
  const ctx = canvas.getContext('2d');
  ctx.clearRect(0, 0, 128, 128);
  ctx.fillStyle = 'rgba(226, 232, 240, 0.55)';
  ctx.font = 'bold 84px Inter, sans-serif';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText(letter, 64, 68);
  const tex = new THREE.CanvasTexture(canvas);
  return tex;
}

function waitTimeColorHex(waitSec) {
  if (waitSec < 5.0) return 0x22c55e;   // emerald green
  if (waitSec < 18.0) return 0xfacc15;  // amber
  if (waitSec < 35.0) return 0xf97316;  // orange
  return 0xef4444;                      // crimson
}

/**
 * Convert traffic_env (laneIdx, pos) to 3D world (x, z, rotY).
 * laneIdx: 0=N (heading +Z), 1=S (heading -Z), 2=E (heading -X), 3=W (heading +X).
 * Stop line sits at +/- 9.5 units from intersection center (pos = 200.0 m).
 */
export function lanePosToWorld(laneIdx, pos) {
  const rel = pos - 200.0;
  const laneOff = 3.1;
  const stopDist = 9.8;

  if (laneIdx === 0) { // N -> moving +Z
    return { x: -laneOff, z: -stopDist + rel, rotY: 0 };
  }
  if (laneIdx === 1) { // S -> moving -Z
    return { x: laneOff, z: stopDist - rel, rotY: Math.PI };
  }
  if (laneIdx === 2) { // E -> moving -X
    return { x: stopDist - rel, z: -laneOff, rotY: -Math.PI / 2 };
  }
  // W -> moving +X
  return { x: -stopDist + rel, z: laneOff, rotY: Math.PI / 2 };
}

export class IntersectionWorld {
  constructor() {
    this.scene = new THREE.Scene();
    this.isNight = true;
    this.heatmapMode = true;

    this.buildingMats = [];
    this.lampBulbs = [];
    this.streetLights = [];
    this.signals = { NS: [], EW: [] };
    this.vehiclePool = new Map(); // vid -> { group, bodyMat, brakeMat, headMat, ringMat }

    this.nightWindowTex = createWindowTexture(true);
    this.dayWindowTex = createWindowTexture(false);

    // Shared vehicle geometries for smooth 60 FPS instanced-like performance
    this._carGeo = {
      chassisSedan: new THREE.BoxGeometry(2.15, 0.78, 4.3),
      cabinSedan: new THREE.BoxGeometry(1.78, 0.65, 2.2),
      chassisSuv: new THREE.BoxGeometry(2.28, 0.92, 4.5),
      cabinSuv: new THREE.BoxGeometry(1.92, 0.75, 2.75),
      wheel: new THREE.CylinderGeometry(0.36, 0.36, 0.28, 10),
      lamp: new THREE.BoxGeometry(0.42, 0.2, 0.12),
      ring: new THREE.RingGeometry(1.35, 1.85, 20),
    };
    this._carGeo.wheel.rotateZ(Math.PI / 2);
    this._carGeo.ring.rotateX(-Math.PI / 2);

    this._wheelMat = new THREE.MeshStandardMaterial({ color: 0x0f172a, roughness: 0.9 });
    this._cabinMat = new THREE.MeshStandardMaterial({ color: 0x0f172a, roughness: 0.18, metalness: 0.75 });

    this._setupLighting();
    this._buildGroundAndRoads();
    this._buildTrafficLights();
    this._buildCityBlocks();
    this.setTheme(true);
  }

  _setupLighting() {
    this.hemiLight = new THREE.HemisphereLight(0x94a3b8, 0x1e293b, 0.75);
    this.scene.add(this.hemiLight);

    this.dirLight = new THREE.DirectionalLight(0xf8fafc, 1.15);
    this.dirLight.position.set(55, 85, 45);
    this.dirLight.castShadow = true;
    this.dirLight.shadow.mapSize.width = 1024;
    this.dirLight.shadow.mapSize.height = 1024;
    this.dirLight.shadow.camera.near = 10;
    this.dirLight.shadow.camera.far = 230;
    const d = 85;
    this.dirLight.shadow.camera.left = -d;
    this.dirLight.shadow.camera.right = d;
    this.dirLight.shadow.camera.top = d;
    this.dirLight.shadow.camera.bottom = -d;
    this.dirLight.shadow.bias = -0.0005;
    this.scene.add(this.dirLight);
  }

  _buildGroundAndRoads() {
    // Base ground
    this.groundMat = new THREE.MeshStandardMaterial({ color: 0x0b1322, roughness: 0.95 });
    const ground = new THREE.Mesh(new THREE.PlaneGeometry(360, 360), this.groundMat);
    ground.rotation.x = -Math.PI / 2;
    ground.position.y = -0.08;
    ground.receiveShadow = true;
    this.scene.add(ground);

    // Asphalt roads (NS and EW)
    const roadMat = new THREE.MeshStandardMaterial({ color: 0x1e293b, roughness: 0.88 });
    const roadNS = new THREE.Mesh(new THREE.PlaneGeometry(13.2, 280), roadMat);
    roadNS.rotation.x = -Math.PI / 2;
    roadNS.receiveShadow = true;
    this.scene.add(roadNS);

    const roadEW = new THREE.Mesh(new THREE.PlaneGeometry(280, 13.2), roadMat);
    roadEW.rotation.x = -Math.PI / 2;
    roadEW.position.y = 0.005;
    roadEW.receiveShadow = true;
    this.scene.add(roadEW);

    // Intersection center square
    const boxMat = new THREE.MeshStandardMaterial({ color: 0x243145, roughness: 0.85 });
    const centerBox = new THREE.Mesh(new THREE.PlaneGeometry(13.2, 13.2), boxMat);
    centerBox.rotation.x = -Math.PI / 2;
    centerBox.position.y = 0.01;
    centerBox.receiveShadow = true;
    this.scene.add(centerBox);

    // Raised sidewalks in all 4 quadrants
    this.sidewalkMat = new THREE.MeshStandardMaterial({ color: 0x334155, roughness: 0.9 });
    const padSize = 115;
    const padOff = 6.6 + padSize / 2;
    for (const sx of [-1, 1]) {
      for (const sz of [-1, 1]) {
        const pad = new THREE.Mesh(new THREE.BoxGeometry(padSize, 0.32, padSize), this.sidewalkMat);
        pad.position.set(sx * padOff, 0.12, sz * padOff);
        pad.receiveShadow = true;
        this.scene.add(pad);
      }
    }

    // Double yellow center lines
    const yellowMat = new THREE.MeshBasicMaterial({ color: 0xeab308 });
    for (const sign of [-1, 1]) {
      const yNS = new THREE.Mesh(new THREE.PlaneGeometry(0.32, 118), yellowMat);
      yNS.rotation.x = -Math.PI / 2;
      yNS.position.set(0, 0.02, sign * (10.5 + 59));
      this.scene.add(yNS);

      const yEW = new THREE.Mesh(new THREE.PlaneGeometry(118, 0.32), yellowMat);
      yEW.rotation.x = -Math.PI / 2;
      yEW.position.set(sign * (10.5 + 59), 0.02, 0);
      this.scene.add(yEW);
    }

    // White crosswalk zebra stripes + stop bars
    const whiteMat = new THREE.MeshBasicMaterial({ color: 0xe2e8f0 });
    for (const sign of [-1, 1]) {
      // Zebra bars across N/S approaches
      for (let i = -5; i <= 5; i += 2) {
        const barNS = new THREE.Mesh(new THREE.PlaneGeometry(0.85, 2.3), whiteMat);
        barNS.rotation.x = -Math.PI / 2;
        barNS.position.set(i, 0.022, sign * 8.1);
        this.scene.add(barNS);

        const barEW = new THREE.Mesh(new THREE.PlaneGeometry(2.3, 0.85), whiteMat);
        barEW.rotation.x = -Math.PI / 2;
        barEW.position.set(sign * 8.1, 0.022, i);
        this.scene.add(barEW);
      }

      // Stop lines on incoming right-hand lanes
      const stopN = new THREE.Mesh(new THREE.PlaneGeometry(5.6, 0.45), whiteMat);
      stopN.rotation.x = -Math.PI / 2;
      stopN.position.set(-sign * 3.1, 0.024, -sign * 9.8);
      this.scene.add(stopN);

      const stopE = new THREE.Mesh(new THREE.PlaneGeometry(0.45, 5.6), whiteMat);
      stopE.rotation.x = -Math.PI / 2;
      stopE.position.set(sign * 9.8, 0.024, -sign * 3.1);
      this.scene.add(stopE);
    }

    // Compass road markings (N, S, E, W)
    const labels = [
      { l: 'N', x: 0, z: -24 },
      { l: 'S', x: 0, z: 24 },
      { l: 'E', x: 24, z: 0 },
      { l: 'W', x: -24, z: 0 },
    ];
    for (const item of labels) {
      const m = new THREE.Mesh(
        new THREE.PlaneGeometry(5.0, 5.0),
        new THREE.MeshBasicMaterial({ map: createRoadLabelTexture(item.l), transparent: true })
      );
      m.rotation.x = -Math.PI / 2;
      m.position.set(item.x, 0.025, item.z);
      this.scene.add(m);
    }
  }

  _buildTrafficLights() {
    const poleMat = new THREE.MeshStandardMaterial({ color: 0x475569, metalness: 0.7, roughness: 0.3 });
    const housingMat = new THREE.MeshStandardMaterial({ color: 0x0f172a, roughness: 0.5 });

    // 4 gantries, one per approach corner
    const configs = [
      { group: 'NS', x: -8.2, z: -9.5, rotY: 0 },        // controls N (-Z -> +Z)
      { group: 'NS', x: 8.2, z: 9.5, rotY: Math.PI },    // controls S (+Z -> -Z)
      { group: 'EW', x: 9.5, z: -8.2, rotY: -Math.PI / 2 }, // controls E (+X -> -X)
      { group: 'EW', x: -9.5, z: 8.2, rotY: Math.PI / 2 },  // controls W (-X -> +X)
    ];

    for (const cfg of configs) {
      const g = new THREE.Group();
      g.position.set(cfg.x, 0, cfg.z);
      g.rotation.y = cfg.rotY;

      // Vertical pole
      const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.28, 7.6, 8), poleMat);
      pole.position.y = 3.8;
      pole.castShadow = true;
      g.add(pole);

      // Cantilever arm extending over the incoming lane (+X in local gantry frame)
      const arm = new THREE.Mesh(new THREE.CylinderGeometry(0.14, 0.16, 5.4, 8), poleMat);
      arm.rotation.z = Math.PI / 2;
      arm.position.set(2.6, 7.2, 0);
      arm.castShadow = true;
      g.add(arm);

      // Signal head box
      const head = new THREE.Mesh(new THREE.BoxGeometry(1.1, 2.7, 0.9), housingMat);
      head.position.set(4.8, 6.4, 0);
      head.castShadow = true;
      g.add(head);

      // 3 Lamps (facing incoming traffic: -Z side AND +Z side so visible from any orbit angle!)
      const makeLamp = (yOff, colorHex) => {
        const mat = new THREE.MeshStandardMaterial({
          color: 0x111111,
          emissive: colorHex,
          emissiveIntensity: 0.08,
          roughness: 0.2,
        });
        const sphere = new THREE.Mesh(new THREE.SphereGeometry(0.32, 12, 12), mat);
        sphere.position.set(4.8, 6.4 + yOff, 0);
        sphere.scale.set(1.0, 1.0, 1.55); // protrudes both sides of signal box
        g.add(sphere);
        return mat;
      };

      const redMat = makeLamp(0.75, 0xef4444);
      const yellowMat = makeLamp(0.0, 0xfacc15);
      const greenMat = makeLamp(-0.75, 0x22c55e);

      // Subtle glowing beacon halo on top of signal head for top-down clarity
      const haloMat = new THREE.MeshBasicMaterial({ color: 0xef4444, transparent: true, opacity: 0.85 });
      const halo = new THREE.Mesh(new THREE.BoxGeometry(1.3, 0.25, 1.1), haloMat);
      halo.position.set(4.8, 7.9, 0);
      g.add(halo);

      // Colored road glow pad right under stop line
      const glowMat = new THREE.MeshBasicMaterial({ color: 0x22c55e, transparent: true, opacity: 0.22 });
      const glowPad = new THREE.Mesh(new THREE.PlaneGeometry(5.2, 2.0), glowMat);
      glowPad.rotation.x = -Math.PI / 2;
      glowPad.position.set(5.1, 0.03, -1.2);
      g.add(glowPad);

      this.scene.add(g);
      this.signals[cfg.group].push({ redMat, yellowMat, greenMat, haloMat, glowMat });
    }
  }

  _buildCityBlocks() {
    // Stylized low-poly urban buildings in all 4 quadrants around the intersection
    const specs = [
      // Quadrant (-X, -Z) NW
      { x: -24, z: -24, w: 14, h: 24, d: 14 },
      { x: -46, z: -26, w: 18, h: 36, d: 16 },
      { x: -26, z: -48, w: 16, h: 19, d: 18 },
      { x: -52, z: -52, w: 20, h: 42, d: 20 },
      // Quadrant (+X, -Z) NE
      { x: 24, z: -24, w: 15, h: 28, d: 14 },
      { x: 48, z: -25, w: 18, h: 21, d: 16 },
      { x: 26, z: -48, w: 16, h: 38, d: 18 },
      { x: 52, z: -52, w: 20, h: 30, d: 20 },
      // Quadrant (-X, +Z) SW
      { x: -24, z: 24, w: 14, h: 20, d: 14 },
      { x: -48, z: 26, w: 18, h: 32, d: 16 },
      { x: -25, z: 48, w: 15, h: 26, d: 18 },
      { x: -52, z: 52, w: 20, h: 38, d: 20 },
      // Quadrant (+X, +Z) SE (slightly lower near default camera so sightlines stay wide open!)
      { x: 25, z: 25, w: 14, h: 14, d: 14 },
      { x: 48, z: 26, w: 18, h: 22, d: 16 },
      { x: 26, z: 48, w: 16, h: 18, d: 18 },
      { x: 52, z: 52, w: 20, h: 28, d: 20 },
    ];

    const roofMat = new THREE.MeshStandardMaterial({ color: 0x1e293b, roughness: 0.7 });

    for (const b of specs) {
      const sideMat = new THREE.MeshStandardMaterial({
        map: this.nightWindowTex,
        emissiveMap: this.nightWindowTex,
        emissive: new THREE.Color(0xffffff),
        emissiveIntensity: 0.55,
        roughness: 0.5,
        metalness: 0.2,
      });
      this.buildingMats.push(sideMat);

      const mats = [sideMat, sideMat, roofMat, roofMat, sideMat, sideMat];
      const mesh = new THREE.Mesh(new THREE.BoxGeometry(b.w, b.h, b.d), mats);
      mesh.position.set(b.x, b.h / 2 + 0.25, b.z);
      mesh.castShadow = true;
      mesh.receiveShadow = true;
      this.scene.add(mesh);
    }

    // Stylized boulevard trees along sidewalks
    const trunkMat = new THREE.MeshStandardMaterial({ color: 0x78350f, roughness: 0.9 });
    const leafMat = new THREE.MeshStandardMaterial({ color: 0x15803d, roughness: 0.85 });
    const treePositions = [
      [-11, -18], [-11, -35], [-18, -11], [-35, -11],
      [11, -18], [11, -35], [18, -11], [35, -11],
      [-11, 18], [-11, 35], [-18, 11], [-35, 11],
      [11, 18], [11, 35], [18, 11], [35, 11],
    ];
    for (const [tx, tz] of treePositions) {
      const tg = new THREE.Group();
      const trunk = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.38, 2.2, 6), trunkMat);
      trunk.position.y = 1.3;
      tg.add(trunk);
      const crown = new THREE.Mesh(new THREE.DodecahedronGeometry(1.7, 0), leafMat);
      crown.position.y = 3.2;
      crown.castShadow = true;
      tg.add(crown);
      tg.position.set(tx, 0, tz);
      this.scene.add(tg);
    }

    // Warm streetlamp posts near corners
    const lampPoleMat = new THREE.MeshStandardMaterial({ color: 0x64748b, metalness: 0.6 });
    const lampCoords = [
      [-11.5, -12.5], [11.5, -12.5], [-11.5, 12.5], [11.5, 12.5],
      [-11.5, -52], [11.5, 52], [-52, 11.5], [52, -11.5],
    ];
    for (const [lx, lz] of lampCoords) {
      const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.16, 6.2, 6), lampPoleMat);
      pole.position.set(lx, 3.2, lz);
      this.scene.add(pole);

      const bulbMat = new THREE.MeshStandardMaterial({
        color: 0xfef3c7,
        emissive: 0xfbbf24,
        emissiveIntensity: 1.4,
      });
      this.lampBulbs.push(bulbMat);
      const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.32, 8, 8), bulbMat);
      bulb.position.set(lx, 6.4, lz);
      this.scene.add(bulb);
    }
  }

  _createVehicleMesh(vid) {
    const group = new THREE.Group();
    const isSuv = vid % 3 === 0;

    const bodyMat = new THREE.MeshStandardMaterial({
      color: 0x22c55e,
      roughness: 0.35,
      metalness: 0.3,
    });

    const chassis = new THREE.Mesh(
      isSuv ? this._carGeo.chassisSuv : this._carGeo.chassisSedan,
      bodyMat
    );
    chassis.position.y = 0.68;
    chassis.castShadow = true;
    group.add(chassis);

    const cabin = new THREE.Mesh(
      isSuv ? this._carGeo.cabinSuv : this._carGeo.cabinSedan,
      this._cabinMat
    );
    cabin.position.set(0, isSuv ? 1.46 : 1.34, -0.2);
    cabin.castShadow = true;
    group.add(cabin);

    // 4 wheels
    for (const wx of [-1.05, 1.05]) {
      for (const wz of [-1.35, 1.35]) {
        const w = new THREE.Mesh(this._carGeo.wheel, this._wheelMat);
        w.position.set(wx, 0.36, wz);
        group.add(w);
      }
    }

    // Front headlights (+Z in local car frame)
    const headMat = new THREE.MeshStandardMaterial({
      color: 0xfefce8,
      emissive: 0xfef08a,
      emissiveIntensity: 1.2,
    });
    for (const hx of [-0.72, 0.72]) {
      const hl = new THREE.Mesh(this._carGeo.lamp, headMat);
      hl.position.set(hx, 0.72, isSuv ? 2.26 : 2.16);
      group.add(hl);
    }

    // Rear brake lights (-Z in local car frame)
    const brakeMat = new THREE.MeshStandardMaterial({
      color: 0x7f1d1d,
      emissive: 0xef4444,
      emissiveIntensity: 0.25,
    });
    for (const bx of [-0.72, 0.72]) {
      const bl = new THREE.Mesh(this._carGeo.lamp, brakeMat);
      bl.position.set(bx, 0.72, isSuv ? -2.26 : -2.16);
      group.add(bl);
    }

    // Ground status ring (visible in City Paint mode so wait time stays readable!)
    const ringMat = new THREE.MeshBasicMaterial({
      color: 0x22c55e,
      transparent: true,
      opacity: 0.0,
    });
    const ring = new THREE.Mesh(this._carGeo.ring, ringMat);
    ring.position.y = 0.05;
    group.add(ring);

    this.scene.add(group);
    return { group, bodyMat, brakeMat, headMat, ringMat, vid };
  }

  setTheme(isNight) {
    this.isNight = isNight;
    if (isNight) {
      this.scene.background = new THREE.Color(0x070d1a);
      this.scene.fog = new THREE.FogExp2(0x070d1a, 0.0046);
      this.hemiLight.intensity = 0.58;
      this.dirLight.intensity = 0.95;
      this.dirLight.color.setHex(0xcbd5e1);
      this.groundMat.color.setHex(0x09101d);
      this.sidewalkMat.color.setHex(0x283548);
      for (const m of this.buildingMats) {
        m.map = this.nightWindowTex;
        m.emissiveMap = this.nightWindowTex;
        m.emissiveIntensity = 0.65;
        m.needsUpdate = true;
      }
      for (const b of this.lampBulbs) b.emissiveIntensity = 1.6;
    } else {
      this.scene.background = new THREE.Color(0xdbeafe);
      this.scene.fog = new THREE.FogExp2(0xdbeafe, 0.0032);
      this.hemiLight.intensity = 1.15;
      this.dirLight.intensity = 1.65;
      this.dirLight.color.setHex(0xfffbeb);
      this.groundMat.color.setHex(0x86efac);
      this.sidewalkMat.color.setHex(0x94a3b8);
      for (const m of this.buildingMats) {
        m.map = this.dayWindowTex;
        m.emissiveMap = null;
        m.emissiveIntensity = 0.0;
        m.needsUpdate = true;
      }
      for (const b of this.lampBulbs) b.emissiveIntensity = 0.05;
    }
  }

  setHeatmapMode(enabled) {
    this.heatmapMode = enabled;
  }

  _updateSignalGroup(groupKey, state) {
    // state: 'green' | 'yellow' | 'red'
    for (const sig of this.signals[groupKey]) {
      sig.redMat.emissiveIntensity = state === 'red' ? 2.4 : 0.06;
      sig.yellowMat.emissiveIntensity = state === 'yellow' ? 2.4 : 0.06;
      sig.greenMat.emissiveIntensity = state === 'green' ? 2.4 : 0.06;

      const col = state === 'green' ? 0x22c55e : state === 'yellow' ? 0xfacc15 : 0xef4444;
      sig.haloMat.color.setHex(col);
      sig.glowMat.color.setHex(col);
      sig.glowMat.opacity = state === 'green' ? 0.30 : state === 'yellow' ? 0.28 : 0.14;
    }
  }

  /**
   * Render interpolated state between frameA (at integer second t) and frameB (t+1).
   */
  updateFromFrames(frameA, frameB, alpha) {
    // 1. Update traffic lights from frameA
    const phaseNS = frameA.p === 0;
    const isYellow = frameA.y === 1;
    if (phaseNS) {
      this._updateSignalGroup('NS', isYellow ? 'yellow' : 'green');
      this._updateSignalGroup('EW', 'red');
    } else {
      this._updateSignalGroup('NS', 'red');
      this._updateSignalGroup('EW', isYellow ? 'yellow' : 'green');
    }

    // 2. Build fast map of next-frame cars for smooth 60 FPS interpolation by vid
    const nextMap = new Map();
    if (frameB && frameB.c) {
      for (const item of frameB.c) {
        nextMap.set(item[0], item);
      }
    }

    const activeVids = new Set();
    for (const item of frameA.c) {
      const [vid, laneIdx, posA, spdA, waitA] = item;
      activeVids.add(vid);

      let pos = posA;
      let spd = spdA;
      let wait = waitA;

      const next = nextMap.get(vid);
      if (next) {
        pos = posA + (next[2] - posA) * alpha;
        spd = spdA + (next[3] - spdA) * alpha;
        wait = waitA + (next[4] - waitA) * alpha;
      } else {
        // Extrapolate smoothly if vehicle exits visual boundary on frameB
        pos = posA + spdA * alpha;
      }

      if (pos < 88.0 || pos > 292.0) continue;

      let vObj = this.vehiclePool.get(vid);
      if (!vObj) {
        vObj = this._createVehicleMesh(vid);
        this.vehiclePool.set(vid, vObj);
      }

      vObj.group.visible = true;
      const wPos = lanePosToWorld(laneIdx, pos);
      vObj.group.position.set(wPos.x, 0, wPos.z);
      vObj.group.rotation.y = wPos.rotY;

      const waitHex = waitTimeColorHex(wait);
      if (this.heatmapMode) {
        vObj.bodyMat.color.setHex(waitHex);
        vObj.bodyMat.emissive.setHex(wait >= 35.0 ? 0x991b1b : 0x000000);
        vObj.bodyMat.emissiveIntensity = wait >= 35.0 ? 0.35 : 0.0;
        vObj.ringMat.opacity = 0.0;
      } else {
        vObj.bodyMat.color.setHex(CITY_CAR_PALETTE[vid % CITY_CAR_PALETTE.length]);
        vObj.bodyMat.emissive.setHex(0x000000);
        vObj.bodyMat.emissiveIntensity = 0.0;
        vObj.ringMat.color.setHex(waitHex);
        vObj.ringMat.opacity = wait >= 2.0 ? 0.65 : 0.0;
      }

      // Bright red brake lights when stopped or braking
      const stopped = spd < 1.2 && pos < 200.5;
      vObj.brakeMat.emissiveIntensity = stopped ? 2.6 : 0.25;
      vObj.headMat.emissiveIntensity = this.isNight ? 1.5 : 0.15;
    }

    // Hide pooled vehicles not present in current frame
    for (const [vid, vObj] of this.vehiclePool.entries()) {
      if (!activeVids.has(vid)) {
        vObj.group.visible = false;
      }
    }
  }
}
