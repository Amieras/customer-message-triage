"""The live class leaderboard: each team's best score, and how many points it is above the untuned baseline.

    streamlit run tools\\leaderboard_app.py
    streamlit run tools\\leaderboard_app.py --server.address 0.0.0.0     (so other computers on the network can open it)

Teams upload a predictions file in the sidebar with their team name and secret code. The table refreshes by itself.
Teams and codes are made by the instructor with tools\\leaderboard.py (see its header for the settings).
"""
import streamlit as st

import leaderboard as lb

st.set_page_config(page_title="Triage leaderboard", page_icon=":trophy:", layout="wide")


@st.cache_resource
def get_board():
    return lb.Board()


try:
    board = get_board()
except (OSError, ValueError) as e:
    st.error(f"The leaderboard could not start: {e}")
    st.stop()

n = len(board.gold)
st.title("Triage leaderboard")
st.caption(f"Score = the share of the {n} test messages where all three fields are right. "
           f"Change = points above the untuned baseline. One message is {100 / n:.0f} points, so a difference of a few points can be luck.")

with st.sidebar:
    st.header("Submit your answers")
    teams = list(board.teams())
    if not teams:
        st.info("No teams yet. The instructor adds them with `python tools\\leaderboard.py add-team \"Team name\"`.")
    team = st.selectbox("Your team", teams, index=None, placeholder="Pick your team") if teams else None
    code = st.text_input("Team code", type="password", help="The instructor gives each team a secret code")
    upload = st.file_uploader("predictions.jsonl", type=["jsonl", "json", "txt"], help="The file auto_eval.py writes: one line per test message")
    if st.button("Score my answers", disabled=not (team and code and upload)):
        try:
            r = board.submit(team, code, upload.getvalue().decode("utf-8-sig"))
            ch = "" if r["change_points"] is None else f" ({r['change_points']:+.0f} points from the baseline)"
            st.success(f"{r['team']}: {100 * r['score']:.0f}%{ch}." + (" New best." if r["new_best"] else f" Your best is still {100 * r['best']:.0f}%."))
            if r["missing"]:
                st.warning(f"{r['missing']} test message(s) had no answer in your file. They count as wrong.")
            if r["extra"]:
                st.warning(f"{r['extra']} line(s) had an id that is not a test message. They were ignored.")
            st.caption(f"Submissions left: {r['submissions_left']} of {board.max_submissions}")
        except lb.SubmitError as e:
            st.error(str(e))
        except (UnicodeDecodeError, OSError) as e:
            st.error(f"The file could not be read as text: {e}")
    st.caption(f"Each team may submit {board.max_submissions} times. Your best score counts.")


@st.fragment(run_every=10)
def show_board():
    base = board.baseline
    rows = board.standings()
    c1, c2, c3 = st.columns(3)
    c1.metric("Untuned baseline", "n/a" if base is None else f"{100 * base['exact']:.0f}%")
    done = [r for r in rows if r["best"] is not None]
    c2.metric("Best score", "-" if not done else f"{100 * done[0]['best']:.0f}%",
              None if not done or done[0]["change_points"] is None else f"{done[0]['change_points']:+.0f} points from baseline")
    c3.metric("Teams that have submitted", f"{len(done)} of {len(rows)}")

    pct = lambda v: "-" if v is None else f"{100 * v:.0f}%"                 # every cell is text, so an empty one shows "-" and not "None"
    chg = lambda v: "-" if v is None else f"{v:+.0f}"
    table = []
    if base is not None:
        table.append({"Rank": "-", "Team": "Untuned baseline", "Score": pct(base["exact"]), "Change (points)": "0",
                      "Category": pct(base["category"]), "Urgency": pct(base["urgency"]), "needs_human recall": pct(base["recall"]),
                      "Only JSON": pct(base["json_only"]), "Hard cases": pct(base["hard_exact"]), "Submissions": "-", "Last submission": "-"})
    for r in rows:
        table.append({"Rank": "-" if r["rank"] is None else str(r["rank"]), "Team": r["team"], "Score": pct(r["best"]),
                      "Change (points)": chg(r["change_points"]), "Category": pct(r["category"]), "Urgency": pct(r["urgency"]),
                      "needs_human recall": pct(r["recall"]), "Only JSON": pct(r["json_only"]), "Hard cases": pct(r["hard_exact"]),
                      "Submissions": str(r["submissions"]), "Last submission": lb.ago(r["last_ts"])})
    st.dataframe(table, hide_index=True, width="stretch")
    if done and board.baseline is not None:
        st.subheader("Change from the baseline, in points")
        st.bar_chart([{"Team": r["team"], "Points": r["change_points"]} for r in done], x="Team", y="Points")
    st.caption("The table updates by itself. Each team's row shows its best submission.")


show_board()
