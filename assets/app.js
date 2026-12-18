/* Supplementary results page: clip playback, filters, copy buttons, synced compare view. */
(function () {
  'use strict';
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var live = $('#live');
  function say(t) { live.textContent = ''; setTimeout(function () { live.textContent = t; }, 30); }

  var canHover = window.matchMedia('(hover: hover) and (pointer: fine)').matches;
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)');

  /* ---------- inline clips: play on click, and on hover with a mouse ---------- */
  var current = null; // the one inline video that is playing
  function setState(media, playing) {
    media.classList.toggle('is-playing', playing);
    var b = $('.play', media);
    if (b) {
      b.setAttribute('aria-pressed', playing ? 'true' : 'false');
      b.setAttribute('aria-label', b.getAttribute('aria-label').replace(/^(Play|Pause)/, playing ? 'Pause' : 'Play'));
    }
  }
  function play(media) {
    var v = $('video', media);
    if (current && current !== media) pause(current);
    current = media;
    var p = v.play();
    if (p && p.catch) p.catch(function () {});
    setState(media, true);
  }
  function pause(media) {
    var v = $('video', media);
    v.pause();
    media.dataset.pinned = '';
    setState(media, false);
    if (current === media) current = null;
  }
  $$('main .media').forEach(function (media) {
    var v = $('video', media), b = $('.play', media);
    if (!v || !b) return;
    b.addEventListener('click', function () {
      // A click keeps a hover-started clip playing; a second click pauses it.
      if (v.paused) { play(media); media.dataset.pinned = '1'; }
      else if (canHover && !media.dataset.pinned) { media.dataset.pinned = '1'; }
      else pause(media);
    });
    if (canHover) {
      media.addEventListener('mouseenter', function () { if (!reduce.matches && v.paused) play(media); });
      media.addEventListener('mouseleave', function () { if (!media.dataset.pinned) pause(media); });
    }
    v.addEventListener('pause', function () { setState(media, false); });
  });

  /* ---------- copy buttons ---------- */
  $$('.copy').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var text = btn.getAttribute('data-copy');
      var lab = $('span', btn);
      function done(ok) {
        lab.textContent = ok ? 'Copied' : 'Select and copy';
        say(ok ? 'Prompt copied' : 'Copy failed');
        setTimeout(function () { lab.textContent = 'Copy'; }, 1600);
      }
      if (navigator.clipboard && window.isSecureContext) {
        navigator.clipboard.writeText(text).then(function () { done(true); }, function () { done(fallback(text)); });
      } else { done(fallback(text)); }
    });
  });
  function fallback(text) {
    var ta = document.createElement('textarea');
    ta.value = text; ta.setAttribute('readonly', ''); ta.style.position = 'fixed'; ta.style.opacity = '0';
    document.body.appendChild(ta); ta.select();
    var ok = false; try { ok = document.execCommand('copy'); } catch (e) {}
    document.body.removeChild(ta); return ok;
  }

  /* ---------- filters ---------- */
  var form = $('#filters'), countEl = $('#f-count'), reset = $('#f-reset'), empty = $('#f-empty');
  function apply() {
    var f = { system: $('#f-system').value, cond: $('#f-cond').value, model: $('#f-model').value, verdict: $('#f-verdict').value };
    var shown = 0;
    if (current) pause(current);
    $$('.system').forEach(function (sec) {
      var secOn = !f.system || sec.dataset.system === f.system, anyRow = false;
      $$('.model-row', sec).forEach(function (row) {
        var rowOn = secOn && (!f.model || row.dataset.model === f.model), anyRound = false;
        $$('.round', row).forEach(function (rd) {
          var n = 0;
          $$('.clip', rd).forEach(function (c) {
            var on = rowOn && (!f.cond || c.dataset.cond === f.cond) && (!f.verdict || c.dataset.verdict === f.verdict);
            c.hidden = !on; if (on) n++;
          });
          rd.hidden = n === 0;
          $('.pair', rd).classList.toggle('single', n === 1);
          shown += n; if (n) anyRound = true;
        });
        row.hidden = !anyRound; if (anyRound) anyRow = true;
      });
      sec.hidden = !anyRow;
    });
    countEl.textContent = shown + ' of 90 clips';
    var active = f.system || f.cond || f.model || f.verdict;
    reset.hidden = !active;
    empty.hidden = shown !== 0;
  }
  form.addEventListener('change', function () {
    apply();
    var first = $('.system:not([hidden])');
    var bar = $('.filters');
    if (first && bar.getBoundingClientRect().top <= 1 && first.getBoundingClientRect().top < 0) {
      first.scrollIntoView({ behavior: reduce.matches ? 'auto' : 'smooth', block: 'start' });
    }
  });
  function clearAll() { form.reset(); apply(); say('Showing all 90 clips'); }
  reset.addEventListener('click', clearAll);
  $('#f-reset2').addEventListener('click', clearAll);

  /* ---------- compare dialog: simulation, text only and with reference, in sync ---------- */
  var dlg = $('#cmp');
  if (!dlg || typeof dlg.showModal !== 'function') return;
  var vSim = $('#cv-sim'), vText = $('#cv-text'), vRef = $('#cv-ref');
  var vids = [vSim, vText, vRef];
  var master = vText;
  var seek = $('#cmp-seek'), timeEl = $('#cmp-time'), playBtn = $('#cmp-play');
  var rate = 1, raf = 0, open = null, opener = null;

  var ICON = {
    right: '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3 8.5l3.2 3.2L13 4.8" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    flawed: '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M2.5 9.2c1.6-2.6 3.4-2.6 5.5-1s3.9 1.6 5.5-1" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg>',
    wrong: '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M4 4l8 8M12 4l-8 8" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg>'
  };
  var LABEL = { right: 'Right', flawed: 'Flawed', wrong: 'Wrong' };
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function meta(key) {
    var d = window.CLIPS[key];
    if (!d) return '';
    return '<span class="badge ' + d[0] + '">' + ICON[d[0]] + LABEL[d[0]] + '</span>' +
      '<p class="note">' + (d[1] ? esc(d[1]) : '<span class="muted">No remarks.</span>') + '</p>';
  }
  function visibleRounds() { return $$('.round').filter(function (r) { return !r.hidden && !r.closest('[hidden]'); }); }

  function load(round) {
    open = round;
    var s = round.dataset.system, m = round.dataset.model, r = round.dataset.round;
    $('#cmp-title').innerHTML = esc(window.SYSNAMES[s]) + ' <span class="muted">\u00b7 ' + esc(window.MODELNAMES[m]) + ' \u00b7 round ' + r + '</span>';
    pauseAll();
    vSim.poster = 'references/' + s + '.jpg'; vSim.src = 'references/' + s + '.mp4';
    vText.poster = 'clips/' + s + '/text_' + m + '_r' + r + '.jpg'; vText.src = 'clips/' + s + '/text_' + m + '_r' + r + '.mp4';
    vRef.poster = 'clips/' + s + '/reference_' + m + '_r' + r + '.jpg'; vRef.src = 'clips/' + s + '/reference_' + m + '_r' + r + '.mp4';
    vids.forEach(function (v) { v.preload = 'auto'; v.playbackRate = rate; v.load(); });
    $('#cm-text').innerHTML = meta(s + '|text|' + m + '|' + r);
    $('#cm-ref').innerHTML = meta(s + '|reference|' + m + '|' + r);
    seek.value = 0; tick();
    var list = visibleRounds(), i = list.indexOf(round);
    $('#cmp-prev').disabled = i <= 0; $('#cmp-next').disabled = i < 0 || i >= list.length - 1;
  }
  function playAll() {
    vids.forEach(function (v) { v.currentTime = master.currentTime || 0; var p = v.play(); if (p && p.catch) p.catch(function () {}); });
    playBtn.classList.add('is-playing'); playBtn.setAttribute('aria-label', 'Pause');
    cancelAnimationFrame(raf); raf = requestAnimationFrame(loop);
  }
  function pauseAll() {
    vids.forEach(function (v) { v.pause(); });
    playBtn.classList.remove('is-playing'); playBtn.setAttribute('aria-label', 'Play');
    cancelAnimationFrame(raf);
  }
  function loop() {
    var t = master.currentTime;
    vids.forEach(function (v) {
      if (v === master || v.readyState < 2) return;
      var d = v.duration || 5;
      var want = Math.min(t, d - 0.02);
      if (Math.abs(v.currentTime - want) > 0.08) v.currentTime = want;
      if (v.paused && !master.paused) { var p = v.play(); if (p && p.catch) p.catch(function () {}); }
    });
    tick();
    raf = requestAnimationFrame(loop);
  }
  function tick() {
    var d = master.duration || 5;
    seek.max = d.toFixed(2);
    seek.value = master.currentTime || 0;
    timeEl.textContent = (master.currentTime || 0).toFixed(2) + ' / ' + d.toFixed(2) + ' s';
  }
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
    var list = visibleRounds(), i = list.indexOf(open);
    var nx = list[i + dir];
    if (nx) { load(nx); playAll(); }
  }
  $('#cmp-prev').addEventListener('click', function () { step(-1); });
  $('#cmp-next').addEventListener('click', function () { step(1); });
  $('#cmp-close').addEventListener('click', function () { dlg.close(); });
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
    if (opener && open) {
      var b = $('.cmp-open', open);
      (b || opener).focus();
    }
  });
  $$('.cmp-open').forEach(function (b) {
    b.addEventListener('click', function () {
      if (current) pause(current);
      opener = b;
      load(b.closest('.round'));
      dlg.showModal();
      playAll();
    });
  });
})();
