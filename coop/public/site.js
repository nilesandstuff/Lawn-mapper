// "Are you sure" on delete buttons, the copy button, and shrinking photos.
document.addEventListener('submit', function (e) {
  if (e.target.method === 'post' && e.target.closest('#live .vote') && window.fetch) {
    e.preventDefault();
    var b = e.submitter;
    vote(e.target, b && b.name === 'place' ? b.value : null);
    return;
  }
  var ticked = e.target.querySelector('input[data-ask]:checked');
  var ask = e.target.getAttribute('data-ask') || (ticked && ticked.getAttribute('data-ask'));
  if (ask && !confirm(ask)) { e.preventDefault(); return; }
  // no double posts from tapping twice
  if (e.target.sent) { e.preventDefault(); return; }
  e.target.sent = true;
});
window.addEventListener('pageshow', function () {
  Array.prototype.forEach.call(document.forms, function (f) { f.sent = false; });
});

// The projects page: votes go through without reloading, and the list comes
// back in its new order with the project you touched kept where it was.
var asked = 0, timer, line = Promise.resolve();
function vote(form, place) {
  clearTimeout(timer);
  var mine = ++asked;
  var data = new FormData(form);
  if (place) data.set('place', place);
  var id = form.closest('.item').id, to = form.action;
  // one at a time, so two quick votes don't write over each other
  line = line.then(function () {
    return fetch(to, { method: 'POST', body: data, headers: { 'X-Live': '1' } });
  }).then(function (res) {
    if (res.redirected || !res.ok) throw new Error('signed out, or something broke');
    return res.text();
  }).then(function (html) {
    if (mine !== asked) return; // something newer is on its way
    var old = document.getElementById(id);
    var top = old ? old.getBoundingClientRect().top : 0;
    document.getElementById('live').innerHTML = html;
    var now = document.getElementById(id);
    if (now) window.scrollBy(0, now.getBoundingClientRect().top - top);
  }).catch(function () { location.reload(); });
}
document.addEventListener('input', function (e) {
  if (!e.target.classList.contains('rank')) return;
  clearTimeout(timer);
  asked++; // still typing, so don't redraw under them
  if (/^\s*[1-9]\d*\s*$/.test(e.target.value)) timer = setTimeout(function () { vote(e.target.form); }, 800);
});
document.addEventListener('change', function (e) {
  if (e.target.hasAttribute('data-go')) e.target.form.submit();
});

document.addEventListener('click', function (e) {
  var id = e.target.getAttribute && e.target.getAttribute('data-copy');
  if (!id) return;
  var box = document.getElementById(id);
  box.select();
  if (navigator.clipboard) navigator.clipboard.writeText(box.value);
  else document.execCommand('copy');
  e.target.textContent = 'Copied';
});

// Phone photos are several MB. Make them 1600px before they are sent; this
// also drops the location the phone puts in them.
var photo = document.getElementById('photo');
if (photo) photo.addEventListener('change', function () {
  var file = photo.files[0];
  if (!file) return;
  var save = photo.form.querySelector('button');
  var url = URL.createObjectURL(file);
  var img = new Image();
  function done() { URL.revokeObjectURL(url); save.disabled = false; }
  save.disabled = true;
  img.onerror = done;
  img.onload = function () {
    var scale = Math.min(1, 1600 / Math.max(img.naturalWidth, img.naturalHeight));
    var c = document.createElement('canvas');
    c.width = Math.round(img.naturalWidth * scale);
    c.height = Math.round(img.naturalHeight * scale);
    var g = c.getContext('2d');
    g.fillStyle = '#fff';
    g.fillRect(0, 0, c.width, c.height);
    g.drawImage(img, 0, 0, c.width, c.height);
    c.toBlob(function (blob) {
      try {
        var list = new DataTransfer();
        list.items.add(new File([blob], 'photo.jpg', { type: 'image/jpeg' }));
        photo.files = list.files;
      } catch (err) { /* sent as it was */ }
      done();
    }, 'image/jpeg', 0.85);
  };
  img.src = url;
});
