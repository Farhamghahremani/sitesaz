// Sitesaz — live "open now" badge + today's row highlight. Farham Ghahremani, MIT.
(function () {
  var badge = document.querySelector('.badge[data-hours]');
  var keys = ['sun', 'mon', 'tue', 'wed', 'thu', 'fri', 'sat'];
  var now = new Date();
  var tz = badge && badge.dataset.tz;
  if (tz) { try { now = new Date(now.toLocaleString('en-US', { timeZone: tz })); } catch (e) {} }
  var today = keys[now.getDay()];
  var row = document.querySelector('.hours tr[data-day="' + today + '"]');
  if (row) row.classList.add('today');
  if (!badge) return;
  var hours = JSON.parse(badge.dataset.hours), days = JSON.parse(badge.dataset.days);
  var i = days.indexOf(today), mins = now.getHours() * 60 + now.getMinutes(), open = false;
  if (i >= 0 && hours[i] !== 'closed') {
    hours[i].split(',').forEach(function (r) {
      var p = r.trim().split('-').map(function (t) { var x = t.split(':'); return +x[0] * 60 + +x[1]; });
      if (p[1] < p[0]) p[1] += 1440; // past midnight
      if (mins >= p[0] && mins < p[1]) open = true;
    });
  }
  badge.textContent = open ? badge.dataset.open : badge.dataset.closed;
  badge.classList.add(open ? 'open' : 'closed');
})();
