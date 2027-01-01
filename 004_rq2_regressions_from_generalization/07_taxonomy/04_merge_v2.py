"""Merge the variant-2 taxonomy (17 what, 14 why) into a smaller scheme.

A merge only relabels: each v2 category maps to exactly one merged category.
The 36 regressions that the v2 review left uncoded (flag_why = split, old
category "Path replaced by new code") go to Y6, which merges both halves of
that split.

Inputs : runs/tax_v2/assignment.csv, runs/2a_final/summaries.csv
Outputs: runs/tax_v2/merged/{what_table.md, why_table.md, merge_map.md,
         assignment_merged.csv, review_merged_for_user.md}
"""
import csv, collections, pathlib

H = pathlib.Path(__file__).resolve().parent
V2 = H / "runs/tax_v2"
OUT = V2 / "merged"
OUT.mkdir(exist_ok=True)

WHAT = {  # merged id: (name, description, [v2 ids])
    "W1": ("Error or warning text changed",
           "The user sees a different message: it is reworded, reformatted, duplicated or new, "
           "or it has lost details such as the provider's error body, error code or source. "
           "What the program does is the same.", ["1", "2"]),
    "W2": ("Failure reported wrongly or hidden",
           "A failure gets the wrong error type, status, exit code or retry treatment, or it is "
           "swallowed and the operation returns an empty or normal result with no error.", ["3", "4"]),
    "W3": ("Operation now crashes",
           "An operation that worked now stops with an unintended exception, a crash or a failed "
           "external step. A deliberate rejection of input is W4, not W3.", ["5"]),
    "W4": ("Valid input rejected or misread",
           "Valid input (a file, a model response, an argument, a keystroke or a paste) is now "
           "rejected, not parsed, or treated as something else.", ["6", "7"]),
    "W5": ("Permission or safety decision changed",
           "A permission, approval, sandbox, redaction or command-safety check decides differently: "
           "something that was blocked is now allowed, or something that was allowed is now blocked.", ["8"]),
    "W6": ("User setting ignored",
           "A user setting, command-line option, saved choice or default is ignored, overridden, or "
           "applied with a different priority.", ["9"]),
    "W7": ("Different request sent to the model",
           "What the agent sends to the model provider changes: the prompt, history, tool list or tool "
           "results, or request parameters such as headers, roles, budgets and flags.", ["10", "11"]),
    "W8": ("Wrong output or saved data",
           "Text, files, paths, saved records, telemetry or cost and token estimates are changed, "
           "corrupted, or carry wrong or extra fields. What is sent to the model is W7; what is shown "
           "on screen is W10.", ["12", "17"]),
    "W9": ("Search or listing returns different items",
           "A file search, directory listing, glob, crawl, or discovery of skills, commands or sessions "
           "returns a different set of items or counts.", ["13"]),
    "W10": ("Screen shows something different",
            "What the terminal or web interface displays changes: layout, visibility, colours, escape "
            "codes, duplicated lines or display timing.", ["14"]),
    "W11": ("Action added or skipped",
            "The program now does something extra (starts a service, opens a window, creates a "
            "repository or snapshot, makes an extra request), or no longer does something it used to "
            "(cleanup, events, notifications, hooks).", ["15", "16"]),
}

WHY = {
    "Y1": ("Condition now matches too much",
           "B broadened a pattern, list, normalisation or branch condition, so inputs or states that "
           "B did not target now match as well.", ["1", "3"]),
    "Y2": ("Condition now matches too little",
           "B tightened an existing check or added a new one, so valid cases that passed before are "
           "now rejected or skipped.", ["2", "5"]),
    "Y3": ("Code runs without a needed check",
           "B removed an existing guard, fallback or early return, or added a new step that runs on "
           "every path instead of only on the cases B targeted.", ["4", "6"]),
    "Y4": ("Steps run in a different order",
           "B reordered statements, checks or awaits, so something runs earlier or later, or now "
           "overrides something else.", ["7"]),
    "Y5": ("Error handling changed",
           "B changed a catch, rethrow, wrapper or error mapping, so failures travel or are "
           "classified differently.", ["8"]),
    "Y6": ("Existing code path rewritten",
           "B rewrote an existing code path, in place or by routing it through a shared helper, and "
           "the new code behaves differently for existing callers, for example by dropping a "
           "parameter or using different defaults.", ["9", "10", "11", "split"]),
    "Y7": ("Fixed value or table changed",
           "B rewrote a fixed string, constant, format or lookup table, or left entries out of it, so "
           "existing cases get a different value.", ["12", "13"]),
    "Y8": ("Bug in the new code",
           "B's new code has a plain logic bug (an undefined name, shared mutable state, missing "
           "de-duplication) that has nothing to do with how far its condition reaches.", ["14"]),
}


def inverse(table):
    return {old: new for new, (_, _, olds) in table.items() for old in olds}


inv_what, inv_why = inverse(WHAT), inverse(WHY)
v2_what = {r.split("|")[1]: r.split("|")[2] for r in (V2 / "what_table.md").read_text().splitlines()[2:]}
v2_why = {r.split("|")[1]: r.split("|")[2] for r in (V2 / "why_table.md").read_text().splitlines()[2:]}
summ = {r["id"]: r for r in csv.DictReader(open(H / "runs/2a_final/summaries.csv"))}

rows = []
for r in csv.DictReader(open(V2 / "assignment.csv")):
    why_old = "split" if r["flag_why"] == "split" else r["why"]
    w, y = inv_what[r["what"]], inv_why[why_old]
    rows.append({
        "id": r["id"], "key": r["key"], "agent": summ[r["id"]]["agent"],
        "what": w, "what_name": WHAT[w][0], "why": y, "why_name": WHY[y][0],
        "v2_what": r["what"], "v2_what_name": v2_what[r["what"]],
        "v2_why": "" if why_old == "split" else r["why"],
        "v2_why_name": "(uncoded after v2 split of 'Path replaced by new code')" if why_old == "split"
                       else v2_why[r["why"]],
    })
assert len(rows) == 212

with open(OUT / "assignment_merged.csv", "w", newline="") as f:
    wr = csv.DictWriter(f, fieldnames=list(rows[0]))
    wr.writeheader(); wr.writerows(rows)

cw = collections.Counter(r["what"] for r in rows)
cy = collections.Counter(r["why"] for r in rows)


def table(defs, counts):
    s = "|id|name|description|count|\n|-|-|-|-|\n"
    return s + "".join(f"|{k}|{n}|{d}|{counts[k]}|\n" for k, (n, d, _) in defs.items())


(OUT / "what_table.md").write_text(table(WHAT, cw))
(OUT / "why_table.md").write_text(table(WHY, cy))

m = ["# Merge map: variant 2 → merged scheme\n",
     "Each variant-2 category goes to exactly one merged category. No model was rerun.\n",
     "\n## What (17 → 11)\n\n|merged|name|from v2|count|\n|-|-|-|-|\n"]
for k, (n, _, olds) in WHAT.items():
    m.append(f"|{k}|{n}|{'; '.join(f'{o} {v2_what[o]}' for o in olds)}|{cw[k]}|\n")
m.append("\n## Why (14 → 8)\n\n|merged|name|from v2|count|\n|-|-|-|-|\n")
for k, (n, _, olds) in WHY.items():
    src = [f"{o} {v2_why[o]}" if o != "split" else "36 regressions left uncoded by the v2 split"
           for o in olds]
    m.append(f"|{k}|{n}|{'; '.join(src)}|{cy[k]}|\n")
(OUT / "merge_map.md").write_text("".join(m))

# Review file: grouped by merged what category, then why.
rv = ["# Review of the merged taxonomy (provisional codes)\n\n",
      "For each regression: change **What** or **Why** to another id if you disagree. "
      "Category definitions are in `what_table.md` and `why_table.md`.\n\n"]
for k, (n, d, _) in WHAT.items():
    rv.append(f"## {k} {n} ({cw[k]})\n\n_{d}_\n\n")
    for r in sorted((r for r in rows if r["what"] == k), key=lambda r: (r["why"], r["id"])):
        s = summ[r["id"]]
        rv.append(f"### {r['id']} · {r['key']} · group {s['group']}\n\n"
                  f"- **What (effect):** {s['what']}\n- **Why (cause):** {s['why']}\n\n"
                  f"Provisional: **What {r['what']}** {r['what_name']} · "
                  f"**Why {r['why']}** {r['why_name']}\n\n"
                  f"Your decision: What = {r['what']}, Why = {r['why']}\n\n")
(OUT / "review_merged_for_user.md").write_text("".join(rv))

print("what", dict(cw)); print("why", dict(cy))
