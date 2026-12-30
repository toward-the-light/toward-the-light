/* Read-aloud pilot using the browser's built-in speech synthesis (Web Speech API).
   Adds a "Listen" button after the chapter title on pages that include this file.
   Reads the main chapter text; skips navigation, crumbs and the notes section,
   and never speaks footnote markers or epigraph source lines. */
(function () {
  'use strict';
  if (!('speechSynthesis' in window)) return;
  var main = document.querySelector('main.chapter');
  if (!main) return;

  var synth = window.speechSynthesis;

  // ---- Control bar -------------------------------------------------------
  var bar = document.createElement('div');
  bar.className = 'listen-bar';
  bar.innerHTML =
    '<button type="button" class="listen-btn" id="listenToggle">🔊 Listen</button>' +
    '<button type="button" class="listen-btn" id="listenStop" hidden>⏹ Stop</button>' +
    '<label class="listen-rate" id="listenRateLabel" hidden>Speed ' +
    '<select id="listenRate">' +
    '<option value="0.85">0.85×</option>' +
    '<option value="1" selected>1×</option>' +
    '<option value="1.15">1.15×</option>' +
    '<option value="1.3">1.3×</option>' +
    '</select></label>' +
    '<span class="listen-note" id="listenNote" role="status"></span>';
  var h1 = main.querySelector('h1');
  h1.insertAdjacentElement('afterend', bar);

  var toggle = bar.querySelector('#listenToggle');
  var stopBtn = bar.querySelector('#listenStop');
  var rateSel = bar.querySelector('#listenRate');
  var rateLabel = bar.querySelector('#listenRateLabel');
  var note = bar.querySelector('#listenNote');

  // ---- Voice selection ---------------------------------------------------
  var voice = null;
  function pickVoice() {
    var vs = synth.getVoices();
    voice =
      vs.find(function (v) { return /^en[-_]GB/i.test(v.lang) && /natural|online/i.test(v.name); }) ||
      vs.find(function (v) { return /^en[-_]GB/i.test(v.lang); }) ||
      vs.find(function (v) { return /^en/i.test(v.lang); }) ||
      null;
  }
  pickVoice();
  if (typeof synth.onvoiceschanged !== 'undefined') synth.onvoiceschanged = pickVoice;

  // ---- Readable content --------------------------------------------------
  var blocks = Array.prototype.filter.call(
    main.querySelectorAll('h1, h2.csec, h3, p'),
    function (el) {
      return !el.closest('.fn') && !el.closest('nav') && !el.closest('.listen-bar') &&
             !el.classList.contains('crumbs');
    }
  );

  function textOf(el) {
    var clone = el.cloneNode(true);
    Array.prototype.forEach.call(clone.querySelectorAll('sup, .source'), function (n) { n.remove(); });
    return clone.textContent.replace(/\s+/g, ' ').trim();
  }

  var chunks = [];
  function buildChunks() {
    chunks = [];
    blocks.forEach(function (el) {
      var rest = textOf(el);
      if (!rest) return;
      // Long paragraphs are split at sentence/clause boundaries: some browsers
      // (notably desktop Chrome) cut off very long single utterances.
      while (rest.length > 220) {
        var cut = rest.lastIndexOf('. ', 220);
        if (cut < 60) cut = rest.lastIndexOf('; ', 220);
        if (cut < 60) cut = rest.lastIndexOf(', ', 220);
        if (cut < 60) cut = rest.lastIndexOf(' ', 220);
        if (cut < 60) cut = 220;
        chunks.push({ el: el, text: rest.slice(0, cut + 1).trim() });
        rest = rest.slice(cut + 1).trim();
      }
      if (rest) chunks.push({ el: el, text: rest });
    });
  }

  // ---- Playback state ----------------------------------------------------
  var idx = 0, playing = false, paused = false, gen = 0, currentEl = null;

  function clearHighlight() {
    if (currentEl) currentEl.classList.remove('speaking');
    currentEl = null;
  }
  function resetUI(msg) {
    playing = false;
    paused = false;
    toggle.textContent = '🔊 Listen';
    stopBtn.hidden = true;
    rateLabel.hidden = true;
    note.textContent = msg || '';
    clearHighlight();
  }
  function failMsg() {
    var n = 0;
    try { n = synth.getVoices().length; } catch (e) {}
    return 'No speech voice is available in this browser (voices found: ' + n +
           '). Try a recent Chrome, Edge or Safari — or a smartphone.';
  }
  function speakNext() {
    if (idx >= chunks.length) { resetUI(); return; }
    var c = chunks[idx];
    var g = gen;
    var started = false;
    var u = new SpeechSynthesisUtterance(c.text);
    if (voice) u.voice = voice;
    u.lang = voice ? voice.lang : 'en-GB';
    u.rate = parseFloat(rateSel.value);
    u.onstart = function () {
      started = true;
      if (currentEl !== c.el) { // only re-scroll when the paragraph changes
        clearHighlight();
        currentEl = c.el;
        c.el.classList.add('speaking');
        var r = c.el.getBoundingClientRect();
        if (r.top < 0 || r.bottom > window.innerHeight) {
          c.el.scrollIntoView({ block: 'center', behavior: 'smooth' });
        }
      }
    };
    u.onend = function () {
      if (g !== gen || !playing) return; // stopped or restarted meanwhile
      if (!started) { resetUI(failMsg()); return; } // engine failed silently (no voices)
      idx++;
      speakNext();
    };
    u.onerror = function () {
      if (g !== gen) return;
      if (u.error === 'canceled' || u.error === 'interrupted') return;
      resetUI(failMsg());
    };
    synth.speak(u);
  }

  toggle.addEventListener('click', function () {
    if (!playing) {
      buildChunks();
      if (!chunks.length) return;
      idx = 0;
      gen++;
      note.textContent = '';
      playing = true;
      toggle.textContent = '⏸ Pause';
      stopBtn.hidden = false;
      rateLabel.hidden = false;
      synth.cancel();
      speakNext();
    } else if (!paused) {
      // Firefox on Linux ignores speechSynthesis.pause(), so pause is
      // implemented as cancel + resume-from-current-sentence instead.
      paused = true;
      gen++;
      synth.cancel();
      toggle.textContent = '▶ Resume';
    } else {
      paused = false;
      toggle.textContent = '⏸ Pause';
      speakNext(); // re-read the current sentence
    }
  });

  stopBtn.addEventListener('click', function () {
    playing = false;
    gen++;
    synth.cancel();
    resetUI();
  });

  rateSel.addEventListener('change', function () {
    if (!playing) return;
    gen++;
    synth.cancel();
    if (!paused) speakNext(); // restart current chunk at the new rate
  });

  window.addEventListener('beforeunload', function () { synth.cancel(); });
})();
