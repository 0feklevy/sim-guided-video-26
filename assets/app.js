/* Supplementary results: inline playback, copy, deep links, synced Compare view. */
(function () {
  'use strict';
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var live = $('#live');
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)');
  function say(t) { live.textContent = ''; setTimeout(function () { live.textContent = t; }, 30); }
  function playSafe(v) { var p = v.play(); if (p && p.catch) p.catch(function () {}); }
  function base() { return location.href.split('#')[0]; }

  /* ---------- teaser: autoplays muted; paused for reduced motion ---------- */
  var tvids = $$('.teaser video'), tbtn = $('#teaser-toggle');
  function teaser(on) {
    tvids.forEach(function (v) { if (on) { v.currentTime = 0; playSafe(v); } else v.pause(); });
    if (tbtn) { tbtn.textContent = on ? 'Pause' : 'Play'; tbtn.setAttribute('aria-pressed', on ? 'false' : 'true'); }
  }
  if (reduce.matches) teaser(false);
  if (tbtn) tbtn.addEventListener('click', function () { teaser(tvids[0].paused); });

  /* ---------- inline clips: the poster is an image until first play ---------- */
  var current = null;
  function stop(fr) {
    var v = $('video', fr); if (v) v.pause();
    fr.setAttribute('aria-pressed', 'false');
    fr.setAttribute('aria-label', fr.getAttribute('aria-label').replace(/^Pause/, 'Play'));
    if (current === fr) current = null;
  }
  function start(fr) {
    if (current && current !== fr) stop(current);
    var v = $('video', fr);
    if (!v) {
      var img = $('img', fr);
      v = document.createElement('video');
      v.muted = true; v.loop = true; v.playsInline = true; v.setAttribute('playsinline', '');
      v.poster = img.getAttribute('src'); v.src = fr.dataset.src; v.width = img.width; v.height = img.height;
      fr.replaceChild(v, img);
    }
    playSafe(v);
    fr.setAttribute('aria-pressed', 'true');
    fr.setAttribute('aria-label', fr.getAttribute('aria-label').replace(/^Play/, 'Pause'));
    current = fr;
  }
  $$('main .frame').forEach(function (fr) {
    fr.addEventListener('click', function () { if (fr.getAttribute('aria-pressed') === 'true') stop(fr); else start(fr); });
  });

  /* ---------- copy: prompts, BibTeX, clip links ---------- */
  function copy(text, btn, msg) {
    var old = btn.textContent;
    function done(ok) {
      btn.textContent = ok ? 'Copied' : 'Copy failed';
      say(ok ? msg : 'Copy failed');
      setTimeout(function () { btn.textContent = old; }, 1600);
    }
    if (navigator.clipboard && window.isSecureContext) {
      navigator.clipboard.writeText(text).then(function () { done(true); }, function () { done(fallback(text)); });
    } else done(fallback(text));
  }
  function fallback(text) {
    var ta = document.createElement('textarea');
    ta.value = text; ta.setAttribute('readonly', ''); ta.style.position = 'fixed'; ta.style.opacity = '0';
    document.body.appendChild(ta); ta.select();
    var ok = false; try { ok = document.execCommand('copy'); } catch (e) {}
    document.body.removeChild(ta); return ok;
  }
  $$('.copy').forEach(function (b) { b.addEventListener('click', function () { copy(b.getAttribute('data-copy'), b, 'Copied'); }); });
  $$('.clip .lnk[data-id]').forEach(function (b) {
    b.addEventListener('click', function () { copy(base() + '#' + b.dataset.id, b, 'Link copied'); });
  });

  /* ---------- compare dialog ---------- */
  var dlg = $('#cmp');
  var hasDialog = dlg && typeof dlg.showModal === 'function';
  var vSim = $('#cv-sim'), vText = $('#cv-text'), vRef = $('#cv-ref');
  var vids = [vSim, vRef, vText], master = vSim;
  var seek = $('#cmp-seek'), timeEl = $('#cmp-time'), playBtn = $('#cmp-play'), linkBtn = $('#cmp-link');
  var rate = 1, raf = 0, cur = null, opener = null;
  var MARK = { right: '\u2713', flawed: '\u223c', wrong: '\u2717' };
  var WORD = { right: 'Right', flawed: 'Right with a flaw', wrong: 'Wrong' };
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function meta(key, url) {
    var d = window.CLIPS[key]; if (!d) return '';
    return '<span class="mk ' + d[0] + '" aria-hidden="true">' + MARK[d[0]] + '</span> <span class="vw">' + WORD[d[0]] + '.</span> ' + esc(d[1]) +
      ' <a class="mp4" href="' + url + '.mp4">MP4</a>';
  }
  function clipUrl(s, c, m, r) { return 'clips/' + s + '/' + c + '_' + m + '_r' + r; }
  function orderIndex(s, m, r) {
    for (var i = 0; i < window.ORDER.length; i++) { var o = window.ORDER[i]; if (o[0] === s && o[1] === m && o[2] === +r) return i; }
    return -1;
  }

  function load(s, m, r, cond) {
    cur = { s: s, m: m, r: +r, cond: cond || null };
    $('#cmp-title').innerHTML = esc(window.SYSNAMES[s]) + ' <span>\u00b7 ' + esc(window.MODELNAMES[m]) + ', round ' + r + '</span>';
    pauseAll();
    vSim.poster = 'references/' + s + '.jpg'; vSim.src = 'references/' + s + '.mp4';
    vRef.poster = clipUrl(s, 'reference', m, r) + '.jpg'; vRef.src = clipUrl(s, 'reference', m, r) + '.mp4';
    vText.poster = clipUrl(s, 'text', m, r) + '.jpg'; vText.src = clipUrl(s, 'text', m, r) + '.mp4';
    vids.forEach(function (v) { v.preload = 'auto'; v.load(); v.playbackRate = rate; });
    $('#cm-ref').innerHTML = meta(s + '|reference|' + m + '|' + r, clipUrl(s, 'reference', m, r));
    $('#cm-text').innerHTML = meta(s + '|text|' + m + '|' + r, clipUrl(s, 'text', m, r));
    $('#cm-sim').innerHTML = 'The true motion, 5.0 s. <a class="mp4" href="references/' + s + '.mp4">MP4</a>';
    $$('.cmp-cell').forEach(function (c) { c.classList.toggle('is-linked', !!cond && c.dataset.cond === cond); });
    linkBtn.hidden = !cond;
    seek.value = 0; tick();
    var i = orderIndex(s, m, r);
    $('#cmp-prev').disabled = i <= 0; $('#cmp-next').disabled = i < 0 || i >= window.ORDER.length - 1;
  }
  function playAll() {
    vids.forEach(function (v) { v.playbackRate = rate; playSafe(v); });
    playBtn.textContent = 'Pause';
    cancelAnimationFrame(raf); raf = requestAnimationFrame(loop);
  }
  function pauseAll() {
    vids.forEach(function (v) { v.pause(); });
    playBtn.textContent = 'Play';
    cancelAnimationFrame(raf);
  }
  function loop() {
    var t = master.currentTime;
    vids.forEach(function (v) {
      if (v === master || v.readyState < 2) return;
      var want = Math.min(t, (v.duration || 5) - 0.02);
      if (Math.abs(v.currentTime - want) > 0.08) v.currentTime = want;
      if (v.paused && !master.paused) playSafe(v);
    });
    tick();
    raf = requestAnimationFrame(loop);
  }
  function tick() {
    var d = master.duration || 5;
    seek.max = d.toFixed(2); seek.value = master.currentTime || 0;
    timeEl.textContent = (master.currentTime || 0).toFixed(2) + ' s';
  }
  function show(s, m, r, cond, from) {
    if (!hasDialog) return;
    if (current) stop(current);
    teaser(false);
    opener = from || null;
    load(s, m, r, cond);
    if (!dlg.open) { dlg.showModal(); $('#cmp-title').focus(); }
    playAll();
  }
  if (hasDialog) {
    playBtn.addEventListener('click', function () { if (master.paused) playAll(); else pauseAll(); });
    seek.addEventListener('input', function () {
      var t = parseFloat(seek.value);
      vids.forEach(function (v) { try { v.currentTime = Math.min(t, (v.duration || 5) - 0.02); } catch (e) {} });
      tick();
    });
    master.addEventListener('loadedmetadata', tick);
    master.addEventListener('timeupdate', function () { if (master.paused) tick(); });
    $$('.speed button').forEach(function (b) {
      b.addEventListener('click', function () {
        rate = parseFloat(b.dataset.rate);
        $$('.speed button').forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
        vids.forEach(function (v) { v.playbackRate = rate; });
      });
    });
    function step(dir) {
      if (!cur) return;
      var o = window.ORDER[orderIndex(cur.s, cur.m, cur.r) + dir];
      if (!o) return;
      load(o[0], o[1], o[2], cur.cond); playAll();
      if (cur.cond) { var id = o[0] + '/' + cur.cond + '/' + o[1] + '/r' + o[2]; history.replaceState(null, '', '#' + id); target(id, false); }
    }
    $('#cmp-prev').addEventListener('click', function () { step(-1); });
    $('#cmp-next').addEventListener('click', function () { step(1); });
    $('#cmp-close').addEventListener('click', function () { dlg.close(); });
    linkBtn.addEventListener('click', function () {
      if (cur && cur.cond) copy(base() + '#' + cur.s + '/' + cur.cond + '/' + cur.m + '/r' + cur.r, linkBtn, 'Link copied');
    });
    dlg.addEventListener('click', function (e) { if (e.target === dlg) dlg.close(); });
    dlg.addEventListener('keydown', function (e) {
      if (e.target.tagName === 'INPUT') return;
      if (e.key === 'ArrowRight') { e.preventDefault(); step(1); }
      else if (e.key === 'ArrowLeft') { e.preventDefault(); step(-1); }
      else if (e.key === ' ' && e.target.tagName !== 'BUTTON') { e.preventDefault(); playBtn.click(); }
    });
    dlg.addEventListener('close', function () {
      pauseAll();
      vids.forEach(function (v) { v.removeAttribute('src'); v.load(); });
      var t = $('.clip.is-target');
      var f = opener || (t && $('.thumb', t));
      if (f) f.focus({ preventScroll: !!t });
    });
    $$('.cmp-open').forEach(function (b) {
      b.addEventListener('click', function () { show(b.dataset.sys, b.dataset.model, b.dataset.round, null, b); });
    });
  }

  /* ---------- deep links: #<system>/<text|reference>/<model>/r<n> and #<system> ---------- */
  var CLIP_RE = /^([a-z0-9_-]+)\/(text|reference)\/(kling|seedance|omni)\/r([123])$/;
  var OLD_RE = /^([a-z0-9_-]+)-(kling|seedance|omni)-r([123])$/; // links from the first version of this page
  function target(id, scroll) {
    $$('.clip.is-target').forEach(function (c) { c.classList.remove('is-target'); });
    var el = document.getElementById(id);
    if (!el) return null;
    el.classList.add('is-target');
    var r = el.getBoundingClientRect();
    if (scroll && (r.top < 0 || r.bottom > window.innerHeight)) el.scrollIntoView({ block: 'center', behavior: 'auto' });
    return el;
  }
  function route() {
    var h = decodeURIComponent(location.hash.slice(1));
    if (!h) return;
    var o = OLD_RE.exec(h);
    if (o && !document.getElementById(h)) { h = o[1] + '/text/' + o[2] + '/r' + o[3]; history.replaceState(null, '', '#' + h); }
    var m = CLIP_RE.exec(h);
    if (m && document.getElementById(h)) {
      target(h, true);
      show(m[1], m[3], m[4], m[2], null);
      say('Opened ' + window.SYSNAMES[m[1]] + ', ' + window.MODELNAMES[m[3]] + ', round ' + m[4]);
    } else if (hasDialog && dlg.open) {
      dlg.close();
    }
  }
  window.addEventListener('hashchange', route);
  // Same link clicked twice: the hash does not change, so route by hand.
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[href^="#"]');
    if (a && a.getAttribute('href') === location.hash && CLIP_RE.test(location.hash.slice(1))) { e.preventDefault(); route(); }
  });
  if (document.readyState === 'complete') route();
  else window.addEventListener('load', route);
})();
