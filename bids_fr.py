"""French pages for Quebec contractors (2026-12-13).

People in Quebec search in French ("appel d'offres entretien ménager", "appels d'offres déneigement").
These pages list the open Quebec bids (SEAO plus CanadaBuys notices delivered in Quebec) per trade,
with a French sign-up form. The form's src starts with "fr", so the mailer writes to them in French.

alertes-appels-d-offres/          French landing page
appels-d-offres/                  hub (trades with open Quebec bids)
appels-d-offres/<slugFr>/         one page per trade with MIN_FR or more open Quebec bids
"""
import json
from collections import Counter
from datetime import datetime

import bids_pages as bp

E = bp.E
MIN_FR = bp.MIN_AREA  # same bar as the English area pages, so the English link always exists
MOIS = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."]
SRC_FR = {"quebec": "SEAO", "canadabuys": "AchatsCanada"}


def date_fr(iso):
    if not iso:
        return "voir l'avis"
    d = datetime.fromisoformat(iso[:10])
    return f"{d.day} {MOIS[d.month - 1]} {d.year}"


def in_qc(it):
    return it["c"] == "CA" and "QC" in it["r"]


def to_fr(h):
    """Our shared head() writes English: set the page language and the og locale."""
    return bp.fix_head(h).replace('<html lang="en">', '<html lang="fr-CA">', 1).replace(
        '<meta property="og:type" content="website">', '<meta property="og:type" content="website">\n<meta property="og:locale" content="fr_CA">', 1)


def signup_fr(trade=None, src="fr", heading="Recevez ces appels d'offres par courriel, gratuitement"):
    url = bp.CONFIG.get("execUrl") or ""
    opts = "".join(f'<option value="{t["slug"]}"{" selected" if t["slug"] == trade else ""}>{E(t["nameFr"])}</option>'
                   for t in sorted(bp.TRADES, key=lambda t: t["nameFr"]))
    return f"""<section class="card signup" id="inscription" aria-labelledby="signup-h">
<h2 id="signup-h">{E(heading)}</h2>
<p>Choisissez votre domaine et votre région. Chaque lundi, vous recevez les nouveaux appels d'offres publics qui vous concernent, avec la date de clôture et le lien vers l'avis officiel. Gratuit, sans carte, désabonnement en un clic.</p>
<form class="bid-form" method="post" action="{E(url)}" data-exec="{E(url)}" data-lang="fr">
<label for="f-trade-{src}">Votre domaine</label>
<select id="f-trade-{src}" name="trades" required>{opts}</select>
<label for="f-area-{src}">Votre région</label>
<select id="f-area-{src}" name="areas"><option value="CA-QC" selected>Québec</option><option value="CA-ON">Ontario</option><option value="CA">Tout le Canada</option></select>
<label for="f-email-{src}">Votre courriel</label>
<input id="f-email-{src}" name="email" type="email" autocomplete="email" required placeholder="vous@votreentreprise.ca">
<input type="hidden" name="src" value="{E(src)}">
<div class="hp" aria-hidden="true"><label>Laisser vide <input name="website" tabindex="-1" autocomplete="off"></label></div>
<button class="btn" type="submit">Recevoir les alertes gratuites</button>
<p class="form-msg" role="status" aria-live="polite"></p>
</form>
</section>"""


FORM_JS_FR = """<script>
document.querySelectorAll('form.bid-form').forEach(function (f) {
  f.addEventListener('submit', function (ev) {
    ev.preventDefault();
    var msg = f.querySelector('.form-msg'), btn = f.querySelector('button');
    var url = f.getAttribute('data-exec');
    if (!url) { msg.textContent = "L'inscription ouvre dans quelques minutes. Merci de réessayer bientôt."; return; }
    btn.disabled = true; msg.textContent = 'Envoi...';
    fetch(url, { method: 'POST', mode: 'no-cors', body: new URLSearchParams(new FormData(f)) })
      .then(function () { msg.innerHTML = '<b>Presque fini.</b> Ouvrez le courriel <b>Confirmez vos alertes</b> dans votre boîte de réception. Il contient déjà des appels d\\'offres ouverts pour vous.'; f.reset(); })
      .catch(function () { msg.textContent = 'Une erreur est survenue. Réessayez dans une minute.'; })
      .finally(function () { btn.disabled = false; });
  });
});
</script>"""


def table_fr(items, today, limit=300):
    rows = []
    for it in items[:limit]:
        dl = bp.days_left(it.get("d"), today)
        left = f'<br><span class="muted">{dl} jours restants</span>' if dl is not None else ""
        src = SRC_FR.get(it["s"], bp.SOURCES.get(it["s"], (it["s"],))[0])
        rows.append(f'<tr><th scope="row">{date_fr(it.get("d"))}{left}</th>'
                    f'<td><a href="{E(it["u"])}" rel="nofollow noopener">{E(it["t"] or "Sans titre")}</a></td>'
                    f'<td>{E(it.get("b") or "")}</td><td>{E(it.get("y") or "Québec")}</td><td>{E(src)}</td></tr>')
    more = f'<p class="muted">{limit} sur {len(items)} appels d\'offres ouverts. L\'alerte par courriel les envoie tous.</p>' if len(items) > limit else ""
    return ('<div class="table-scroll"><table class="cmp bids"><thead><tr><th scope="col">Clôture</th><th scope="col">Appel d\'offres</th>'
            '<th scope="col">Organisme</th><th scope="col">Lieu</th><th scope="col">Source</th></tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table></div>{more}')


FAQ = [
    ("Est-ce vraiment gratuit?", "Oui. Le plan gratuit vous envoie un courriel par semaine (le lundi) avec les nouveaux appels d'offres de votre domaine et de votre région. Aucune carte de crédit."),
    ("D'où viennent les appels d'offres?", "Uniquement de sources publiques officielles : le SEAO (tous les organismes publics du Québec : ministères, villes, centres de services scolaires, santé) et AchatsCanada pour les contrats fédéraux livrés au Québec. Chaque appel d'offres renvoie à l'avis officiel, où vous obtenez les documents et déposez votre soumission."),
    ("En quoi est-ce différent du SEAO?", "Le SEAO publie tout, mais vous devez chercher vous-même. Nous lisons le SEAO chaque semaine et vous envoyons seulement ce qui correspond à votre domaine, dans un courriel simple."),
    ("Comment changer mon domaine ou ma région?", "Inscrivez-vous de nouveau avec le même courriel et le nouveau domaine ou la nouvelle région. Chaque alerte contient aussi des liens pour vous désabonner ou supprimer vos données en un clic."),
    ("Partagez-vous mon courriel?", "Non. Votre courriel sert uniquement à vous envoyer les alertes demandées."),
]


def _head(head, title, desc, path, extra):
    return to_fr(head(title, desc[:158], path, "api/public-tenders-feed.png", extra))


def landing_fr(qc, counts, today, head, foot):
    path = "alertes-appels-d-offres/"
    title = "Alertes d'appels d'offres gratuites au Québec (entretien, déneigement, construction)"
    desc = (f"Courriel gratuit chaque semaine avec les nouveaux appels d'offres publics du Québec pour votre domaine : "
            f"{len(qc)} appels d'offres ouverts aujourd'hui (SEAO et AchatsCanada).")
    links = "".join(f'<li><a href="../appels-d-offres/{t["slugFr"]}/"><b>{E(t["nameFr"])}</b><span class="muted">{counts[t["slug"]]} ouverts</span></a></li>'
                    for t in sorted(bp.TRADES, key=lambda t: -counts[t["slug"]]) if counts[t["slug"]] >= MIN_FR)
    extra = '<link rel="stylesheet" href="../assets/guides.css">\n' + bp.CSS + "\n" + bp.ld_json([bp.faq_ld(FAQ)])
    body = f"""<main><div class="wrap article outcome">
<nav class="crumbs" aria-label="Fil d'Ariane"><a href="../">Pandapi Tools</a> › <span>Alertes d'appels d'offres</span></nav>
<h1>Les appels d'offres publics de votre domaine, dans votre boîte de réception. Gratuitement.</h1>
<p class="lede">Les petites entreprises d'entretien ménager, de déneigement, d'aménagement paysager, de construction et de services informatiques décrochent des contrats publics chaque semaine. Nous lisons le SEAO et AchatsCanada et vous envoyons seulement les appels d'offres qui vous concernent. <b>{len(qc)} appels d'offres sont ouverts au Québec aujourd'hui.</b></p>
{signup_fr(src="fr-alertes")}
<section class="content prose">
<h2>Comment ça marche</h2>
<ol class="steps">
<li><b>Choisissez votre domaine et votre région</b> ci-dessus et entrez votre courriel.</li>
<li><b>Confirmez</b> d'un clic dans le courriel que nous envoyons. Il contient déjà les appels d'offres ouverts pour vous.</li>
<li><b>Chaque lundi</b>, vous recevez les nouveaux appels d'offres : quoi, pour qui, où, la date de clôture et le lien vers l'avis officiel.</li>
</ol>
<h2>Appels d'offres ouverts par domaine, aujourd'hui</h2>
<ul class="tradegrid">{links}</ul>
<h2>Questions</h2>
{''.join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in FAQ)}
<p><a href="../bid-alerts/">English version: free bid alerts</a></p>
</section>
<p class="byline">Mis à jour le {date_fr(today)} · par l'équipe Pandapi</p>
</div></main>
{FORM_JS_FR}
"""
    return _head(head, title, desc, path, extra) + body + foot("../")


def hub_fr(qc, counts, today, head, foot):
    path = "appels-d-offres/"
    title = f"Appels d'offres ouverts au Québec par domaine ({len(qc)} ouverts)"
    desc = f"{len(qc)} appels d'offres publics ouverts au Québec, classés par domaine : entretien ménager, déneigement, construction, informatique et plus. Mis à jour chaque jour."
    links = "".join(f'<li><a href="{t["slugFr"]}/"><b>{E(t["nameFr"])}</b><span class="muted">{counts[t["slug"]]} ouverts</span></a></li>'
                    for t in sorted(bp.TRADES, key=lambda t: -counts[t["slug"]]) if counts[t["slug"]] >= MIN_FR)
    extra = '<link rel="stylesheet" href="../assets/guides.css">\n' + bp.CSS
    body = f"""<main><div class="wrap article outcome">
<nav class="crumbs" aria-label="Fil d'Ariane"><a href="../">Pandapi Tools</a> › <span>Appels d'offres au Québec</span></nav>
<h1>Appels d'offres ouverts au Québec, par domaine</h1>
<p class="lede"><b>{len(qc)} appels d'offres ouverts</b> du SEAO et d'AchatsCanada. Mis à jour le {date_fr(today)}.</p>
<ul class="tradegrid">{links}</ul>
{signup_fr(src="fr-hub")}
</div></main>
{FORM_JS_FR}
"""
    return _head(head, title, desc, path, extra) + body + foot("../")


def trade_fr(qc, t, today, head, foot):
    items = sorted((it for it in qc if t["slug"] in it["tr"]), key=lambda it: it.get("d") or "9999")
    path = f"appels-d-offres/{t['slugFr']}/"
    name = t["nameFr"]
    title = f"Appels d'offres {name.lower()} au Québec ({len(items)} ouverts)"
    desc = (f"{len(items)} appels d'offres publics ouverts en {name.lower()} au Québec (SEAO, AchatsCanada) : dates de clôture, "
            f"organismes et liens vers les avis officiels. Alerte gratuite par courriel chaque semaine.")
    faq = [
        (f"Comment soumissionner à ces contrats de {name.lower()}?", "Ouvrez l'appel d'offres, lisez les documents sur le site officiel (SEAO ou AchatsCanada) et déposez votre soumission avant la date de clôture. Certains contrats exigent une autorisation de l'AMP ou une licence RBQ."),
        ("À quelle fréquence la liste est-elle mise à jour?", f"Chaque jour. Elle montre seulement les appels d'offres ouverts, la clôture la plus proche en premier. Dernière mise à jour : {date_fr(today)}."),
        (f"Puis-je recevoir les nouveaux appels d'offres en {name.lower()} par courriel?", "Oui, gratuitement : choisissez votre domaine dans le formulaire de cette page et recevez les nouveaux appels d'offres chaque lundi."),
    ]
    extra = '<link rel="stylesheet" href="../../assets/guides.css">\n' + bp.CSS + "\n" + bp.ld_json([bp.faq_ld(faq)])
    body = f"""<main><div class="wrap article outcome">
<nav class="crumbs" aria-label="Fil d'Ariane"><a href="../../">Pandapi Tools</a> › <a href="../">Appels d'offres au Québec</a> › <span>{E(name)}</span></nav>
<h1>Appels d'offres ouverts en {E(name.lower())} au Québec</h1>
<p class="lede"><b>{len(items)} appels d'offres ouverts</b>, la clôture la plus proche en premier, de sources publiques officielles. Mis à jour chaque jour.</p>
<p><a href="../../alertes-appels-d-offres/">Alertes gratuites par courriel</a> · <a href="../../bids/{t['slug']}/quebec/" hreflang="en">English</a></p>
{signup_fr(trade=t['slug'], src='fr-' + t['slug'], heading=f"Recevez les nouveaux appels d'offres en {name.lower()} par courriel, gratuitement")}
<section class="content prose">
<h2>Ouverts maintenant</h2>
{table_fr(items, today) if items else "<p>Aucun appel d'offres ouvert pour le moment. Inscrivez-vous et nous vous écrirons dès qu'un nouveau sera publié.</p>"}
<h2>Questions</h2>
{''.join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in faq)}
</section>
<p class="byline">Mis à jour le {date_fr(today)} · par l'équipe Pandapi</p>
</div></main>
{FORM_JS_FR}
"""
    return _head(head, title, desc, path, extra) + body + foot("../../")


def render_fr(d, head, foot, write):
    """Write the French pages. Returns [(path, lastmod)] for the sitemap."""
    today = d["today"]
    qc = [it for it in d["items"] if in_qc(it)]
    counts = Counter({t["slug"]: 0 for t in bp.TRADES})
    for it in qc:
        counts.update(it["tr"])
    out = []
    write("alertes-appels-d-offres/index.html", landing_fr(qc, counts, today, head, foot))
    out.append(("alertes-appels-d-offres/", today))
    write("appels-d-offres/index.html", hub_fr(qc, counts, today, head, foot))
    out.append(("appels-d-offres/", today))
    for t in bp.TRADES:
        if counts[t["slug"]] >= MIN_FR:
            write(f"appels-d-offres/{t['slugFr']}/index.html", trade_fr(qc, t, today, head, foot))
            out.append((f"appels-d-offres/{t['slugFr']}/", today))
    return out
