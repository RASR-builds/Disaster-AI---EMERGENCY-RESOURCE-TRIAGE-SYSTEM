# 🚨 DISASTERAI — Emergency Resource Triage System

A multi-agent disaster triage system powered by **CrewAI**, **GPT-4o-mini**, and **Streamlit**.

---

## Features

### 🤖 5 Specialized CrewAI Agents

| Agent                    | Role               | Specialization                    |
| ------------------------ | ------------------ | --------------------------------- |
| 🎖️ Incident Commander   | Lead classifier    | ICS + START/SALT triage protocol  |
| 📦 Resource Specialist   | Allocation logic   | Crisis Standards of Care (CSC)    |
| 🏥 Medical Director      | Medical protocols  | Disaster-specific medicine        |
| 📡 Logistics Coordinator | Dispatch & comms   | NIMS/ICS framework                |
| ⚖️ Ethics Officer        | Decision synthesis | Humanitarian ethics + JSON output |

---

### 🌍 Supported Disaster Types

* 🏚️ **Earthquake** — Crush injuries, USAR operations, 72-hour rescue window
* 🌀 **Hurricane** — Flooding, storm surge, evacuation logistics
* 🔥 **Wildfire** — Burns, smoke inhalation, airway management
* 🌊 **Flood** — Drowning risk, hypothermia, disease exposure
* 🌪️ **Tornado** — Mass casualty, penetrating trauma
* 🌊 **Tsunami** — Marine rescue, staged response
* 🚑 **Mass Casualty** — START/SALT triage protocol

---

### 📊 Key Outputs

* **Triage Priority** (IMMEDIATE → EXPECTANT)
* **Urgency Score** (0–100 with visual indicator)
* **Casualty Estimates** by severity
* **Resource Allocation Decisions** under scarcity
* **6-Hour Response Timeline**
* **Ethical Rationale** for decisions
* **Mutual Aid Recommendations**

---

## Setup

1. Create a `.env` file in the project root:

```env
OPENAI_API_KEY=your_key_here
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Run the application:

```bash
streamlit run app.py
```

---

## Usage

1. Select a **disaster type**
2. Adjust **resource availability** and **victim count**
3. Provide a scenario (or use a quick preset)
4. Click **ACTIVATE TRIAGE CREW**
5. Review the generated triage decision and response plan

---

## Architecture

```
User Input
    │
    ▼
┌─────────────────────────────────────────┐
│        CrewAI Sequential Pipeline       │
│                                         │
│  🎖️ Incident Commander                 │
│       ↓ classification + scoring        │
│  📦 Resource Specialist                 │
│       ↓ resource allocation             │
│  🏥 Medical Director                    │
│       ↓ medical protocols               │
│  📡 Logistics Coordinator               │
│       ↓ dispatch + timeline             │
│  ⚖️ Ethics Officer                     │
│       ↓ final synthesis                │
└─────────────────────────────────────────┘
    │
    ▼
Structured Triage Decision
```

---

## Disclaimer

**For decision support only.**
This system does not replace trained emergency personnel.

Based on:

* Crisis Standards of Care
* START/SALT Triage Protocols
* NIMS / ICS Frameworks
