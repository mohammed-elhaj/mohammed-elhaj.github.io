(function () {
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var turns = Array.prototype.slice.call(document.querySelectorAll('#transcript .turn'));
  var timer = document.querySelector('.timer');
  var replay = document.getElementById('replay');
  if (!turns.length) return;

  var DELAYS = [400, 1500, 1300, 1000, 1500, 1500, 1500]; // pause before each turn
  var handles = [];
  var clock = null;

  function clear() {
    handles.forEach(clearTimeout);
    handles = [];
    if (clock) { clearInterval(clock); clock = null; }
    turns.forEach(function (t) { t.classList.remove('typing'); });
  }

  function showAll() {
    clear();
    turns.forEach(function (t) { t.classList.remove('pending'); });
    if (timer) timer.textContent = '00:41';
  }

  function play() {
    clear();
    turns.forEach(function (t) { t.classList.add('pending'); });
    var start = Date.now();
    if (timer) {
      timer.textContent = '00:00';
      clock = setInterval(function () {
        var s = Math.min(41, Math.floor((Date.now() - start) / 230));
        timer.textContent = '00:' + (s < 10 ? '0' : '') + s;
      }, 120);
    }
    var at = 0;
    turns.forEach(function (t, i) {
      at += DELAYS[i] || 1200;
      handles.push(setTimeout(function () {
        turns.forEach(function (o) { o.classList.remove('typing'); });
        t.classList.remove('pending');
        if (i < turns.length - 1) t.classList.add('typing');
        if (i === turns.length - 1 && clock) { clearInterval(clock); clock = null; if (timer) timer.textContent = '00:41'; }
      }, at));
    });
  }

  document.documentElement.classList.add('js');
  if (reduce) { showAll(); } else {
    // start when the call is on screen
    var call = document.querySelector('.call');
    if ('IntersectionObserver' in window) {
      turns.forEach(function (t) { t.classList.add('pending'); });
      var io = new IntersectionObserver(function (entries) {
        if (entries[0].isIntersecting) { io.disconnect(); play(); }
      }, { threshold: 0.35 });
      io.observe(call);
    } else { play(); }
  }
  if (replay) replay.addEventListener('click', function () { reduce ? showAll() : play(); });
})();
