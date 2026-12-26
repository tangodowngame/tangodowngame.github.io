/* The armoury page: a grid of everything in the open source armoury, and a page of pictures for
   each item. The address after the # says which item is open, so links and the Back button work.
   The items come from js/armoury-data.js. Nothing is stored and nothing is fetched from elsewhere. */
(function () {
  var Vue = window.Vue, ref = Vue.ref, computed = Vue.computed;
  var KINDS = window.ARMOURY.kinds, ITEMS = window.ARMOURY.items;
  var REPO = 'https://github.com/tangodowngame/tango-down-armoury';
  var ORDER = Object.keys(KINDS);
  // Look for "Skorpion" and find "Škorpion": letters are compared without their accents.
  function plain(text) { return text.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase(); }

  // What else finds an item: its type, its country and the options it comes with.
  function extras(g) {
    return (g.real || []).filter(function (row) { return row[0] === 'Type' || row[0] === 'Country'; })
      .concat((g.fits || []).map(function (fit) { return fit[1].map(function (c) { return c[0]; }).join(' '); })).join(' ');
  }

  ITEMS.sort(function (a, b) {
    return ORDER.indexOf(a.kind) - ORDER.indexOf(b.kind) || a.name.localeCompare(b.name);
  });

  Vue.createApp({
    setup: function () {
      var kind = ref(''), find = ref(''), open = ref(''), at = ref(0);

      var kinds = computed(function () {
        return [{ id: '', name: 'Everything', count: ITEMS.length }].concat(ORDER.map(function (id) {
          return { id: id, name: KINDS[id], count: ITEMS.filter(function (g) { return g.kind === id; }).length };
        }));
      });
      var shown = computed(function () {
        var words = plain(find.value).split(/\s+/);
        return ITEMS.filter(function (g) {
          var text = plain([g.name, g.calibre, KINDS[g.kind], extras(g)].join(' '));
          return (!kind.value || g.kind === kind.value) && words.every(function (w) { return text.includes(w); });
        });
      });
      var item = computed(function () { return ITEMS.find(function (g) { return g.id === open.value; }); });
      // Previous and next stay inside the filtered list when the open item is part of it.
      var list = computed(function () { return shown.value.includes(item.value) ? shown.value : ITEMS; });

      function near(n) { var l = list.value; return l[(l.indexOf(item.value) + n + l.length) % l.length]; }
      function turn(n) { var c = item.value.pics.length; at.value = (at.value + n + c) % c; }
      function show(n) {
        at.value = n;
        document.querySelector('.view').scrollIntoView({ block: 'nearest' });
      }
      function pic(g, n, small) { return 'img/armoury/' + g.id + '/' + g.pics[n][0] + (small ? '-small' : '') + '.jpg'; }
      function route() {
        var was = open.value;
        open.value = location.hash.indexOf('#/') === 0 ? location.hash.slice(2) : '';
        if (open.value && !item.value) open.value = '';
        at.value = 0;
        document.title = (item.value ? item.value.name + ' | ' : '') + 'Armoury | Tango Down';
        if (was === open.value) return;
        Vue.nextTick(function () {
          var target = document.getElementById(open.value ? 'item' : 'card-' + was);
          if (!target) return;
          target.focus({ preventScroll: true });
          target.scrollIntoView({ block: open.value ? 'start' : 'center' });
        });
      }
      function keys(e) {
        if (!item.value || e.metaKey || e.ctrlKey || e.altKey || /INPUT|TEXTAREA|SELECT/.test(e.target.tagName)) return;
        if (e.key === 'ArrowRight') turn(1);
        else if (e.key === 'ArrowLeft') turn(-1);
        else if (e.key === 'Escape') location.hash = '#/';
      }

      Vue.onMounted(function () {
        route();
        addEventListener('hashchange', route);
        addEventListener('keydown', keys);
      });
      return { KINDS: KINDS, REPO: REPO, kind: kind, find: find, at: at, kinds: kinds, shown: shown, item: item,
               near: near, turn: turn, show: show, pic: pic };
    }
  }).mount('#armoury');
})();
