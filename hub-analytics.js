(function () {
  var id = (window.HUB_GA4_MEASUREMENT_ID || "").trim();
  if (!id || id.indexOf("G-") !== 0 || id.indexOf("XXXX") !== -1) return;
  var s = document.createElement("script");
  s.async = true;
  s.src = "https://www.googletagmanager.com/gtag/js?id=" + encodeURIComponent(id);
  document.head.appendChild(s);
  window.dataLayer = window.dataLayer || [];
  window.gtag = function () { window.dataLayer.push(arguments); };
  window.gtag("js", new Date());
  window.gtag("config", id, { send_page_view: true });
  window.hubTrack = function (name, params) {
    window.gtag("event", name, params || {});
  };
  window.hubTrack("page_view", { page_location: location.href, page_title: document.title });
})();
