/* Page #/popular-votes (ADR 2026-12-23-votations.md) : prochain vote, dimanches de votation à venir, voies vers
   le vote, double majorité à manipuler, votes en cours et passés. Le calendrier (VT, votingDays, nextItem) est
   dans le gabarit : le bloc de l'accueil s'en sert aussi. Rien n'est évalué ici au chargement. */
var VOTA = (function () {
  /* voies vers le vote : [intitulé, initiative, référendum facultatif, référendum obligatoire] */
  function ways() {
    var big = function (n, t) { return t.replace(fmtN(n), '<b class="vt-n">' + fmtN(n) + '</b>'); };
    return {
      heads: [L`Popular initiative`, L`Optional referendum`, L`Mandatory referendum`],
      rows: [
        [L`On what`, L`A revision of the Constitution, total or partial`, L`Any law passed by the Kongres, and major treaties`,
          L`Every constitutional amendment, joining a supranational community or a collective security organisation, and some urgent laws`],
        [L`Who asks`, big(300000, L`${fmtN(300000)} citizens`), big(150000, L`${fmtN(150000)} citizens, or 12 States, at most half of them of one people`),
          L`No one: the vote is automatic`],
        [L`Time to collect`, L`18 months`, L`100 days from publication`, L`None`],
        [L`Result`, L`A partial revision passes with a majority of voters and of States`, L`The law falls if a majority of voters reject it`,
          L`Passes with a majority of voters and of States`],
        [L`Article`, [['121', 4], ['148', 8], ['149', 8]], [['122', 4]], [['123', 4], ['123-bis', 4]]]
      ]
    };
  }
  var art = function (a) { return a.map(function (x) {
    return '<a href="#/constitution/title-' + x[1] + '/art-' + x[0] + '">' + L`Art. ${x[0].replace('-', ' ')}` + '</a>'; }).join(' · '); };
  var cell = function (v) { return Array.isArray(v) ? art(v) : v; };

  function waysHTML() {
    var w = ways();
    return '<table class="vt-table"><thead><tr><td></td>' + w.heads.map(function (h) { return '<th scope="col">' + h + '</th>'; }).join('') +
      '</tr></thead><tbody>' + w.rows.map(function (r) {
        return '<tr><th scope="row">' + r[0] + '</th>' + r.slice(1).map(function (c) { return '<td>' + cell(c) + '</td>'; }).join('') + '</tr>';
      }).join('') + '</tbody></table><div class="vt-stack">' + w.heads.map(function (h, i) {
        return '<div class="vt-way"><h3>' + h + '</h3><dl>' + w.rows.map(function (r) {
          return '<div><dt>' + r[0] + '</dt><dd>' + cell(r[i + 1]) + '</dd></div>'; }).join('') + '</dl></div>';
      }).join('') + '</div>';
  }

  /* calendrier : les quatre prochains dimanches sur un trait qui part d'aujourd'hui */
  function calHTML() {
    var ds = votingDays(4), t = vtToday(), span = Math.max(365, vtDiff(t, ds[ds.length - 1]));
    return '<div class="vt-line" aria-hidden="true">' + ds.map(function (d) {
      return '<i style="left:' + (100 * vtDiff(t, d) / span).toFixed(2) + '%"></i>'; }).join('') + '</div>' +
      '<div class="vt-days">' + ds.map(function (d) {
        var it = itemsOn(d);
        return '<div class="vt-day"><b><time datetime="' + d + '">' + fmtD(d) + '</time></b><span class="vt-in">' + vtIn(d) + '</span>' +
          '<span>' + (it.length ? it.map(function (x) { return L(x.title); }).join('<br>') : L`No item yet`) + '</span></div>';
      }).join('') + '</div>';
  }

  function verdict(p, s, need) {
    var a = p > 50, b = s >= need;
    return { ok: a && b, a: a, b: b, v: a && b ? L`Accepted` : L`Rejected`,
      why: a && b ? L`The people and the States both say yes.` : a ? L`The people say yes, but not enough States do.`
        : b ? L`The States say yes, but the people do not.` : L`Neither majority is reached.` };
  }
  var S = { p: 58, s: 24 };
  function sim() {
    var p = document.getElementById('vtP'), s = document.getElementById('vtS');
    if (!p || !s) return;
    S.p = +p.value; S.s = +s.value;
    var n = vtStates(), r = verdict(S.p, S.s, n.need);
    document.getElementById('vtPo').textContent = fmtN(S.p) + '%';
    document.getElementById('vtSo').textContent = L`${S.s} of ${n.n}`;
    p.setAttribute('aria-valuetext', S.p + '%'); s.setAttribute('aria-valuetext', S.s + ' / ' + n.n);
    var bar = document.getElementById('vtBar'); bar.style.width = S.p + '%'; bar.classList.toggle('on', r.a);
    var c = document.getElementById('vtCells'); c.classList.toggle('on', r.b);
    [].forEach.call(c.children, function (x, i) { x.classList.toggle('y', i < S.s); });
    document.getElementById('vtV').textContent = r.v; document.getElementById('vtW').textContent = r.why;
  }

  function pastHTML() {
    var past = pastItems(), n = vtStates();
    if (!past.length) return '';
    return '<h3 class="vt-sub">' + L`Past votes` + '</h3><ul class="vt-list">' + past.map(function (i) {
      var r = i.result, v = !r ? L`Result to be published` : (i.majority === 'double' ? verdict(r.yes, r.states, n.need).v
        : r.yes > 50 ? L`Accepted` : L`Rejected`) + ' · ' + fmtN(r.yes) + '%' + (r.states != null ? ' · ' + L`${r.states} of ${n.n}` : '');
      return '<li><span>' + L(i.title) + '<br><small>' + fmtD(i.date) + '</small></span><b>' + v + '</b></li>';
    }).join('') + '</ul>';
  }

  function html() {
    var i = nextItem(), n = vtStates(), row = function (t, v) { return '<li><span>' + t + '</span><b>' + v + '</b></li>'; };
    var num = function (x) { return x ? fmtN(x) : L`None`; };
    return crumb([['Home', '#/home'], ['Popular votes']]) + `
  <section class="section pagehead reveal">
    <div class="eyebrow">${L`Direct democracy`}</div>
    <h1 data-i18n="h_popular_votes">Popular votes</h1>
    <p class="lead">${L`Four Sundays a year are reserved for the people. The whole Confederation votes on the same day (Art. 124 bis).`}</p>
  </section>
  ${i ? `<section class="vt-next" aria-labelledby="vtNext">
    <div class="vt-q">
      <div class="eyebrow">${L`Next vote`}</div>
      <h2 id="vtNext">${L(i.title)}</h2>
      <p class="vt-ask">${L(i.question)}</p>
      <p>${L(i.note)}</p>
      <div class="vt-act">${i.link ? `<a class="btn vt-gold" href="${i.link}">${L`Read the text`}</a>` : ''}
        ${citLoad() ? '' : `<a class="btn btn-onlight" href="#/register">${L`Become a citizen to vote`}</a>`}</div>
    </div>
    <dl class="vt-facts">
      <div><dt>${L`Date`}</dt><dd>${i.date ? `<time datetime="${i.date}">${fmtD(i.date)}</time><br><small>${vtIn(i.date)}</small>` : L`To be set`}</dd></div>
      <div><dt>${L`Needed to pass`}</dt><dd>${i.majority === 'double' ? L`A majority of voters and ${n.need} of the ${n.n} States` : L`A majority of voters`}</dd></div>
      ${apiOn() ? '' : `<div><dt>${L`Voting opens`}</dt><dd>${L`With the confederal register`}</dd></div>`}
    </dl>
  </section>` : ''}
  <section class="section reveal vt-sec">
    <div class="h2row"><h2>${L`The next voting Sundays`}</h2></div>
    ${calHTML()}
    <p class="note">${L`The Konfederalno Veće reserves the four dates in advance. A date with no item to vote on is cancelled. States and municipalities may vote on the same days.`}</p>
  </section>
  <section class="section reveal vt-sec">
    <div class="h2row"><h2>${L`How a question reaches the people`}</h2></div>
    <p class="lead">${L`Three ways lead to a vote. Two of them start with citizens.`}</p>
    ${waysHTML()}
  </section>
  <section class="section reveal vt-sec">
    <div class="h2row"><h2>${L`The double majority`}</h2></div>
    <p class="lead">${L`To change the Constitution, the people and the States must both say yes. Move the two results and see.`}</p>
    <div class="vt-sim">
      <div><label for="vtP"><span>${L`Voters in favour`}</span><b id="vtPo"></b></label>
        <div class="vt-bar" aria-hidden="true"><i id="vtBar"></i><s></s></div>
        <input id="vtP" type="range" min="0" max="100" value="${S.p}" oninput="VOTA.sim()">
        <p class="note">${L`More than half is needed`}</p></div>
      <div><label for="vtS"><span>${L`States in favour`}</span><b id="vtSo"></b></label>
        <div class="vt-cells" id="vtCells" aria-hidden="true">${'<i></i>'.repeat(n.n)}</div>
        <input id="vtS" type="range" min="0" max="${n.n}" value="${S.s}" oninput="VOTA.sim()">
        <p class="note">${L`${n.need} of ${n.n} are needed`}</p></div>
    </div>
    <div class="vt-verdict" role="status"><b id="vtV"></b><span id="vtW"></span></div>
    <p class="note">${L`Each State has one vote, decided by its own citizens. The four confederal territories count as States; Brčko and Mostar vote with the nearest one (Art. 124).`}
      <a href="#/votes/popular-initiative">${L`Play it State by State →`}</a></p>
  </section>
  <section class="section reveal vt-sec"><div class="split2">
    <div><div class="h2row"><h2>${L`In progress`}</h2></div>
      <ul class="vt-list">${row(L`Popular initiatives`, num(VT.initiatives))}${row(L`Referendum requests`, num(VT.referendums))}${pastItems().length ? '' : row(L`Past votes`, L`None`)}</ul>
      ${apiOn() ? '' : `<p class="note">${L`Signatures can be collected once the confederal register is open.`}</p>`}
      ${pastHTML()}</div>
    <div><div class="h2row"><h2>${L`Who votes`}</h2></div>
      <p>${L`Every citizen of the Confederation aged 18 or over. Your vote counts twice: once among all voters, and once in your State, which follows from your municipality of origin (Art. 38).`}</p>
      <p style="margin-top:12px">${L`Until the Constitution enters into force, votes held here are consultative.`}</p>
      ${citLoad() ? '' : `<a class="btn btn-ghost" style="margin-top:20px" href="#/register">${L`Become a citizen`}</a>`}</div>
  </div></section>`;
  }
  return { html: html, sim: sim, verdict: verdict };
})();
