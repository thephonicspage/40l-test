import streamlit as st
import csv, os
from datetime import datetime
from test_words import ORIGINAL, FORM_A, FORM_B, EXTRA, level_of

st.set_page_config(page_title="40L Research Testing", page_icon="🔬", layout="centered")

RESULTS_FILE   = os.path.join(os.path.dirname(__file__), "research_results.csv")
PAPER_TEST_URL = "https://thephonicspage.org/download/40lreadingtest.pdf"

def make_word_sheet(title, word_list):
    """Generate a printable HTML sheet for Form A or B in the same style as the paper test."""
    rows_html = ""
    for lv in range(1, 13):
        words = [w for num, w in word_list if level_of(num) == lv]
        if not words:
            continue
        row1, row2 = words[:5], words[5:]
        def cells(wlist):
            return "".join(f"<td>{w}</td>" for w in wlist)
        rows_html += f"""
        <tr class='level-row'>
            <td class='lvnum' rowspan='2'>{lv}</td>{cells(row1)}
        </tr>
        <tr class='level-row'>{cells(row2)}</tr>
        <tr class='spacer'><td colspan='6'></td></tr>"""

    return f"""<!DOCTYPE html><html><head><meta charset='utf-8'>
<title>40L Research Test — {title}</title>
<style>
  body {{ font-family: Arial, sans-serif; max-width: 720px; margin: 2rem auto; }}
  h1 {{ font-size: 1.3rem; text-align: center; }}
  h2 {{ font-size: 1rem; text-align: center; color: #555; font-weight: normal; margin-top: 0; }}
  table {{ border-collapse: collapse; width: 100%; margin-top: 1.5rem; }}
  td {{ padding: 0.35rem 0.5rem; font-size: 1.05rem; }}
  .lvnum {{ font-weight: bold; font-size: 1.1rem; width: 2rem;
            border-right: 1px solid #ccc; text-align: center; vertical-align: middle; }}
  .level-row td:not(.lvnum) {{ width: 18%; }}
  .spacer td {{ height: 0.5rem; }}
  p {{ font-size: 0.85rem; color: #666; text-align: center; margin-top: 1.5rem; }}
  @media print {{ body {{ margin: 1cm; }} }}
</style></head><body>
<h1>40L Quick Screen — {title}</h1>
<h2>Research Version · Read each word aloud · Say "skip" for words you can't figure out</h2>
<table>{rows_html}</table>
<p>©2013 by 40L, www.40L.org &nbsp;·&nbsp; Research use only — not for distribution</p>
</body></html>"""

def make_extra_words_sheet():
    """Generate a printable HTML sheet of Extra words in the same style as the paper test."""
    from collections import defaultdict
    levels = defaultdict(list)
    for num, word in EXTRA:
        levels[level_of(num)].append(word)

    rows_html = ""
    for lv in sorted(levels.keys()):
        words = levels[lv]
        row1 = words[:5]
        row2 = words[5:] if len(words) > 5 else []
        def cells(wlist):
            return "".join(f"<td>{w}</td>" for w in wlist)
        rows_html += f"""
        <tr class='level-row'>
            <td class='lvnum' rowspan='{"2" if row2 else "1"}'>{lv}</td>
            {cells(row1)}
        </tr>"""
        if row2:
            rows_html += f"<tr class='level-row'>{cells(row2)}</tr>"
        rows_html += "<tr class='spacer'><td colspan='6'></td></tr>"

    return f"""<!DOCTYPE html><html><head><meta charset='utf-8'>
<title>40L Research Test — Extra Words</title>
<style>
  body {{ font-family: Arial, sans-serif; max-width: 720px; margin: 2rem auto; }}
  h1 {{ font-size: 1.3rem; text-align: center; }}
  h2 {{ font-size: 1rem; text-align: center; color: #555; font-weight: normal; margin-top: 0; }}
  table {{ border-collapse: collapse; width: 100%; margin-top: 1.5rem; }}
  td {{ padding: 0.35rem 0.5rem; font-size: 1.05rem; }}
  .lvnum {{ font-weight: bold; font-size: 1.1rem; width: 2rem;
            border-right: 1px solid #ccc; text-align: center; vertical-align: middle; }}
  .level-row td:not(.lvnum) {{ width: 18%; }}
  .spacer td {{ height: 0.5rem; }}
  p {{ font-size: 0.85rem; color: #666; text-align: center; margin-top: 1.5rem; }}
  @media print {{ body {{ margin: 1cm; }} }}
</style></head><body>
<h1>40L Quick Screen — Extra Words</h1>
<h2>Research Version · Read each word aloud · Say "skip" for words you can't figure out</h2>
<table>{rows_html}</table>
<p>©2013 by 40L, www.40L.org &nbsp;·&nbsp; Extra words for research use only — not for distribution</p>
</body></html>"""
INVITE_CODE   = st.secrets.get("invite_code", "40Lresearch")
NOTIFY_EMAIL  = "lizphonics1991@me.com"
BREVO_KEY     = st.secrets.get("brevo_api_key", "")

def send_email_results(subject, body):
    """Send results email via Brevo. Silently skips if key not configured."""
    if not BREVO_KEY:
        return
    try:
        import urllib.request, json
        data = json.dumps({
            "sender":  {"name": "40L Research Test", "email": NOTIFY_EMAIL},
            "to":      [{"email": NOTIFY_EMAIL}],
            "subject": subject,
            "textContent": body,
        }).encode()
        req = urllib.request.Request(
            "https://api.brevo.com/v3/smtp/email",
            data=data,
            headers={
                "api-key": BREVO_KEY,
                "Content-Type": "application/json",
            },
            method="POST",
        )
        urllib.request.urlopen(req, timeout=10)
    except Exception:
        pass  # never crash the app over a notification email

SEQUENCES = {
    "original": ORIGINAL,
    "form_a":   FORM_A,
    "form_b":   FORM_B,
    "extra":    EXTRA,
}
SEQ_LABELS = {
    "original": "Original Test",
    "form_a":   "Form A",
    "form_b":   "Form B",
    "extra":    "Extra Words",
}

# ── helpers ───────────────────────────────────────────────────────────────────

def init_state():
    st.session_state.update(
        phase="intro",           # intro | testing | between | optional | results
        student_name="",
        student_grade="",
        student_age="",
        sequence_order=[],       # e.g. ['original','extra'] or ['original','extra','form_a']
        current_seq_idx=0,       # which sequence we're on
        idx=0,                   # word index within current sequence
        all_results={},          # {seq_name: ['correct'|'incorrect'|'skip', ...]}
        stopped=False,
        stop_reason="",
    )

def current_seq_name():
    return st.session_state.sequence_order[st.session_state.current_seq_idx]

def current_word_list():
    return SEQUENCES[current_seq_name()]

def consecutive_misses(results):
    count = 0
    for r in reversed(results):
        if r != "correct":
            count += 1
        else:
            break
    return count

def total_misses(results):
    return sum(1 for r in results if r != "correct")

def check_stop(results):
    if total_misses(results) >= 10:
        return True, "10 total words missed"
    if consecutive_misses(results) >= 5:
        return True, "5 words missed in a row"
    return False, ""

def score(results):
    return sum(1 for r in results if r == "correct")

def grade_level(results):
    return round(score(results) / 10, 1)

def mark(status):
    seq = current_seq_name()
    st.session_state.all_results.setdefault(seq, []).append(status)
    cur_results = st.session_state.all_results[seq]
    stopped, reason = check_stop(cur_results)
    word_list = current_word_list()

    if stopped or st.session_state.idx + 1 >= len(word_list):
        if stopped:
            st.session_state.stopped = True
            st.session_state.stop_reason = reason
        advance_sequence()
    else:
        st.session_state.idx += 1

def advance_sequence():
    st.session_state.stopped = False
    st.session_state.stop_reason = ""
    next_idx = st.session_state.current_seq_idx + 1
    if next_idx < len(st.session_state.sequence_order):
        st.session_state.current_seq_idx = next_idx
        st.session_state.idx = 0
        st.session_state.phase = "between"
    else:
        save_results()
        st.session_state.phase = "results"

def go_back():
    seq = current_seq_name()
    results = st.session_state.all_results.get(seq, [])
    if results:
        results.pop()
        st.session_state.all_results[seq] = results
        if st.session_state.idx > 0:
            st.session_state.idx -= 1

def stop_frustrated():
    st.session_state.stopped = True
    st.session_state.stop_reason = "student was getting frustrated"
    seq = current_seq_name()
    st.session_state.all_results.setdefault(seq, [])
    advance_sequence()

def save_results():
    row = {
        "timestamp":     datetime.now().isoformat(timespec="seconds"),
        "student_name":  st.session_state.student_name or "",
        "grade":         st.session_state.student_grade or "",
        "age":           st.session_state.student_age or "",
    }
    for seq, label in SEQ_LABELS.items():
        results = st.session_state.all_results.get(seq, [])
        if results:
            wlist = SEQUENCES[seq]
            missed_words = [wlist[i][1] for i, r in enumerate(results) if r != "correct"]
            row[f"{seq}_score"]      = score(results)
            row[f"{seq}_total"]      = len(results)
            row[f"{seq}_grade_level"]= grade_level(results)
            row[f"{seq}_missed"]     = "|".join(missed_words)
        else:
            row[f"{seq}_score"] = row[f"{seq}_total"] = row[f"{seq}_grade_level"] = row[f"{seq}_missed"] = ""

    file_exists = os.path.isfile(RESULTS_FILE)
    with open(RESULTS_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=row.keys())
        if not file_exists:
            writer.writeheader()
        writer.writerow(row)

    # build and send email summary
    name_str  = st.session_state.student_name or "Anonymous"
    grade_str = f"Grade: {st.session_state.student_grade}  " if st.session_state.student_grade else ""
    age_str   = f"Age: {st.session_state.student_age}" if st.session_state.student_age else ""
    lines = [
        f"40L Research Test Results — {datetime.now().strftime('%B %d, %Y %I:%M %p')}",
        f"Student: {name_str}  {grade_str}{age_str}".strip(),
        "",
    ]
    for seq, label in SEQ_LABELS.items():
        results = st.session_state.all_results.get(seq, [])
        if not results:
            continue
        wlist = SEQUENCES[seq]
        missed_words = [wlist[i][1] for i, r in enumerate(results) if r != "correct"]
        gl_str = f"  →  Grade level: {grade_level(results):.1f}" if seq in ("original","form_a","form_b") else ""
        lines.append(f"{label}: {score(results)}/{len(results)} correct{gl_str}")
        if missed_words:
            lines.append(f"  Missed: {', '.join(missed_words)}")
        lines.append("")
    send_email_results(
        subject=f"40L Research: {name_str} — {row.get('original_grade_level','?')} GL",
        body="\n".join(lines),
    )

# ── init ─────────────────────────────────────────────────────────────────────

if "phase" not in st.session_state:
    init_state()

# ── invite gate ───────────────────────────────────────────────────────────────

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if not st.session_state.authenticated:
    st.title("40L Research Testing")
    st.write("This tool is for invited participants only. Please enter your invite code.")
    code = st.text_input("Invite code", type="password")
    if st.button("Enter", type="primary"):
        if code.strip() == INVITE_CODE:
            st.session_state.authenticated = True
            st.rerun()
        else:
            st.error("That code isn't right — please check with Liz.")
    st.stop()

# ── intro page ────────────────────────────────────────────────────────────────

if st.session_state.phase == "intro":
    st.title("40L Research Testing")
    st.write(
        "Thank you for helping calibrate new test versions! "
        "Your child will take the standard test first, then a set of extra words. "
        "Optionally, you can give a second alternate version of the full test."
    )
    st.markdown("---")
    st.write("**Prefer paper?** Print the sheets you need before you start:")
    col_p1, col_p2 = st.columns(2)
    with col_p1:
        st.link_button("🖨 Print Original word sheet", PAPER_TEST_URL, use_container_width=True)
        st.download_button(
            "🖨 Print Form A word sheet",
            data=make_word_sheet("Form A", FORM_A),
            file_name="40L_form_a.html",
            mime="text/html",
            use_container_width=True,
        )
    with col_p2:
        st.download_button(
            "🖨 Print Extra words sheet",
            data=make_extra_words_sheet(),
            file_name="40L_extra_words.html",
            mime="text/html",
            use_container_width=True,
        )
        st.download_button(
            "🖨 Print Form B word sheet",
            data=make_word_sheet("Form B", FORM_B),
            file_name="40L_form_b.html",
            mime="text/html",
            use_container_width=True,
        )
    st.caption("Open each downloaded file in your browser and use File → Print.")
    st.markdown("---")
    st.markdown(
        "**Student info** — grade and age help with calibration and are greatly appreciated, "
        "but all fields are optional."
    )
    name  = st.text_input("Student name (optional)")
    grade = st.text_input("Student grade (optional, e.g. 4th, 8th, K)")
    age   = st.text_input("Student age (optional, e.g. 9, 14)")

    st.markdown("---")
    st.write("**After the original test and extra words, would you like to give additional tests?**")
    want_second = st.radio(
        "Additional tests (optional)",
        ["No thanks", "Yes — Form A", "Yes — Form B", "Yes — Form A and Form B"],
        horizontal=False,
    )

    if st.button("▶ Start testing", type="primary"):
        init_state()
        st.session_state.student_name  = name.strip()
        st.session_state.student_grade = grade.strip()
        st.session_state.student_age   = age.strip()
        order = ["original", "extra"]
        if want_second == "Yes — Form A":
            order.append("form_a")
        elif want_second == "Yes — Form B":
            order.append("form_b")
        elif want_second == "Yes — Form A and Form B":
            order += ["form_a", "form_b"]
        st.session_state.sequence_order = order
        st.session_state.phase = "testing"
        st.rerun()

# ── testing page ──────────────────────────────────────────────────────────────

elif st.session_state.phase == "testing":
    seq       = current_seq_name()
    word_list = current_word_list()
    idx       = st.session_state.idx
    word_num, word = word_list[idx]
    cur_results = st.session_state.all_results.get(seq, [])
    t_misses  = total_misses(cur_results)
    level     = level_of(word_num) if seq != "extra" else None

    # header
    col_l, col_r = st.columns([3, 1])
    with col_l:
        label = SEQ_LABELS[seq]
        loc   = f"Level {level} · " if level else ""
        st.markdown(f"**{label}** &nbsp;·&nbsp; {loc}Word {idx + 1} of {len(word_list)}")
    with col_r:
        st.markdown(f"Missed: {t_misses}/10")

    st.markdown("---")

    st.markdown(
        f"<div style='text-align:center; font-size:3.5rem; font-weight:600; "
        f"padding:2rem 0;'>{word}</div>",
        unsafe_allow_html=True,
    )

    st.markdown("---")

    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("✓ Correct", type="primary", use_container_width=True):
            mark("correct")
            st.rerun()
    with col2:
        if st.button("✗ Incorrect", use_container_width=True):
            mark("incorrect")
            st.rerun()
    with col3:
        if st.button("→ Skip", use_container_width=True):
            mark("skip")
            st.rerun()

    col_back, col_stop = st.columns(2)
    with col_back:
        if st.button("← Back", disabled=(len(cur_results) == 0), use_container_width=True):
            go_back()
            st.rerun()
    with col_stop:
        if st.button("⛔ Stop — too frustrated", use_container_width=True):
            stop_frustrated()
            st.rerun()

    if cur_results:
        icons = {"correct": "✓", "incorrect": "✗", "skip": "→"}
        trail = " ".join(icons[r] for r in cur_results[-10:])
        st.caption(f"Recent: {trail}")

# ── between sequences ─────────────────────────────────────────────────────────

elif st.session_state.phase == "between":
    prev_seq  = st.session_state.sequence_order[st.session_state.current_seq_idx - 1]
    next_seq  = current_seq_name()
    prev_res  = st.session_state.all_results.get(prev_seq, [])

    st.title(f"{SEQ_LABELS[prev_seq]} complete")
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Words correct", f"{score(prev_res)} / {len(prev_res)}")
    with col2:
        if prev_seq == "original":
            st.metric("Grade level so far", f"{grade_level(prev_res):.1f}")

    st.markdown("---")
    st.write(f"**Next: {SEQ_LABELS[next_seq]}**")
    if next_seq == "extra":
        st.write(
            "This set contains additional words being evaluated for future test versions. "
            "Same rules apply — read aloud, say 'skip' for any that are too hard."
        )
    else:
        st.write("Same instructions as before — read each word aloud.")

    if st.button(f"▶ Start {SEQ_LABELS[next_seq]}", type="primary"):
        st.session_state.phase = "testing"
        st.rerun()

# ── results page ──────────────────────────────────────────────────────────────

elif st.session_state.phase == "results":
    st.title("All done — thank you!")
    name = st.session_state.student_name
    if name:
        st.subheader(name)
    info = " · ".join(filter(None, [
        f"Grade: {st.session_state.student_grade}" if st.session_state.student_grade else "",
        f"Age: {st.session_state.student_age}" if st.session_state.student_age else "",
    ]))
    if info:
        st.write(info)

    st.markdown("---")
    for seq in st.session_state.sequence_order:
        results = st.session_state.all_results.get(seq, [])
        if not results:
            continue
        st.subheader(SEQ_LABELS[seq])
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Words correct", f"{score(results)} / {len(results)}")
        with col2:
            if seq in ("original", "form_a", "form_b"):
                st.metric("Grade level", f"{grade_level(results):.1f}")
            else:
                st.metric("Extra words correct", score(results))

        missed = [SEQUENCES[seq][i][1] for i, r in enumerate(results) if r != "correct"]
        if missed:
            with st.expander(f"Words missed ({len(missed)})"):
                st.write(", ".join(missed))
        st.markdown("---")

    st.success("Results saved — thank you for contributing to this research!")

    # build printable HTML summary
    rows_html = ""
    for seq in st.session_state.sequence_order:
        results = st.session_state.all_results.get(seq, [])
        if not results:
            continue
        missed_words = [SEQUENCES[seq][i][1] for i, r in enumerate(results) if r != "correct"]
        gl_str = f"{grade_level(results):.1f}" if seq in ("original","form_a","form_b") else "—"
        missed_str = ", ".join(missed_words) if missed_words else "none"
        rows_html += f"""
        <tr><td>{SEQ_LABELS[seq]}</td>
            <td>{score(results)}/{len(results)}</td>
            <td>{gl_str}</td>
            <td>{missed_str}</td></tr>"""

    name_html  = f"<p><b>Student:</b> {st.session_state.student_name}</p>" if st.session_state.student_name else ""
    info_parts = [f"Grade: {st.session_state.student_grade}" if st.session_state.student_grade else "",
                  f"Age: {st.session_state.student_age}" if st.session_state.student_age else ""]
    info_html  = f"<p>{' · '.join(p for p in info_parts if p)}</p>" if any(info_parts) else ""
    print_html = f"""<!DOCTYPE html><html><head><meta charset='utf-8'>
<title>40L Research Test Results</title>
<style>
  body {{ font-family: Arial, sans-serif; max-width: 700px; margin: 2rem auto; }}
  h1 {{ font-size: 1.4rem; }} h2 {{ font-size: 1.1rem; color: #444; }}
  table {{ border-collapse: collapse; width: 100%; margin-top: 1rem; }}
  th {{ background: #f0f0f0; text-align: left; padding: 0.4rem 0.6rem; }}
  td {{ padding: 0.4rem 0.6rem; border-bottom: 1px solid #ddd; vertical-align: top; }}
  p {{ margin: 0.3rem 0; }}
</style></head><body>
<h1>40L Quick Screen Reading Grade Level Test — Research Results</h1>
<h2>{datetime.now().strftime('%B %d, %Y')}</h2>
{name_html}{info_html}
<table><thead><tr><th>Test</th><th>Words correct</th><th>Grade level</th><th>Words missed</th></tr></thead>
<tbody>{rows_html}</tbody></table>
<p style='margin-top:1.5rem; font-size:0.8rem; color:#888;'>©2013 by 40L, www.40L.org</p>
</body></html>"""

    col_print, col_next = st.columns(2)
    with col_print:
        st.download_button(
            "🖨 Download results (print-ready)",
            data=print_html,
            file_name="40L_research_results.html",
            mime="text/html",
            use_container_width=True,
        )
    with col_next:
        if st.button("Test another child", type="primary", use_container_width=True):
            init_state()
            st.rerun()
