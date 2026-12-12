(function () {
  var params = new URLSearchParams(window.location.search);
  if (params.get("mode") !== "daily" && !params.has("daily")) return;
  var date = params.get("daily");
  if (!date || !/^\d{4}-\d{2}-\d{2}$/.test(date)) {
    date = new Date().toISOString().slice(0, 10);
  }
  window.DAILY_CHALLENGE_DATE = date;
  var h = 2166136261;
  for (var i = 0; i < date.length; i++) {
    h ^= date.charCodeAt(i);
    h = Math.imul(h, 16777619);
  }
  var state = h >>> 0;
  window.hubRandom = function () {
    state = (state + 0x6d2b79f5) | 0;
    var t = Math.imul(state ^ (state >>> 15), 1 | state);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
  document.documentElement.classList.add("is-daily-challenge");
  if (window.hubTrack) {
    window.hubTrack("daily_start", { challenge_date: date, game_id: "classic-2048" });
  }
})();
