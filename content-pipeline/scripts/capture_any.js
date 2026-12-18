#!/usr/bin/env node
/*
 * capture_any.js — record ANY Mellott tour viewer as vertical 9:16 footage, the way a
 * person would use it: tap each room in the thumbnail strip, drag to look around,
 * scroll to zoom. Works on the newer viewers (Parkview, Georgetown, Clearwater, Home
 * Patterns v2, Compact 2 ...) without knowing their internals.
 *
 * Usage: node capture_any.js <tour-url> <out-dir> [--secs 4] [--fps 30] [--max-rooms 14]
 *
 * Smoothness: Playwright's fake clock freezes the page's time; we advance it exactly one
 * frame (1/fps s) between screenshots, so animations and drags are frame-perfect even
 * on a slow software-GL machine.
 *
 * Writes the same manifest/clip layout as capture_tour.js, so make_pack.py works on it:
 *   cover.png, rooms/<id>_{pan,push,ui}.mp4, rooms/<id>_walk.mp4 (UI visible, tapping
 *   to the next room), birdseye.mp4 / dollhouse.mp4 (if the tour has a bird's-eye/3D
 *   plan button), manifest.json
 */
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');

const args = process.argv.slice(2);
if (args.length < 2) { console.error('usage: capture_any.js <url> <out-dir> [--secs N] [--fps N] [--max-rooms N]'); process.exit(1); }
const [URL, OUT] = args;
const opt = (k, d) => { const i = args.indexOf('--' + k); return i > -1 ? args[i + 1] : d; };
const SECS = parseFloat(opt('secs', '4'));
const FPS = parseInt(opt('fps', '30'), 10);
const MAXR = parseInt(opt('max-rooms', '14'), 10);
const VW = 540, VH = 960, DPR = 2; // phone layout, rendered at 1080x1920
const DT = 1000 / FPS;
const easeSoft = t => 0.5 - Math.cos(Math.PI * t) / 2;
const slug = s => s.toLowerCase().replace(/['’]/g, '').replace(/[^a-z0-9]+/g, '_').replace(/^_|_$/g, '') || 'room';

function encode(frameDir, outFile) {
  execFileSync('ffmpeg', ['-y', '-v', 'error', '-framerate', String(FPS), '-i', path.join(frameDir, 'f%04d.jpg'),
    '-vf', 'scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920',
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', outFile]);
  fs.rmSync(frameDir, { recursive: true, force: true });
}

(async () => {
  fs.mkdirSync(path.join(OUT, 'rooms'), { recursive: true });
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: VW, height: VH }, deviceScaleFactor: DPR, hasTouch: false });
  const errors = []; page.on('pageerror', e => errors.push(e.message));
  await page.clock.install();
  await page.goto(URL, { waitUntil: 'load', timeout: 180000 });

  // let real network/texture loading happen while page time also moves
  const settle = async (ms = 2500) => { for (let t = 0; t < ms; t += 250) { await page.waitForTimeout(250); await page.clock.runFor(250); } };
  await settle(3500);

  const manifest = { url: URL, captured_at: new Date().toISOString(), template: 'any', rooms: [], clips: {}, errors };
  manifest.title = (await page.title()).trim();
  manifest.cover_text = await page.evaluate(() => {
    const c = document.getElementById('cover') || document.querySelector('[class*=cover]');
    return (c ? c.innerText : '').replace(/\s+\n/g, '\n').trim();
  });

  // dismiss a cover / start screen if there is one
  await page.screenshot({ path: path.join(OUT, 'cover.png') }); manifest.clips.cover = 'cover.png';
  await page.evaluate(() => {
    const b = [...document.querySelectorAll('button,a,[role=button]')].find(e => /^(start( 3d)? tour|enter tour|begin tour|start)$/i.test(e.innerText || '') && e.getBoundingClientRect().width > 0);
    if (b) b.click();
  });
  await settle(1500);
  await page.keyboard.press('Escape').catch(() => {});

  // Tag the room thumbnails: the largest group of sibling buttons that each have an image + a label.
  const rooms = await page.evaluate(() => {
    const cand = [...document.querySelectorAll('button,[role=button],a,li,div')].filter(el => {
      const r = el.getBoundingClientRect(); if (r.width < 40 || r.width > 300 || r.height < 30 || r.height > 220) return false;
      const img = el.querySelector('img,canvas') || getComputedStyle(el).backgroundImage !== 'none';
      const t = (el.innerText || el.getAttribute('aria-label') || el.title || '').trim();
      return img && t && t.length < 60;
    });
    const groups = new Map();
    for (const el of cand) { const k = el.parentElement; if (!groups.has(k)) groups.set(k, []); groups.get(k).push(el); }
    let best = [];
    for (const g of groups.values()) if (g.length > best.length) best = g;
    return best.map((el, i) => { el.setAttribute('data-cap-room', i); return (el.innerText || el.getAttribute('aria-label') || el.title || '').trim().split('\n')[0]; });
  });
  console.log('rooms found:', rooms.length, rooms.join(' | '));
  manifest.room_names = rooms;

  // main view element = biggest canvas/img/video on screen
  await page.evaluate(() => {
    const els = [...document.querySelectorAll('canvas,img,video')].map(e => [e, e.getBoundingClientRect()]).filter(([, r]) => r.width > 0);
    els.sort((a, b) => b[1].width * b[1].height - a[1].width * a[1].height);
    if (els[0]) els[0][0].setAttribute('data-cap-main', '1');
    const st = document.createElement('style'); st.id = '__capclean'; st.disabled = true;
    st.textContent = 'body *{visibility:hidden!important} [data-cap-main], [data-cap-main] *{visibility:visible!important}';
    document.head.appendChild(st);
    window.__clean = on => { document.getElementById('__capclean').disabled = !on || !document.querySelector('[data-cap-main]'); };
    // keep re-tagging if the viewer swaps its main element
  });

  const N = Math.round(SECS * FPS);
  let fno = 0, fdir = null;
  const startClip = name => { fdir = path.join(OUT, 'rooms', name + '_frames'); fs.mkdirSync(fdir, { recursive: true }); fno = 0; };
  const snap = async () => { fno++; await page.screenshot({ path: path.join(fdir, `f${String(fno).padStart(4, '0')}.jpg`), type: 'jpeg', quality: 90 }); };
  const endClip = rel => { encode(fdir, path.join(OUT, rel)); return rel; };
  const cx = VW / 2, cy = VH * 0.45;

  async function dragClip(name, dir, clean) {
    await page.evaluate(c => __clean(c), clean);
    startClip(name);
    const dist = VW * 0.3 * dir; // gentle: stay near the tour's framed view
    await page.mouse.move(cx - dist / 2, cy + VH * 0.12); await page.mouse.down();
    for (let i = 0; i < N; i++) {
      const t = easeSoft(i / (N - 1));
      await page.mouse.move(cx - dist / 2 + dist * t, cy + VH * 0.12, { steps: 1 });
      await page.clock.runFor(DT);
      await snap();
    }
    await page.mouse.up();
    await page.evaluate(() => __clean(false));
    return endClip(path.join('rooms', name + '.mp4'));
  }
  async function pushClip(name) {
    await page.evaluate(() => __clean(true));
    startClip(name);
    await page.mouse.move(cx, cy);
    for (let i = 0; i < N; i++) {
      const t = i / (N - 1); const w = Math.sin(Math.PI * Math.min(1, t * 1.1)) * 9; // ease the zoom in, then hold
      if (w > 0.5) await page.mouse.wheel(0, -w);
      await page.clock.runFor(DT);
      await snap();
    }
    await page.evaluate(() => __clean(false));
    return endClip(path.join('rooms', name + '.mp4'));
  }
  // close any spotlight / spec card / modal a stray click may have opened
  const unstick = async () => {
    await page.keyboard.press('Escape').catch(() => {});
    await page.evaluate(() => {
      for (const b of document.querySelectorAll('button,a,[role=button]')) {
        const t = (b.innerText || b.getAttribute('aria-label') || '').trim();
        const r = b.getBoundingClientRect();
        if (r.width > 0 && /^(back to tour|close|done|×|✕)$/i.test(t)) b.click();
      }
    });
  };
  // the visible view = first canvas/img/video under the centre of the screen (viewers swap elements)
  const tagMain = () => page.evaluate(([x, y]) => {
    document.querySelectorAll('[data-cap-main]').forEach(e => e.removeAttribute('data-cap-main'));
    const hit = document.elementsFromPoint(x, y).find(e => /^(CANVAS|IMG|VIDEO)$/.test(e.tagName));
    let el = hit;
    if (!el) { // background-image div
      el = document.elementsFromPoint(x, y).find(e => getComputedStyle(e).backgroundImage !== 'none' && e.getBoundingClientRect().width > innerWidth * 0.8);
    }
    if (el) el.setAttribute('data-cap-main', '1');
    return el ? el.tagName : null;
  }, [cx, cy]);
  const openRoom = async i => {
    await unstick();
    await page.evaluate(i => { const el = document.querySelector(`[data-cap-room="${i}"]`); if (el) { el.scrollIntoView({ block: 'nearest', inline: 'center' }); el.click(); } }, i);
    await settle(2600);
    await unstick();
    await page.clock.runFor(400);
    await tagMain();
  };

  const used = new Set();
  for (let i = 0; i < Math.min(rooms.length, MAXR); i++) {
    const nm = rooms[i]; let id = slug(nm); while (used.has(id)) id += '_b'; used.add(id);
    await openRoom(i);
    const entry = { id, name: nm.replace(/\s*\(\d+\)\s*$/, ''), sub: '', clips: {} };
    entry.clips.pan = await dragClip(`${id}_pan`, i % 2 ? 1 : -1, true);
    await openRoom(i); // reset view
    entry.clips.push = await pushClip(`${id}_push`);
    await openRoom(i);
    entry.clips.ui = await dragClip(`${id}_ui`, i % 2 ? -1 : 1, false);
    // walk: UI visible, hold, then tap the next room and catch the transition
    if (i + 1 < rooms.length) {
      await openRoom(i);
      startClip(`${id}_walk`);
      for (let k = 0; k < N; k++) {
        if (k === Math.round(FPS * 1.0)) await page.evaluate(j => { const el = document.querySelector(`[data-cap-room="${j}"]`); if (el) el.click(); }, i + 1);
        if (k > FPS * 1.0 && k % 6 === 0) await page.waitForTimeout(120); // let the next image decode
        await page.clock.runFor(DT); await snap();
      }
      entry.clips.walk = endClip(path.join('rooms', `${id}_walk.mp4`));
    }
    manifest.rooms.push(entry);
    fs.writeFileSync(path.join(OUT, 'manifest.json'), JSON.stringify(manifest, null, 2)); // usable even if stopped early
    console.log('room', id, '|', nm);
  }

  // Bird's-eye / 3D floor plan, if the viewer has a button for it
  const bird = await page.evaluate(() => {
    const b = [...document.querySelectorAll('button,a,[role=button]')].find(e => /bird|3d floor|3d plan|dollhouse/i.test(e.innerText || e.getAttribute('aria-label') || '') && e.getBoundingClientRect().width > 0);
    if (b) { b.click(); return (b.innerText || '').trim(); } return null;
  });
  if (bird) {
    await settle(3000);
    startClip('birdseye'); fdir = path.join(OUT, 'birdseye_frames'); fs.mkdirSync(fdir, { recursive: true });
    const M = Math.round(6 * FPS);
    await page.mouse.move(cx - 120, cy); await page.mouse.down();
    for (let k = 0; k < M; k++) { await page.mouse.move(cx - 120 + 240 * easeSoft(k / (M - 1)), cy); await page.clock.runFor(DT); await snap(); }
    await page.mouse.up();
    encode(fdir, path.join(OUT, 'dollhouse.mp4'));
    manifest.clips.dollhouse = 'dollhouse.mp4'; manifest.dollhouse_crop = 1.0; manifest.birdseye_label = bird;
  }

  fs.writeFileSync(path.join(OUT, 'manifest.json'), JSON.stringify(manifest, null, 2));
  if (errors.length) console.log('page errors:', errors.slice(0, 5));
  console.log(`done: ${manifest.rooms.length} rooms -> ${OUT}`);
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
