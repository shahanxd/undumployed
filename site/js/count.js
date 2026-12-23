// Counts page visits with Vercel Web Analytics. No cookies. Only runs on the live site.
// Everything after ? or # is dropped first, so searches, filters and shared saved lists are never sent.
(function () {
  if (location.hostname !== 'undumployed.vercel.app') return;
  window.va = window.va || function () { (window.vaq = window.vaq || []).push(arguments); };
  window.va('beforeSend', function (event) {
    return Object.assign({}, event, { url: event.url.split(/[?#]/)[0] });
  });
  var s = document.createElement('script');
  s.src = '/_vercel/insights/script.js';
  s.defer = true;
  document.head.appendChild(s);
})();
