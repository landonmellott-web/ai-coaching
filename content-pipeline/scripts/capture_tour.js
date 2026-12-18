#!/usr/bin/env node
/*
 * capture_tour.js — record a Mellott 3D plan tour as vertical (9:16) raw footage.
 *
 * Usage: node capture_tour.js <tour-url> <out-dir> [--secs 4] [--fps 30] [--rooms a,b,c]
 *
 * Opens the live tour in headless Chromium, freezes the tour's own render loop and
 * drives its camera frame by frame, so every move is perfectly smooth no matter how
 * slow the machine is. Writes into <out-dir>:
 *   cover.png               the tour's cover screen (hero still, builder branding)
 *   plan.png                the 2D floor-plan overlay
 *   rooms/<id>_pan.mp4      slow lateral pan across the room (UI hidden)
 *   rooms/<id>_push.mp4     slow push-in on the room's start view (UI hidden)
 *   rooms/<id>_ui.mp4       pan with the gold walk-hotspots + room chip visible
 *   dollhouse.mp4           the 3D floor plan rotating (if the tour has one)
 *   manifest.json           tour title, stats from the cover, room list, clip paths
 *
 * Works with the standard Mellott tour template (globals S, NODES, renderer, scene,
 * camera, uToYaw, setNode). Tours built on another template fall back to cover/plan
 * stills only; the manifest says so.
 */
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');

const args = process.argv.slice(2);
if (args.length < 2) { console.error('usage: capture_tour.js <url> <out-dir> [--secs N] [--fps N] [--rooms a,b]'); process.exit(1); }
const [URL, OUT] = args;
const opt = (k, d) => { const i = args.indexOf('--' + k); return i > -1 ? args[i + 1] : d; };
const SECS = parseFloat(opt('secs', '4'));
const FPS = parseInt(opt('fps', '30'), 10);
const ONLY = opt('rooms', '') ? opt('rooms', '').split(',') : null;
const W = 1080, H = 1920;

const ease = t => t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
const easeSoft = t => 0.5 - Math.cos(Math.PI * t) / 2;

function encode(frameDir, outFile) {
  execFileSync('ffmpeg', ['-y', '-v', 'error', '-framerate', String(FPS), '-i', path.join(frameDir, 'f%04d.jpg'),
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', outFile]);
  fs.rmSync(frameDir, { recursive: true, force: true });
}

(async () => {
  fs.mkdirSync(path.join(OUT, 'rooms'), { recursive: true });
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  await page.goto(URL, { waitUntil: 'load', timeout: 180000 });
  await page.waitForTimeout(2500);

  const manifest = { url: URL, captured_at: new Date().toISOString(), rooms: [], clips: {}, errors };
  manifest.title = (await page.title()).trim();
  // Cover text (plan name, stats) - used for hooks/captions; never invent beyond this.
  manifest.cover_text = await page.evaluate(() => {
    const c = document.getElementById('cover'); return c ? c.innerText.replace(/\s+\n/g, '\n').trim() : '';
  });
  await page.screenshot({ path: path.join(OUT, 'cover.png') });
  manifest.clips.cover = 'cover.png';

  const ok = await page.evaluate(() => typeof S === 'object' && typeof NODES !== 'undefined' && typeof renderer === 'object'
    && typeof camera === 'object' && typeof uToYaw === 'function' && typeof setNode === 'function');
  manifest.template = ok ? 'standard' : 'unknown';

  // floor plan overlay
  const hasPlan = await page.evaluate(() => typeof togglePlan === 'function');
  if (hasPlan) {
    await page.evaluate(() => { if (typeof start === 'function') start(); togglePlan(true); });
    await page.waitForTimeout(1200);
    await page.screenshot({ path: path.join(OUT, 'plan.png') });
    manifest.clips.plan = 'plan.png';
    await page.evaluate(() => togglePlan(false));
  }

  if (!ok) {
    console.log('Tour does not use the standard template; captured stills only.');
    fs.writeFileSync(path.join(OUT, 'manifest.json'), JSON.stringify(manifest, null, 2));
    await browser.close(); return;
  }

  // Freeze the tour's own loop; we render each frame ourselves.
  await page.evaluate(() => {
    if (typeof start === 'function') start();
    window.__raf = window.requestAnimationFrame;
    window.requestAnimationFrame = () => 0;
    const st = document.createElement('style'); st.id = '__clean';
    st.textContent = 'body > *:not(#scene):not(canvas):not(#__keep){visibility:hidden!important} #scene{visibility:visible!important}';
    document.head.appendChild(st);
    window.__setUI = on => { document.getElementById('__clean').disabled = !!on; if (typeof hotGroup !== 'undefined') hotGroup.visible = !!on; };
    window.__shot = (yaw, pitch, fov) => {
      camera.fov = fov; camera.updateProjectionMatrix();
      const cp = Math.cos(pitch);
      camera.lookAt(Math.sin(yaw) * cp, Math.sin(pitch), Math.cos(yaw) * cp);
      renderer.render(scene, camera);
    };
    // visible yaw limits for a given fov (same clamp the tour uses)
    window.__limits = fov => {
      if (typeof SPAN === 'undefined') return null;
      const asp = innerWidth / innerHeight;
      const hf = (2 * Math.atan(Math.tan(fov * Math.PI / 360) * asp)) / (Math.PI * 2) / SPAN;
      const um = Math.min(0.5, hf / 2);
      return [uToYaw(1 - um), uToYaw(um)];
    };
    window.__loadNode = id => new Promise(res => {
      setNode(id, { instant: true });
      const t0 = Date.now();
      (function wait() {
        if (TEX[id] && sphereMat.map === TEX[id]) return res(true);
        if (Date.now() - t0 > 30000) return res(false);
        setTimeout(wait, 50);
      })();
    });
  });
  // the scene canvas may be sized by CSS; make sure renderer matches viewport
  await page.evaluate(() => { if (typeof resize === 'function') resize(); });

  const canvas = await page.$('#scene') || await page.$('canvas');
  const grab = async file => {
    // read straight from the WebGL canvas (preserveDrawingBuffer) — faster than a page screenshot
    const b64 = await page.evaluate(() => (document.getElementById('scene') || document.querySelector('canvas')).toDataURL('image/jpeg', 0.92).split(',')[1]);
    fs.writeFileSync(file, Buffer.from(b64, 'base64'));
  };
  const grabPage = async file => page.screenshot({ path: file, type: 'jpeg', quality: 92 });

  const nodes = await page.evaluate(() => NODES.map(n => ({ id: n.id, name: n.name, sub: n.sub || '', startU: n.startU, links: (n.links || []).length })));
  const N = Math.round(SECS * FPS);

  for (const n of nodes) {
    if (ONLY && !ONLY.includes(n.id)) continue;
    const loaded = await page.evaluate(id => __loadNode(id), n.id);
    if (!loaded) { console.log('skip (texture timeout)', n.id); continue; }
    const base = await page.evaluate(() => ({ yaw: S.yaw, fov: (typeof BASE_FOV !== 'undefined' ? BASE_FOV : S.fov) }));
    const lim = await page.evaluate(f => __limits(f), base.fov);
    const entry = { ...n, clips: {} };

    // 1) lateral pan, centred on the start view, as wide as the pano allows (max ~0.5 rad)
    let a = base.yaw + 0.25, b = base.yaw - 0.25;
    if (lim) { const [lo, hi] = lim; a = Math.min(hi, a); b = Math.max(lo, b); if (a - b < 0.08) { a = base.yaw; b = base.yaw; } }
    for (const mode of ['pan', 'ui']) {
      await page.evaluate(on => __setUI(on), mode === 'ui');
      const dir = path.join(OUT, 'rooms', `${n.id}_${mode}_frames`); fs.mkdirSync(dir, { recursive: true });
      for (let i = 0; i < N; i++) {
        const t = easeSoft(i / (N - 1));
        const yaw = mode === 'pan' ? a + (b - a) * t : b + (a - b) * t; // ui pass goes the other way for variety
        await page.evaluate(([y, f]) => __shot(y, 0, f), [yaw, base.fov]);
        if (mode === 'ui') await grabPage(path.join(dir, `f${String(i + 1).padStart(4, '0')}.jpg`));
        else await grab(path.join(dir, `f${String(i + 1).padStart(4, '0')}.jpg`));
      }
      const f = path.join('rooms', `${n.id}_${mode}.mp4`); encode(dir, path.join(OUT, f)); entry.clips[mode] = f;
    }
    // 2) push-in on the start view
    await page.evaluate(() => __setUI(false));
    {
      const dir = path.join(OUT, 'rooms', `${n.id}_push_frames`); fs.mkdirSync(dir, { recursive: true });
      const f0 = base.fov + 2, f1 = base.fov - 12;
      for (let i = 0; i < N; i++) {
        const t = ease(i / (N - 1));
        await page.evaluate(([y, f]) => __shot(y, 0, f), [base.yaw, f0 + (f1 - f0) * t]);
        await grab(path.join(dir, `f${String(i + 1).padStart(4, '0')}.jpg`));
      }
      const f = path.join('rooms', `${n.id}_push.mp4`); encode(dir, path.join(OUT, f)); entry.clips.push = f;
    }
    manifest.rooms.push(entry);
    console.log('room', n.id, n.name);
  }

  // 3D dollhouse, rotated deterministically
  const hasP3D = await page.evaluate(() => typeof p3dToggle === 'function' && typeof P3D === 'object');
  if (hasP3D) {
    await page.evaluate(() => { __setUI(true); p3dToggle(true); P3D.auto = false; });
    await page.waitForTimeout(800);
    const dir = path.join(OUT, 'dollhouse_frames'); fs.mkdirSync(dir, { recursive: true });
    const y0 = await page.evaluate(() => P3D.yaw);
    const M = Math.round(6 * FPS);
    for (let i = 0; i < M; i++) {
      await page.evaluate(y => { P3D.yaw = y; p3dFrame(); }, y0 + 1.4 * easeSoft(i / (M - 1)));
      await grabPage(path.join(dir, `f${String(i + 1).padStart(4, '0')}.jpg`));
    }
    encode(dir, path.join(OUT, 'dollhouse.mp4')); manifest.clips.dollhouse = 'dollhouse.mp4';
  }

  fs.writeFileSync(path.join(OUT, 'manifest.json'), JSON.stringify(manifest, null, 2));
  if (errors.length) console.log('page errors:', errors.slice(0, 5));
  console.log(`done: ${manifest.rooms.length} rooms -> ${OUT}`);
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
