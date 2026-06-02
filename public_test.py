import streamlit as st
from datetime import datetime
from test_words import ORIGINAL, level_of

st.set_page_config(page_title="40L Reading Grade Level Test", page_icon="📖", layout="centered")

TOTAL_WORDS = len(ORIGINAL)
PAPER_TEST_URL = "https://thephonicspage.org/download/40lreadingtest.pdf"

# ── helpers ──────────────────────────────────────────────────────────────────

def init_state():
    st.session_state.phase = "intro"
    st.session_state.student_name = ""
    st.session_state.student_grade = ""
    st.session_state.idx = 0           # current word index (0-based)
    st.session_state.results = []      # list of 'correct'|'incorrect'|'skip'
    st.session_state.stopped = False
    st.session_state.stop_reason = ""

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
    return score(results) / 10

def mark(status):
    """Record a result for the current word and advance."""
    st.session_state.results.append(status)
    stopped, reason = check_stop(st.session_state.results)
    if stopped:
        st.session_state.stopped = True
        st.session_state.stop_reason = reason
        st.session_state.phase = "results"
    elif st.session_state.idx + 1 >= TOTAL_WORDS:
        st.session_state.phase = "results"
    else:
        st.session_state.idx += 1

def go_back():
    if st.session_state.results:
        st.session_state.results.pop()
        if st.session_state.idx > 0:
            st.session_state.idx -= 1

def stop_frustrated():
    st.session_state.stopped = True
    st.session_state.stop_reason = "student was getting frustrated"
    st.session_state.phase = "results"

# ── init ─────────────────────────────────────────────────────────────────────

if "phase" not in st.session_state:
    init_state()

# ── intro page ────────────────────────────────────────────────────────────────

if st.session_state.phase == "intro":
    st.title("40L Quick Screen Reading Grade Level Test")
    st.markdown(
        "The 40L Quick Screen is a fast, reliable way to measure a student's reading grade level. "
        "Your student reads a list of words aloud while you mark each one correct or incorrect — "
        "no reading passages, no timing, no guessing from context. "
        "The result is a grade level score to one decimal place (for example, 4.2).\n\n"
        "This test was normed to the National Right to Read Foundation's reading grade level test "
        "and has been used with large numbers of students across a wide range of ages and abilities. "
        "The National Right to Read Foundation is no longer in operation.\n\n"
        "*The test takes about 3–5 minutes.*"
    )

    with st.expander("How it works"):
        st.markdown(
            "- Words get progressively harder across 12 levels (10 words each).\n"
            "- The test stops automatically when 5 words in a row are missed, "
            "10 total are missed, or you stop it early.\n"
            "- Grade level = number of words correct ÷ 10.\n"
            "- Tell the student: *'Read each word aloud. If you can't figure one out, just say skip.'*\n"
            "- Do not confirm or correct their answers during the test."
        )

    st.markdown("---")
    st.markdown(
        "**Privacy note:** Name and grade are optional. "
        "No information is stored — results are only shown on screen."
    )
    name = st.text_input("Student name (optional)")
    grade = st.text_input("Student grade or age (optional)")

    col1, col2 = st.columns(2)
    with col1:
        if st.button("▶ Start test", type="primary", use_container_width=True):
            init_state()
            st.session_state.phase = "testing"
            st.session_state.student_name = name.strip()
            st.session_state.student_grade = grade.strip()
            st.rerun()
    with col2:
        st.link_button("🖨 Print paper version", PAPER_TEST_URL, use_container_width=True)

    st.caption(
        "Prefer paper? Print two copies — one for the student to read from, "
        "one for you to mark. You can also print the student copy and use this "
        "app for scoring."
    )

# ── test page ─────────────────────────────────────────────────────────────────

elif st.session_state.phase == "testing":
    idx = st.session_state.idx
    word_num, word = ORIGINAL[idx]
    level = level_of(word_num)
    t_misses = total_misses(st.session_state.results)
    c_misses = consecutive_misses(st.session_state.results)

    # header
    col_l, col_r = st.columns([3, 1])
    with col_l:
        st.markdown(f"**Level {level}** &nbsp;·&nbsp; Word {word_num} of {TOTAL_WORDS}")
    with col_r:
        st.markdown(f"Missed: {t_misses}/10", help="Test stops at 10 total or 5 in a row")

    st.markdown("---")

    # word display
    st.markdown(
        f"<div style='text-align:center; font-size:3.5rem; font-weight:600; "
        f"padding:2rem 0;'>{word}</div>",
        unsafe_allow_html=True,
    )

    st.markdown("---")

    # marking buttons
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

    # back + stop
    col_back, col_stop = st.columns([1, 1])
    with col_back:
        if st.button("← Back", disabled=(len(st.session_state.results) == 0),
                     use_container_width=True):
            go_back()
            st.rerun()
    with col_stop:
        if st.button("⛔ Stop — too frustrated", use_container_width=True):
            stop_frustrated()
            st.rerun()

    # show last few results as a breadcrumb
    if st.session_state.results:
        recent = st.session_state.results[-10:]
        icons = {"correct": "✓", "incorrect": "✗", "skip": "→"}
        trail = " ".join(icons[r] for r in recent)
        st.caption(f"Recent: {trail}")

# ── results page ──────────────────────────────────────────────────────────────

elif st.session_state.phase == "results":
    results = st.session_state.results
    raw = score(results)
    gl = grade_level(results)
    name = st.session_state.student_name or "Student"
    grade = st.session_state.student_grade

    st.title("Results")

    if st.session_state.student_name:
        st.subheader(st.session_state.student_name)
    if grade:
        st.write(f"Grade / Age: {grade}")

    if st.session_state.stopped:
        st.info(f"Test stopped: {st.session_state.stop_reason}.")

    st.markdown("---")
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Words correct", f"{raw} / {len(results)}")
    with col2:
        st.metric("Reading grade level", f"{gl:.1f}")

    st.caption(
        "Grade level = words correct ÷ 10. "
        "For example, 42 correct = grade level 4.2."
    )

    # missed words
    missed = [ORIGINAL[i][1] for i, r in enumerate(results) if r != "correct"]
    if missed:
        with st.expander(f"Words missed ({len(missed)})"):
            st.write(", ".join(missed))

    st.markdown("---")

    # build printable HTML
    missed_html = ""
    if missed:
        missed_html = f"<p><b>Words missed:</b> {', '.join(missed)}</p>"
    name_html  = f"<p><b>Student:</b> {st.session_state.student_name}</p>" if st.session_state.student_name else ""
    grade_html = f"<p><b>Grade / Age:</b> {st.session_state.student_grade}</p>" if st.session_state.student_grade else ""
    stop_html  = f"<p><i>Test stopped: {st.session_state.stop_reason}.</i></p>" if st.session_state.stopped else ""
    print_html = f"""<!DOCTYPE html><html><head><meta charset='utf-8'>
<title>40L Reading Test Results</title>
<style>
  body {{ font-family: Arial, sans-serif; max-width: 600px; margin: 2rem auto; }}
  h1 {{ font-size: 1.4rem; }} h2 {{ font-size: 1.1rem; color: #444; }}
  .scores {{ display: flex; gap: 2rem; margin: 1rem 0; }}
  .score-box {{ border: 1px solid #ccc; padding: 0.75rem 1.5rem; border-radius: 6px; text-align: center; }}
  .score-box .value {{ font-size: 2rem; font-weight: bold; }}
  .score-box .label {{ font-size: 0.8rem; color: #666; }}
  p {{ margin: 0.3rem 0; }}
</style></head><body>
<h1>40L Quick Screen Reading Grade Level Test</h1>
<h2>Results — {datetime.now().strftime('%B %d, %Y')}</h2>
{name_html}{grade_html}{stop_html}
<div class='scores'>
  <div class='score-box'><div class='value'>{raw}/{len(results)}</div><div class='label'>Words correct</div></div>
  <div class='score-box'><div class='value'>{gl:.1f}</div><div class='label'>Reading grade level</div></div>
</div>
{missed_html}
<p style='margin-top:1.5rem; font-size:0.8rem; color:#888;'>
  Grade level = words correct ÷ 10. &nbsp;©2013 by 40L, www.40L.org</p>
</body></html>"""

    col_print, col_next = st.columns(2)
    with col_print:
        st.download_button(
            "🖨 Download results (print-ready)",
            data=print_html,
            file_name="40L_results.html",
            mime="text/html",
            use_container_width=True,
        )
    with col_next:
        if st.button("Test another child", type="primary", use_container_width=True):
            init_state()
            st.rerun()
