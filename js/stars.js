/* Fills in the GitHub star count on the footer button. The page works without it: the button
   keeps reading "Star us" if this does not run or GitHub does not answer. One request to
   api.github.com (the same company that hosts this site); nothing is stored. */
(function () {
  var el = document.querySelector('.gh-stars');
  if (!el || !window.fetch) return;
  fetch('https://api.github.com/repos/tangodowngame/tangodowngame.github.io', { headers: { Accept: 'application/vnd.github+json' } })
    .then(function (r) { return r.ok ? r.json() : Promise.reject(); })
    .then(function (d) {
      var n = d.stargazers_count;
      if (typeof n !== 'number' || n < 1) return;
      el.textContent = (n >= 1000 ? (n / 1000).toFixed(1).replace('.0', '') + 'K' : n) + (n === 1 ? ' star' : ' stars');
    })
    .catch(function () {});
})();
