/* ONE loader: the page carries the shared data (window.ONE_CORE). It picks the company reality (data pack) to show,
 * fetches that pack's data (packs/<pack>/data.json), then starts the portal (one.js).
 * Choice order: ?pack= in the address, then the last choice saved in this browser, then the default named in one.config.json. */
(function () {
  "use strict";
  var C = window.ONE_CORE, ids = C.packs.map(function (p) { return p.id; });
  var store = { get: function () { try { return localStorage.getItem("one.pack"); } catch (e) { return null; } }, set: function (v) { try { localStorage.setItem("one.pack", v); } catch (e) {} } };
  var q = new URLSearchParams(location.search).get("pack");
  var id = q && ids.indexOf(q) >= 0 ? q : store.get();
  if (ids.indexOf(id) < 0) id = C.defaultPack;
  if (q && ids.indexOf(q) >= 0) store.set(q);
  window.ONE_SETPACK = function (to) { store.set(to); var u = new URL(location.href); u.searchParams.delete("pack"); var h = location.hash || "#/"; h = /^#\/news\//.test(h) ? "#/news" : /^#\/(scenario|ev|event|moc|ci)\//.test(h) ? (h.indexOf("#/scenario/") === 0 ? "#/scenario/" + to : "#/") : h; location.href = u.pathname + u.search + h; if (u.pathname + u.search === location.pathname + location.search) location.reload(); };
  // the picker in the rail
  var sel = document.getElementById("packSel");
  if (sel) {
    sel.innerHTML = C.packs.map(function (p) { return '<option value="' + p.id + '"' + (p.id === id ? " selected" : "") + ">" + p.name.replace(/</g, "&lt;") + "</option>"; }).join("");
    sel.addEventListener("change", function () { window.ONE_SETPACK(sel.value); });
  }
  var main = document.getElementById("main");
  var name = (C.packs.filter(function (p) { return p.id === id; })[0] || {}).name || id;
  main.innerHTML = '<p class="loading">Loading ' + name.replace(/</g, "&lt;") + "…</p>";
  fetch("packs/" + id + "/data.json?v=" + encodeURIComponent(C.built)).then(function (r) { if (!r.ok) throw new Error(r.status + " " + r.statusText); return r.json(); }).then(function (pd) {
    window.ONE_DATA = Object.assign({}, C, pd);
    var s = document.createElement("script"); s.src = "one.js?v=" + encodeURIComponent(C.built); document.body.appendChild(s);
  }).catch(function (e) {
    main.innerHTML = '<div class="panel" style="margin:40px auto;max-width:640px"><h2>The data for “' + name.replace(/</g, "&lt;") + '” did not load</h2><p>' + String(e.message || e).replace(/</g, "&lt;") +
      '</p><p class="muted">If you opened the page as a file, it needs to be served by a web server (the live site at oms.cynmark.app is). <a href="#" onclick="localStorage.removeItem(\'one.pack\');location.reload();return false">Load the default</a>.</p></div>';
  });
})();
