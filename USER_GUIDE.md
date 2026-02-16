# User Guide — Report Analyser

## Getting Started

### Prerequisites

- Python 3.10+
- An [OpenRouter](https://openrouter.ai) API key
- Two Excel reports (`.xlsx` or `.xlsm`) you want to compare

### Installation

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Set up environment
cp .env.example .env
# Open .env and add your OPENROUTER_API_KEY

# 3. Launch
streamlit run app/streamlit_app.py
```

---

## The Interface

```
┌─────────────────────┬─────────────────────────────────────────┐
│                     │  Header: Report Analyser                 │
│    SIDEBAR          ├─────────────────────────────────────────┤
│                     │  Metrics panel  (after first analysis)   │
│  • Agent status     ├─────────────────────────────────────────┤
│  • Upload R1 / R2   │  Charts panel   (after charts created)   │
│  • Quick actions    ├─────────────────────────────────────────┤
│  • Downloads        │                                         │
│                     │         CHATBOT WINDOW                  │
│                     │                                         │
│                     │  [Suggestion chips]                     │
│                     │  [Chat input]                           │
└─────────────────────┴─────────────────────────────────────────┘
```

---

## Step-by-Step Workflow

### 1. Upload Reports

In the **sidebar**, upload:
- **Report 1** — the previous / baseline build
- **Report 2** — the current / latest build

Both must be `.xlsx` or `.xlsm` files.

### 2. Run Analysis

Use the **Quick Action** buttons for common workflows:

| Button | What it does |
|---|---|
| 🚀 **Full Analysis** | Parses both reports → compares → creates charts → generates PDF + PPTX → executive summary |
| 📊 **Charts Only** | Creates comparison charts without generating documents |
| ⚠️ **Show Regressions** | Identifies tests that worsened between the two builds |

Or type anything in the **chat input** at the bottom.

### 3. Chat with the Agent

The chatbot supports full multi-turn conversation:

```
You:   Compare both reports
Agent: [analysis summary with trend and deltas]

You:   Which functional area has the most failures?
Agent: [lists areas by failure count]

You:   Generate a PDF for the leadership meeting
Agent: [generates PDF, download button appears in sidebar]
```

### 4. Download Reports

When the agent generates a PDF or PowerPoint, **Download** buttons appear in the sidebar. Files are named with today's date.

---

## Example Prompts

**Basic analysis**
- *"Parse both reports and give me a summary"*
- *"What is the pass rate in the current build?"*
- *"How many tests failed compared to the previous build?"*

**Comparison & trends**
- *"Compare both reports and highlight regressions"*
- *"Which functional areas improved the most?"*
- *"Is the overall trend positive or negative?"*

**Visualisations**
- *"Create a pass/fail comparison chart"*
- *"Show me a trend chart"*
- *"Generate a gauge chart for Report 2"*

**Document generation**
- *"Generate a PDF report with all failure details"*
- *"Make a PowerPoint presentation for tomorrow's meeting"*
- *"Create both PDF and PowerPoint"*

---

## Expected Excel Format

The tool expects a structured Excel report with two sheets:

**Sheet 1: `Test Report overview`**

| Row | Column | Description |
|---|---|---|
| 3 | D | Project name |
| 5 | D | Build identifier |
| 6 | D | Variant |
| 9 | D | Test start date |
| 16–20 | D | Test counts: Total, Not Tested, Passed, COK, Failed |

**Sheet 2: `Report Details`**

Must contain columns:
- `SW Functionality` — functional area grouping
- `Test Result` — `OK`, `COK`, `NOK`, or `NT`
- `Id` — test case identifier
- `Test Idea description / details` — test description
- `Bug ID` — linked defect (optional)

---

## Troubleshooting

**"OPENROUTER_API_KEY not found"**  
→ Make sure `.env` exists and contains `OPENROUTER_API_KEY=your_key_here`

**"Failed to parse report"**  
→ Verify the Excel file has the required sheets and column layout described above

**Agent returns a tool error**  
→ Check the terminal output for the full traceback. Most common cause is a missing or mis-named column in the Excel file.

**Charts not appearing**  
→ The `outputs/` directory is created automatically. Check that the process has write permission to the project folder.

**Download button not appearing**  
→ Generation must complete successfully. Ask the agent: *"Did the PDF generate successfully? What is the file path?"*
