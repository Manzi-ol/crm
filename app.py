"""Pipeline CRM - Contacts, deals and a simple sales pipeline"""
from flask import Response, flash, redirect, request, session, url_for
import kit
from kit import create_app as _create_app, execute, get_row, insert, money, one, page, query, rows, update_row

SPEC = {'title': 'Pipeline CRM', 'subtitle': 'Contacts, deals and a simple sales pipeline', 'tables': {'contacts': {'label': 'Contacts', 'display': 'name', 'columns': {'name': {'label': 'Name', 'type': 'text', 'required': True}, 'company': {'label': 'Company', 'type': 'text'}, 'email': {'label': 'Email', 'type': 'email'}, 'phone': {'label': 'Phone', 'type': 'text'}, 'stage': {'label': 'Stage', 'type': 'select', 'options': ['lead', 'qualified', 'customer']}}}, 'deals': {'label': 'Deals', 'display': 'title', 'columns': {'contact_id': {'label': 'Contact', 'type': 'relation', 'relation': 'contacts', 'display': 'name'}, 'title': {'label': 'Deal', 'type': 'text', 'required': True}, 'value': {'label': 'Value', 'type': 'money', 'required': True}, 'stage': {'label': 'Stage', 'type': 'select', 'options': ['open', 'won', 'lost']}}}, 'interactions': {'label': 'Interactions', 'columns': {'contact_id': {'label': 'Contact', 'type': 'relation', 'relation': 'contacts', 'display': 'name'}, 'kind': {'label': 'Kind', 'type': 'select', 'options': ['call', 'email', 'meeting']}, 'note': {'label': 'Note', 'type': 'textarea'}, 'date': {'label': 'Date', 'type': 'date'}}}}, 'stats': [{'label': 'Contacts', 'sql': 'SELECT COUNT(*) FROM contacts'}, {'label': 'Open pipeline', 'sql': "SELECT COALESCE(SUM(value),0) FROM deals WHERE stage='open'", 'money': True}, {'label': 'Won', 'sql': "SELECT COALESCE(SUM(value),0) FROM deals WHERE stage='won'", 'money': True}], 'seed': {'contacts': [{'name': 'Aline Uwase', 'company': 'Soma Ltd', 'email': 'aline@soma.rw', 'phone': '0788000041', 'stage': 'qualified'}, {'name': 'Eric Niyonzima', 'company': 'Kigali Farms', 'email': 'eric@kigalifarms.rw', 'phone': '0788000042', 'stage': 'lead'}, {'name': 'Claudine Mukamana', 'company': 'Inema Arts', 'email': 'claudine@inema.rw', 'phone': '0788000043', 'stage': 'customer'}], 'deals': [{'contact_id': 1, 'title': 'Pilot rollout', 'value': 1500000, 'stage': 'open'}, {'contact_id': 2, 'title': 'Seasonal supply', 'value': 800000, 'stage': 'open'}, {'contact_id': 3, 'title': 'Annual support', 'value': 600000, 'stage': 'won'}]}}

def create(db_path=None):
    app = _create_app(SPEC, db_path=db_path)
    @app.route("/pipeline")
    def pipeline():
        stages = [("open", "Open"), ("won", "Won"), ("lost", "Lost")]
        body = "<div class='grid'>"
        for key, label in stages:
            deals = query("SELECT deals.*, contacts.name AS contact FROM deals JOIN contacts ON contacts.id=deals.contact_id WHERE deals.stage=? ORDER BY value DESC", (key,))
            total = sum(d["value"] for d in deals)
            body += "<div class='card'><h2>%s</h2><div class='n'>%s</div><p>%d deal(s)</p>" % (label, kit.money(total), len(deals))
            for d in deals:
                body += "<p>%s - %s<br><span class='muted'>%s</span></p>" % (kit.esc(d["title"]), kit.money(d["value"]), kit.esc(d["contact"]))
                body += "<form class='inline' method='post' action='/deals/%d/stage'><select name='stage'>" % d["id"]
                for k, l in stages:
                    body += "<option value='%s'%s>%s</option>" % (k, " selected" if k == key else "", l)
                body += "</select> <button class='btn' type='submit'>Move</button></form>"
            body += "</div>"
        body += "</div>"
        return page("Pipeline", body, "Move a deal to keep the forecast honest.")


    @app.route("/deals/<int:did>/stage", methods=["POST"])
    def move_deal(did):
        deal = get_row("deals", did)
        if not deal:
            return page("Not found", "<p>Deal not found.</p>"), 404
        stage = request.form.get("stage", "")
        if stage not in ("open", "won", "lost"):
            flash("Unknown stage.", "error")
        else:
            execute("UPDATE deals SET stage=? WHERE id=?", (stage, did))
            flash("Deal moved to %s." % stage, "success")
        return redirect("/pipeline")


    @app.route("/contacts/<int:cid>")
    def contact(cid):
        c = get_row("contacts", cid)
        if not c:
            return page("Not found", "<p>Contact not found.</p>"), 404
        timeline = query("SELECT * FROM interactions WHERE contact_id=? ORDER BY date DESC, id DESC", (cid,))
        body = "<div class='card'><p>%s - %s</p><p>%s - %s</p></div>" % (
            kit.esc(c["company"] or ""), kit.esc(c["stage"]), kit.esc(c["email"] or ""), kit.esc(c["phone"] or ""))
        body += "<h2 style='margin-top:20px'>Timeline</h2><table><thead><tr><th>Date</th><th>Kind</th><th>Note</th></tr></thead><tbody>"
        for i in timeline:
            body += "<tr><td>%s</td><td>%s</td><td>%s</td></tr>" % (kit.esc(i["date"]), kit.esc(i["kind"]), kit.esc(i["note"]))
        body += "</tbody></table>"
        return page(c["name"], body, "Contact timeline")
    return app

app = create()

if __name__ == "__main__":
    app.run(debug=True)
