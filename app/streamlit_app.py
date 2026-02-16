"""
Smoke Test Analyser — Professional UI v2
Routes all requests through the LangGraph agent (AgentExecutor inside agent_node).
Compatible with langgraph==0.0.20 + langchain-core==0.1.10
"""

import os
import sys
import json
from datetime import datetime
from pathlib import Path

import streamlit as st
from langchain_core.messages import HumanMessage, AIMessage

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from agent.graph import report_analyser_graph


# ── Page config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Report Analyser",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── CSS ────────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
:root{
  --red:#D5001C;--dark:#131313;--panel:#1E1E1E;
  --border:#2E2E2E;--text:#EBEBEB;--muted:#888;
  --green:#00C25A;--amber:#FFB300;--blue:#1E8FFF;
}
html,body,[data-testid="stAppViewContainer"]{
  background:var(--dark)!important;color:var(--text)!important;
  font-family:'Inter','Segoe UI',sans-serif;}
[data-testid="stSidebar"]{background:#181818!important;
  border-right:1px solid var(--border);}
[data-testid="stSidebar"] *{color:var(--text)!important;}

/* Header */
.hdr{display:flex;align-items:center;gap:14px;
  padding:18px 0 14px;border-bottom:2px solid var(--red);margin-bottom:20px;}
.hdr h1{margin:0;font-size:1.65rem;font-weight:700;letter-spacing:-.5px;}
.hdr .sub{font-size:.82rem;color:var(--muted);margin-top:3px;}
.badge{background:var(--red);color:#fff;font-size:.6rem;font-weight:700;
  letter-spacing:1px;padding:2px 7px;border-radius:3px;
  text-transform:uppercase;vertical-align:middle;margin-left:8px;}

/* Section label */
.sec{font-size:.68rem;font-weight:700;letter-spacing:1.3px;
  text-transform:uppercase;color:var(--muted);
  padding-bottom:6px;border-bottom:1px solid var(--border);margin:18px 0 10px;}

/* Chat */
.chat-wrap{height:480px;overflow-y:auto;padding:14px 16px;
  background:var(--panel);border:1px solid var(--border);
  border-radius:12px;margin-bottom:10px;}
.msg{display:flex;gap:10px;margin-bottom:16px;align-items:flex-start;}
.msg.u{flex-direction:row-reverse;}
.av{width:32px;height:32px;border-radius:50%;display:flex;
  align-items:center;justify-content:center;font-size:.95rem;flex-shrink:0;}
.av.u{background:var(--red);color:#fff;}
.av.a{background:#2A2A2A;border:1px solid var(--border);}
.bbl{max-width:74%;padding:11px 15px;border-radius:12px;
  font-size:.855rem;line-height:1.55;white-space:pre-wrap;}
.bbl.u{background:var(--red);color:#fff;border-top-right-radius:2px;}
.bbl.a{background:#272727;border:1px solid var(--border);
  color:var(--text);border-top-left-radius:2px;}
.ts{font-size:.68rem;color:var(--muted);margin-top:5px;}

/* Status pill */
.pill{display:inline-flex;align-items:center;gap:5px;padding:3px 11px;
  border-radius:20px;font-size:.72rem;font-weight:600;
  text-transform:uppercase;letter-spacing:.4px;}
.pill.idle{background:#242424;color:var(--muted);border:1px solid var(--border);}
.pill.analyzing{background:#0d1f33;color:var(--blue);border:1px solid var(--blue);}
.pill.complete{background:#0d2318;color:var(--green);border:1px solid var(--green);}
.pill.error{background:#2e0f0f;color:#ff5555;border:1px solid #ff5555;}

/* Metric cards */
.mc{background:var(--panel);border:1px solid var(--border);
  border-radius:10px;padding:15px 18px;text-align:center;}
.mc .v{font-size:1.85rem;font-weight:700;line-height:1;}
.mc .l{font-size:.68rem;color:var(--muted);text-transform:uppercase;
  letter-spacing:.6px;margin-top:4px;}
.dg{color:var(--green);font-size:.78rem;font-weight:600;}
.dr{color:#ff5555;font-size:.78rem;font-weight:600;}
.dn{color:var(--amber);font-size:.78rem;font-weight:600;}

/* File card */
.fc{background:#222;border:1px solid var(--border);border-left:3px solid var(--red);
  border-radius:6px;padding:8px 12px;margin:5px 0;font-size:.76rem;}
.fc .fn{font-weight:600;word-break:break-all;}
.fc .fm{color:var(--muted);margin-top:2px;}

.stButton>button{border-radius:7px!important;font-weight:600!important;}
.stButton>button[kind="primary"]{
  background:var(--red)!important;border:none!important;color:#fff!important;}
.stButton>button[kind="primary"]:hover{background:#b5001a!important;}
div[data-testid="stChatInput"] textarea{
  background:#232323!important;border:1px solid var(--border)!important;
  color:var(--text)!important;border-radius:8px!important;}
#MainMenu,footer{visibility:hidden;}
</style>
""", unsafe_allow_html=True)


# ── Session state ──────────────────────────────────────────────────────────────
def init():
    defs = dict(
        chat=[],
        chat_history=[],       # LangChain message objects for agent
        report1_path=None,
        report2_path=None,
        agent_status="idle",
        charts=[],
        pdf=None,
        pptx=None,
        comparison=None,
    )
    for k, v in defs.items():
        if k not in st.session_state:
            st.session_state[k] = v

def now():
    return datetime.now().strftime("%H:%M")

def add_msg(role, content):
    st.session_state.chat.append({"role": role, "content": content, "ts": now()})


# ── File save ──────────────────────────────────────────────────────────────────
def save_upload(f, prefix):
    d = ROOT / "temp_uploads"
    d.mkdir(exist_ok=True)
    p = d / f"{prefix}_{f.name}"
    p.write_bytes(f.getbuffer())
    return str(p.resolve())


# ── Try to extract comparison dict from tool_results strings ───────────────────
def _parse_comparison_from_results(tool_results: list):
    for raw in tool_results:
        try:
            # tool_results are like "(AgentAction(...), '{...}')"
            # find the JSON dict part
            idx = raw.find("{")
            if idx == -1:
                continue
            candidate = raw[idx:]
            # strip trailing )
            candidate = candidate.rstrip(")")
            d = json.loads(candidate)
            if isinstance(d, dict) and d.get("success") and "statistics" in d:
                return d
        except Exception:
            continue
    return None


# ── Agent runner ───────────────────────────────────────────────────────────────
def run_agent(user_text: str):
    st.session_state.agent_status = "analyzing"

    state_in = {
        "messages":          [],
        "chat_history":      list(st.session_state.chat_history),
        "input":             user_text,
        "report1_path":      st.session_state.report1_path,
        "report2_path":      st.session_state.report2_path,
        "report1_data":      None,
        "report2_data":      None,
        "comparison_results": None,
        "insights":          None,
        "recommendations":   None,
        "visualizations":    st.session_state.charts or None,
        "pdf_report_path":   st.session_state.pdf,
        "pptx_report_path":  st.session_state.pptx,
        "agent_outcome":     "",
        "tool_results":      [],
        "intermediate_steps": [],
        "analysis_timestamp": None,
        "processing_status": "idle",
    }

    try:
        result = report_analyser_graph.invoke(
            state_in,
            config={"recursion_limit": 5},   # single node → always ends in 1 step
        )

        reply = result.get("agent_outcome", "")

        # Update chat history for next turn
        st.session_state.chat_history = list(result.get("chat_history") or [])

        # Artefacts
        charts = [c for c in (result.get("visualizations") or []) if c and os.path.exists(c)]
        if charts:
            st.session_state.charts = charts

        pdf = result.get("pdf_report_path")
        if pdf and os.path.exists(pdf):
            st.session_state.pdf = pdf

        pptx = result.get("pptx_report_path")
        if pptx and os.path.exists(pptx):
            st.session_state.pptx = pptx

        # Try to extract comparison data for metrics panel
        comp = _parse_comparison_from_results(result.get("tool_results") or [])
        if comp:
            st.session_state.comparison = comp

        st.session_state.agent_status = result.get("processing_status", "complete")
        add_msg("agent", reply or "✅ Done.")

    except Exception as exc:
        import traceback
        err = f"⚠️ {exc}\n\n{traceback.format_exc()}"
        add_msg("agent", err)
        st.session_state.agent_status = "error"


# ── Sidebar ────────────────────────────────────────────────────────────────────
def render_sidebar():
    with st.sidebar:
        st.markdown("""
        <div style="text-align:center;padding:10px 0 22px">
          <div style="font-size:2rem">🔬</div>
          <div style="font-size:1rem;font-weight:700">Report Analyser</div>
          <div style="font-size:.66rem;color:#555;letter-spacing:.6px">
            LANGGRAPH · AGENTEXECUTOR
          </div>
        </div>""", unsafe_allow_html=True)

        s = st.session_state.agent_status
        icons  = {"idle":"🔘","analyzing":"⚡","complete":"✅","error":"❌"}
        labels = {"idle":"Idle","analyzing":"Analysing…","complete":"Complete","error":"Error"}
        st.markdown(
            f'<div class="sec">Agent Status</div>'
            f'<div class="pill {s}">{icons.get(s,"🔘")} {labels.get(s,"Idle")}</div>',
            unsafe_allow_html=True)

        st.markdown('<div class="sec">Upload Reports</div>', unsafe_allow_html=True)
        r1f = st.file_uploader("Report 1 — previous build", type=["xlsx","xlsm"], key="up1")
        r2f = st.file_uploader("Report 2 — current build",  type=["xlsx","xlsm"], key="up2")

        if r1f:
            st.session_state.report1_path = save_upload(r1f, "report1")
            st.markdown(f'<div class="fc"><div class="fn">📋 {r1f.name}</div>'
                        f'<div class="fm">Report 1 — ready</div></div>', unsafe_allow_html=True)
        if r2f:
            st.session_state.report2_path = save_upload(r2f, "report2")
            st.markdown(f'<div class="fc"><div class="fn">📋 {r2f.name}</div>'
                        f'<div class="fm">Report 2 — ready</div></div>', unsafe_allow_html=True)

        st.markdown('<div class="sec">Quick Actions</div>', unsafe_allow_html=True)
        both = bool(st.session_state.report1_path and st.session_state.report2_path)

        if st.button("🚀 Full Analysis", use_container_width=True, type="primary", disabled=not both):
            msg = ("Please run a full analysis: parse both reports, compare them, "
                   "generate all visualisations, create a PDF report and PowerPoint "
                   "presentation, then give me an executive summary.")
            add_msg("user", msg)
            with st.spinner("Agent working…"):
                run_agent(msg)
            st.rerun()

        if st.button("📊 Charts Only", use_container_width=True, disabled=not both):
            msg = "Parse both reports and generate the pass/fail comparison chart and trend chart."
            add_msg("user", msg)
            with st.spinner("Agent working…"):
                run_agent(msg)
            st.rerun()

        if st.button("⚠️ Show Regressions", use_container_width=True, disabled=not both):
            msg = "Parse both reports and identify all regressions — tests that worsened between builds."
            add_msg("user", msg)
            with st.spinner("Agent working…"):
                run_agent(msg)
            st.rerun()

        if st.button("🧹 Clear Chat", use_container_width=True):
            st.session_state.chat = []
            st.session_state.chat_history = []
            st.session_state.agent_status = "idle"
            st.rerun()

        if st.session_state.pdf and os.path.exists(st.session_state.pdf):
            st.markdown('<div class="sec">Downloads</div>', unsafe_allow_html=True)
            with open(st.session_state.pdf, "rb") as f:
                st.download_button("📄 Download PDF", data=f.read(),
                    file_name=f"smoke_analysis_{datetime.now().strftime('%Y%m%d')}.pdf",
                    mime="application/pdf", use_container_width=True)

        if st.session_state.pptx and os.path.exists(st.session_state.pptx):
            with open(st.session_state.pptx, "rb") as f:
                st.download_button("📊 Download PowerPoint", data=f.read(),
                    file_name=f"smoke_analysis_{datetime.now().strftime('%Y%m%d')}.pptx",
                    mime="application/vnd.openxmlformats-officedocument.presentationml.presentation",
                    use_container_width=True)


# ── Metrics panel ──────────────────────────────────────────────────────────────
def render_metrics():
    comp = st.session_state.comparison
    if not comp:
        return
    st.markdown('<div class="sec">Latest Comparison — Key Metrics</div>', unsafe_allow_html=True)
    r2    = comp.get("statistics", {}).get("report2", {})
    delta = comp.get("statistics", {}).get("deltas",  {})
    trend = comp.get("trend", "—")

    def d(val, invert=False):
        if val == 0: return f'<span class="dn">±0</span>'
        cls = ("dr" if val > 0 else "dg") if invert else ("dg" if val > 0 else "dr")
        return f'<span class="{cls}">{"+" if val>0 else ""}{val}</span>'

    c1,c2,c3,c4,c5 = st.columns(5)
    with c1:
        st.markdown(f'<div class="mc"><div class="v">{r2.get("passed","—")}</div>'
                    f'<div class="l">Passed</div>{d(delta.get("passed",0))}</div>',
                    unsafe_allow_html=True)
    with c2:
        st.markdown(f'<div class="mc"><div class="v">{r2.get("failed","—")}</div>'
                    f'<div class="l">Failed</div>{d(delta.get("failed",0),invert=True)}</div>',
                    unsafe_allow_html=True)
    with c3:
        st.markdown(f'<div class="mc"><div class="v">{r2.get("conditionally_passed","—")}</div>'
                    f'<div class="l">COK</div>{d(delta.get("conditionally_passed",0))}</div>',
                    unsafe_allow_html=True)
    with c4:
        pr = r2.get("pass_rate", 0)
        dp = round(delta.get("pass_rate", 0), 1)
        st.markdown(f'<div class="mc"><div class="v">{pr}%</div>'
                    f'<div class="l">Pass Rate</div>{d(dp)}</div>',
                    unsafe_allow_html=True)
    with c5:
        icon  = "📈" if "IMPROV" in trend else ("📉" if "REGRESS" in trend else "➡️")
        label = trend.replace("📈","").replace("📉","").replace("➡️","").strip()
        st.markdown(f'<div class="mc"><div class="v" style="font-size:1.5rem">{icon}</div>'
                    f'<div class="l">Trend</div>'
                    f'<div style="font-size:.7rem;color:#aaa">{label}</div></div>',
                    unsafe_allow_html=True)


# ── Charts panel ───────────────────────────────────────────────────────────────
def render_charts():
    charts = [c for c in st.session_state.charts if os.path.exists(c)]
    if not charts:
        return
    st.markdown('<div class="sec">Generated Visualisations</div>', unsafe_allow_html=True)
    cols = st.columns(len(charts))
    for col, path in zip(cols, charts):
        with col:
            st.image(path, use_column_width=True)


# ── Chat panel ─────────────────────────────────────────────────────────────────
def render_chat():
    st.markdown('<div class="sec">Conversation with Agent</div>', unsafe_allow_html=True)

    inner = ""
    for m in st.session_state.chat:
        cls = "u" if m["role"] == "user" else "a"
        av  = "👤" if m["role"] == "user" else "🤖"
        txt = (m["content"]
               .replace("&","&amp;").replace("<","&lt;").replace(">","&gt;"))
        inner += (f'<div class="msg {cls}">'
                  f'<div class="av {cls}">{av}</div>'
                  f'<div class="bbl {cls}">{txt}'
                  f'<div class="ts">{m.get("ts","")}</div></div></div>')

    if not inner:
        inner = """
        <div style="text-align:center;color:#444;padding:70px 20px">
          <div style="font-size:2.4rem;margin-bottom:12px">🤖</div>
          <div style="color:#666;font-size:.92rem">
            Upload your Excel reports in the sidebar,<br>
            then ask me anything or click a Quick Action button.
          </div>
        </div>"""

    st.markdown(f'<div class="chat-wrap">{inner}</div>', unsafe_allow_html=True)

    if st.session_state.agent_status == "analyzing":
        st.markdown(
            '<div style="text-align:center;color:#555;font-size:.78rem;padding:4px">'
            '⚡ Agent is working…</div>', unsafe_allow_html=True)

    # Suggestion chips
    suggestions = ["📊 Compare both reports","⚠️ Show regressions",
                   "📄 Generate PDF","🎯 Make PowerPoint",
                   "📈 Summarise trends","❓ Which areas failed?"]
    st.markdown('<div style="margin-bottom:5px;font-size:.7rem;color:#555">Suggestions:</div>',
                unsafe_allow_html=True)
    cols = st.columns(len(suggestions))
    for col, s in zip(cols, suggestions):
        with col:
            if st.button(s, key=f"sug_{s}", use_container_width=True):
                add_msg("user", s)
                with st.spinner("Agent working…"):
                    run_agent(s)
                st.rerun()

    user_input = st.chat_input(
        "Ask the agent — e.g. 'Compare both reports and list failures by area'")
    if user_input and user_input.strip():
        add_msg("user", user_input.strip())
        with st.spinner("Agent working…"):
            run_agent(user_input.strip())
        st.rerun()


# ── Main ───────────────────────────────────────────────────────────────────────
def main():
    init()
    render_sidebar()

    st.markdown("""
    <div class="hdr">
      <div style="font-size:2rem">🔬</div>
      <div>
        <h1>Report Analyser <span class="badge">v2</span></h1>
        <div class="sub">
          AI-Powered Report Intelligence · LangGraph Agent
        </div>
      </div>
    </div>""", unsafe_allow_html=True)

    render_metrics()
    render_charts()
    render_chat()


if __name__ == "__main__":
    main()
