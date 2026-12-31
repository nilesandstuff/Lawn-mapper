// "Are you sure" on delete buttons, the copy button, and shrinking photos.
document.addEventListener('submit', function (e) {
  var ask = e.target.getAttribute('data-ask');
  if (ask && !confirm(ask)) { e.preventDefault(); return; }
  // no double posts from tapping twice
  if (e.target.sent) { e.preventDefault(); return; }
  e.target.sent = true;
});
window.addEventListener('pageshow', function () {
  Array.prototype.forEach.call(document.forms, function (f) { f.sent = false; });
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
