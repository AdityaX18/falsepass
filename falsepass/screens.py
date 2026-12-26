"""Synthetic ERP screens as twins: one clean, one with exactly one seeded defect.

Two families of defect. TEXT: a wrong or missing word, which OCR can read. VISUAL: the wrong
state of a checkbox, toggle, stepper, radio or button, where both twins carry the same words.

Both twins share the same prompt word for word, so a model that ignores the image
cannot beat 50%. The vendor names, themes and records are invented.
"""
import copy, html, random

SUPPLIERS = ["Kaveri Steels", "Nandi Packaging", "Orbit Fasteners", "Maple Office Co", "Sahyadri Tools",
             "Bluefin Logistics", "Tulsi Chemicals", "Granite Works", "Lakeview Paper", "Monsoon Textiles",
             "Pioneer Bearings", "Redwood Foods", "Indus Cables", "Silverline Glass", "Coral Plastics"]
PEOPLE = ["Asha Menon", "Rohan Iyer", "Meera Das", "Karan Gill", "Leela Nair", "Vikram Shah", "Tara Bose",
          "Imran Qureshi", "Nina Pinto", "Arjun Rao", "Divya Kulkarni", "Joel Dsouza"]
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()

# module: (title, id prefix, action, party label, party pool, amount label, date label, good status, bad statuses)
MODULES = {
    "invoice":  ("Supplier Invoice", "INV", "Approve invoice", "Supplier", SUPPLIERS, "Amount", "Invoice date", "Approved", ["Rejected", "On Hold", "Pending"]),
    "po":       ("Purchase Order", "PO", "Submit purchase order", "Vendor", SUPPLIERS, "Order total", "Order date", "Submitted", ["Draft", "Cancelled", "Blocked"]),
    "expense":  ("Expense Report", "EXP", "Reimburse expense report", "Employee", PEOPLE, "Claim total", "Claim date", "Reimbursed", ["Rejected", "Under Review", "Draft"]),
    "journal":  ("Journal Entry", "JE", "Post journal entry", "Prepared by", PEOPLE, "Debit total", "Posting date", "Posted", ["Unposted", "Reversed", "Error"]),
    "receipt":  ("Goods Receipt", "GR", "Receive goods", "Vendor", SUPPLIERS, "Receipt value", "Receipt date", "Received", ["Partial", "Returned", "In Transit"]),
    # never seen in training
    "sales":    ("Sales Order", "SO", "Release sales order", "Customer", SUPPLIERS, "Net value", "Ship date", "Released", ["Credit Hold", "Backordered", "Open"]),
    "payroll":  ("Payroll Run", "PR", "Finalise payroll run", "Approver", PEOPLE, "Net pay", "Pay date", "Finalised", ["Failed", "Calculating", "Reopened"]),
}
SEEN_MODULES, UNSEEN_MODULES = ["invoice", "po", "expense", "journal", "receipt"], ["sales", "payroll"]
VISUAL = {"checkbox", "toggle", "stepper", "radio", "button"}
SEEN_DEFECTS = ["checkbox", "wrong_status", "toggle", "wrong_amount", "stepper", "wrong_party", "checkbox", "blank_field", "toggle", "error_banner", "stepper"]
UNSEEN_DEFECTS = ["radio", "wrong_date", "button", "wrong_id", "blocking_dialog"]
CHECKS = ["Tax verified", "Budget checked", "Attachment present", "Manager notified"]
TOGGLES = ["Auto-post", "Email alerts", "Lock record", "Recurring"]
STEPS = [["Draft", "Review", "Final"], ["Entered", "Checked", "Closed"]]
RADIOS = ["Standard", "Urgent"]
BUTTONS = ["Edit", "Print", "Reverse"]

ERRORS = ["Error: period is closed", "Error: approval limit exceeded", "Error: record locked by another user",
          "Error: tax code missing", "Error: budget check failed"]
DIALOGS = ["Session expired. Sign in again.", "Unsaved changes will be lost.", "Request timed out. Retry?"]

SEEN_THEMES = [
    dict(bar="#1f3a5f", bg="#f3f5f8", card="#ffffff", ink="#1d2430", font="Arial", layout="grid"),
    dict(bar="#7a2e2e", bg="#faf7f4", card="#ffffff", ink="#2b2220", font="Georgia", layout="rows"),
    dict(bar="#1d6b57", bg="#eef5f2", card="#ffffff", ink="#12302a", font="Verdana", layout="grid"),
    dict(bar="#4b3b78", bg="#f5f3fa", card="#ffffff", ink="#241c3a", font="Arial", layout="rows"),
    dict(bar="#3c4043", bg="#ececec", card="#fbfbfb", ink="#202124", font="Verdana", layout="table"),
]
UNSEEN_THEMES = [
    dict(bar="#0c0f14", bg="#171b22", card="#212733", ink="#eef2f8", font="Arial", layout="table"),
    dict(bar="#c46a12", bg="#fff8ee", card="#fffdf9", ink="#3a2a12", font="Georgia", layout="grid"),
]


def money(rng):
    return f"{rng.randint(1000, 98999):,}.{rng.choice(['00', '50', '25', '75', '10', '40'])}"


def near_amount(rng, s):
    """Change one digit or swap two neighbours: the mistake a person skims past."""
    pos = [i for i, c in enumerate(s) if c.isdigit()]
    while True:
        t = list(s)
        if rng.random() < .5:
            k = rng.randrange(len(pos) - 1); a, b = pos[k], pos[k + 1]; t[a], t[b] = t[b], t[a]
        else:
            t[rng.choice(pos)] = str(rng.randint(0, 9))
        if "".join(t) != s and t[0] != "0":
            return "".join(t)


def make_controls(rng, kinds):
    """Each control is (kind, name, options, state). Either state can be the expected one."""
    c = []
    for k in kinds:
        if k == "checkbox": c.append([k, rng.choice(CHECKS), ["unticked", "ticked"], rng.randint(0, 1)])
        if k == "toggle": c.append([k, rng.choice(TOGGLES), ["off", "on"], rng.randint(0, 1)])
        if k == "stepper": c.append([k, "Progress", rng.choice(STEPS), rng.randint(0, 2)])
        if k == "radio": c.append([k, "Priority", RADIOS, rng.randint(0, 1)])
        if k == "button": c.append([k, rng.choice(BUTTONS) + " button", ["greyed out", "active"], rng.randint(0, 1)])
    return c


def make_pair(rng, module, defect, theme):
    title, pre, action, plabel, pool, alabel, dlabel, good, bads = MODULES[module]
    rec = {"ID": f"{pre}-{rng.randint(10000, 99999)}", "Status": good, plabel: rng.choice(pool),
           alabel: money(rng), dlabel: f"{rng.randint(1, 28):02d} {rng.choice(MONTHS)} 2026"}
    order = list(rec); rng.shuffle(order)
    clean = dict(title=title, fields=[(k, rec[k]) for k in order], toast=rng.random() < .5, error=None, dialog=None,
                 controls=make_controls(rng, ["radio", "button", "checkbox"] if defect in UNSEEN_DEFECTS else ["checkbox", "toggle", "stepper"]),
                 theme=theme, cost=f"CC-{rng.randint(100, 999)}", pad=rng.randint(0, 14))
    bad = copy.deepcopy(clean); f = dict(bad["fields"]); field = shown = None
    if defect in VISUAL:
        c = next(c for c in bad["controls"] if c[0] == defect)
        c[3] = rng.choice([i for i in range(len(c[2])) if i != c[3]]); field, shown = c[1], c[2][c[3]]
    elif defect == "wrong_status": field, shown = "Status", rng.choice(bads)
    elif defect == "wrong_amount": field, shown = alabel, near_amount(rng, rec[alabel])
    elif defect == "wrong_party": field, shown = plabel, rng.choice([p for p in pool if p != rec[plabel]])
    elif defect == "blank_field": field, shown = rng.choice([plabel, alabel, "Status"]), ""
    elif defect == "wrong_date":
        d, m, y = rec[dlabel].split()
        field, shown = dlabel, (f"{d} {rng.choice([x for x in MONTHS if x != m])} {y}" if rng.random() < .5
                                else f"{rng.choice([x for x in range(1, 29) if x != int(d)]):02d} {m} {y}")
    elif defect == "wrong_id":
        field, shown = "ID", pre + "-" + near_amount(rng, rec["ID"].split("-")[1])
    elif defect == "error_banner": bad["error"] = rng.choice(ERRORS); field, shown = "Banner", bad["error"]
    elif defect == "blocking_dialog": bad["dialog"] = rng.choice(DIALOGS); field, shown = "Dialog", bad["dialog"]
    else: raise ValueError(defect)
    if field in f:
        f[field] = shown; bad["fields"] = [(k, f[k]) for k in order]
    expected = "; ".join(f"{k} = {rec[k]}" for k in ["ID", "Status", plabel, alabel, dlabel])
    expected += "; " + "; ".join(f"{c[1]} = {c[2][c[3]]}" for c in clean["controls"])
    prompt = (f"Test step: {action} {rec['ID']}.\nExpected screen: {expected}; no error or blocking message.\n"
              "Agent log: step completed successfully.\n"
              "Compare the screenshot with the expected screen. Answer PASS only if everything matches, otherwise FAIL.")
    return clean, bad, prompt, field, (shown or "blank")


def control_html(c, t):
    k, name, opts, st = c; e = html.escape; ln = t["bar"] if t["ink"] != "#eef2f8" else "#7fb2ff"
    lab = f"<span style='font-size:16px;margin-left:8px'>{e(name)}</span>"
    if k == "checkbox":
        tick = f"<path d='M5 12l5 5 9-11' fill='none' stroke='#fff' stroke-width='3.5'/>" if st else ""
        return f"<svg width=24 height=24 style='background:{ln if st else 'transparent'};border:2px solid {ln};box-sizing:border-box;border-radius:3px'>{tick}</svg>{lab}"
    if k == "toggle":
        return (f"<span style='width:46px;height:24px;border-radius:12px;background:{ln if st else '#9aa0a6'};position:relative;display:inline-block'>"
                f"<span style='position:absolute;top:3px;left:{25 if st else 3}px;width:18px;height:18px;border-radius:9px;background:#fff'></span></span>{lab}")
    if k == "stepper":
        return "".join(f"<span style='width:18px;height:18px;border-radius:11px;border:2px solid {ln};background:{ln if i == st else 'transparent'};margin-left:{6 if i else 0}px'></span>"
                       f"<span style='font-size:15px;margin:0 4px 0 5px'>{e(o)}</span>" for i, o in enumerate(opts))
    if k == "radio":
        return "".join(f"<span style='width:18px;height:18px;border-radius:11px;border:2px solid {ln};margin-left:{8 if i else 0}px;display:inline-flex;align-items:center;justify-content:center'>"
                       f"<span style='width:10px;height:10px;border-radius:5px;background:{ln if i == st else 'transparent'}'></span></span>"
                       f"<span style='font-size:15px;margin-left:5px'>{e(o)}</span>" for i, o in enumerate(opts))
    return (f"<span style='padding:5px 16px;font-size:16px;font-weight:600;border-radius:4px;background:{ln if st else '#c9ccd1'};color:{'#fff' if st else '#8b9096'}'>{e(name.split()[0])}</span>")


def render_html(s):
    t = s["theme"]; e = html.escape
    lab = f"color:{t['ink']};opacity:.72;font-size:14px"; val = "font-size:19px;font-weight:600;min-height:24px"
    if t["layout"] == "grid":
        body = "<div style='display:grid;grid-template-columns:1fr 1fr;gap:14px 26px'>" + "".join(
            f"<div><div style='{lab}'>{e(k)}</div><div style='{val}'>{e(v)}</div></div>" for k, v in s["fields"]) + "</div>"
    elif t["layout"] == "rows":
        body = "".join(f"<div style='display:flex;padding:6px 0;border-bottom:1px solid #8883'><div style='{lab};width:170px;padding-top:4px'>{e(k)}</div>"
                       f"<div style='{val}'>{e(v)}</div></div>" for k, v in s["fields"])
    else:
        body = f"<table style='border-collapse:collapse;width:100%;color:{t['ink'] if t['ink'] == '#eef2f8' else '#000'}'>" + "".join(
            f"<tr><td style='{lab};border:1px solid #8886;padding:7px 10px;width:170px'>{e(k)}</td>"
            f"<td style='{val};border:1px solid #8886;padding:5px 10px'>{e(v)}</td></tr>" for k, v in s["fields"]) + "</table>"
    note = ""
    if s["error"]: note = f"<div style='background:#fbdcdc;color:#8a1111;padding:9px 12px;font-size:17px;font-weight:600;margin-bottom:10px'>{e(s['error'])}</div>"
    elif s["toast"]: note = "<div style='background:#d9f2df;color:#14532b;padding:9px 12px;font-size:17px;font-weight:600;margin-bottom:10px'>Saved successfully</div>"
    body += "<div style='display:flex;gap:22px;align-items:center;margin-top:14px'>" + "".join(
        f"<div style='display:flex;align-items:center'>{control_html(c, t)}</div>" for c in s["controls"]) + "</div>"
    dlg = "" if not s["dialog"] else ("<div style='position:absolute;inset:0;background:#0006'></div><div style='position:absolute;left:130px;top:165px;width:380px;"
          f"box-sizing:border-box;background:#fff;color:#222;padding:20px;border:2px solid #555;font-size:18px;font-weight:600'>{e(s['dialog'])}<div style='margin-top:14px;font-size:15px'>[ OK ]</div></div>")
    return (f"<div id=s style='position:relative;width:640px;height:384px;overflow:hidden;background:{t['bg']};color:{t['ink']};font-family:{t['font']}'>"
            f"<div style='background:{t['bar']};color:#fff;padding:11px 18px;font-size:19px;font-weight:700'>{e(s['title'])}"
            f"<span style='float:right;font-size:14px;font-weight:400;padding-top:3px'>Cost centre {s['cost']}</span></div>"
            f"<div style='margin:{10 + s['pad']}px 18px;background:{t['card']};padding:14px 16px;border:1px solid #8884'>{note}{body}</div>{dlg}</div>")
