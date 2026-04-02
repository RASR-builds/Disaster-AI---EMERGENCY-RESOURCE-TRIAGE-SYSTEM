import streamlit as st
import os
import json
import time
from datetime import datetime
from dotenv import load_dotenv
from crewai import Crew, Process
from crewai.tools import BaseTool
from typing import Type
from Pydantic_bases import ResourceAssessmentInput, VictimScoringInput
from pydantic_agents import create_agents
from Pydantic_tasks import create_tasks
from pydantic import BaseModel
from typing import Type

load_dotenv()
api_key = os.getenv("OPENAI_API_KEY")

# ─── Page Config ───────────────────────────────────────────────
st.set_page_config(
    page_title="DISASTERAI — Emergency Resource Triage",
    page_icon="🚨",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─── Custom CSS ────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=Barlow+Condensed:wght@300;500;700;900&display=swap');

:root {
  --red: #FF2D2D;
  --amber: #FF9500;
  --yellow: #FFD60A;
  --green: #30D158;
  --blue: #0A84FF;
  --bg: #0A0A0A;
  --surface: #141414;
  --surface2: #1C1C1C;
  --border: #2A2A2A;
  --text: #F2F2F2;
  --muted: #888;
}

html, body, .stApp {
  background-color: var(--bg) !important;
  color: var(--text) !important;
  font-family: 'Barlow Condensed', sans-serif;
}

.stApp > header { background: transparent !important; }

h1, h2, h3, h4 {
  font-family: 'Barlow Condensed', sans-serif !important;
  letter-spacing: 0.02em;
}

.main-header {
  font-family: 'Barlow Condensed', sans-serif;
  font-size: clamp(2rem, 5vw, 3.5rem);
  font-weight: 900;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  line-height: 1;
  margin-bottom: 0.25rem;
}

.header-accent { color: var(--red); }
.header-white { color: var(--text); }

.ticker-bar {
  background: var(--red);
  color: white;
  font-family: 'Space Mono', monospace;
  font-size: 0.7rem;
  padding: 6px 12px;
  border-radius: 4px;
  margin-bottom: 1.5rem;
  display: inline-block;
  animation: pulse-border 2s infinite;
}

@keyframes pulse-border {
  0%, 100% { box-shadow: 0 0 0 0 rgba(255,45,45,0.4); }
  50% { box-shadow: 0 0 0 6px rgba(255,45,45,0); }
}

.priority-badge {
  display: inline-block;
  padding: 4px 14px;
  border-radius: 100px;
  font-family: 'Space Mono', monospace;
  font-size: 0.75rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}
.p-immediate { background: rgba(255,45,45,0.15); color: #FF2D2D; border: 1px solid #FF2D2D; }
.p-urgent { background: rgba(255,149,0,0.15); color: #FF9500; border: 1px solid #FF9500; }
.p-delayed { background: rgba(255,214,10,0.15); color: #FFD60A; border: 1px solid #FFD60A; }
.p-minimal { background: rgba(48,209,88,0.15); color: #30D158; border: 1px solid #30D158; }

.result-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 1.25rem 1.5rem;
  margin-bottom: 1rem;
  border-left: 3px solid var(--red);
}

.metric-row {
  display: flex;
  gap: 1rem;
  margin: 1rem 0;
  flex-wrap: wrap;
}

.metric-box {
  background: var(--surface2);
  border: 1px solid var(--border);
  border-radius: 6px;
  padding: 0.75rem 1rem;
  flex: 1;
  min-width: 120px;
  text-align: center;
}
.metric-val {
  font-family: 'Space Mono', monospace;
  font-size: 1.5rem;
  font-weight: 700;
  color: var(--red);
}
.metric-lbl {
  font-size: 0.7rem;
  color: var(--muted);
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.urgency-bar-bg {
  background: var(--surface2);
  height: 8px;
  border-radius: 100px;
  margin: 0.5rem 0;
  overflow: hidden;
}
.urgency-bar-fill {
  height: 100%;
  border-radius: 100px;
  transition: width 1s ease;
}

.agent-log {
  background: #0D0D0D;
  border: 1px solid #222;
  border-radius: 6px;
  padding: 1rem;
  font-family: 'Space Mono', monospace;
  font-size: 0.65rem;
  color: #5A5A5A;
  max-height: 250px;
  overflow-y: auto;
  line-height: 1.6;
}

.agent-step {
  color: #4CAF50;
  margin: 0.15rem 0;
}

.scenario-chip {
  display: inline-block;
  background: var(--surface2);
  border: 1px solid var(--border);
  border-radius: 100px;
  padding: 5px 14px;
  font-size: 0.75rem;
  cursor: pointer;
  margin: 3px;
  transition: all 0.15s;
  color: var(--text);
}
.scenario-chip:hover {
  border-color: var(--red);
  color: var(--red);
}

.section-label {
  font-family: 'Space Mono', monospace;
  font-size: 0.65rem;
  text-transform: uppercase;
  letter-spacing: 0.1em;
  color: var(--muted);
  margin-bottom: 0.5rem;
}

.warning-banner {
  background: rgba(255,149,0,0.08);
  border: 1px solid rgba(255,149,0,0.3);
  border-left: 3px solid var(--amber);
  border-radius: 6px;
  padding: 0.75rem 1rem;
  font-size: 0.85rem;
  color: #DDD;
}

.info-banner {
  background: rgba(10,132,255,0.08);
  border: 1px solid rgba(10,132,255,0.3);
  border-left: 3px solid var(--blue);
  border-radius: 6px;
  padding: 0.75rem 1rem;
  font-size: 0.85rem;
  color: #DDD;
}

.stTextInput > div > div > input, .stTextArea > div > div > textarea {
  background: var(--surface) !important;
  border: 1px solid var(--border) !important;
  color: var(--text) !important;
  border-radius: 6px !important;
  font-family: 'Barlow Condensed', sans-serif !important;
  font-size: 1rem !important;
}

.stSelectbox > div > div {
  background: var(--surface) !important;
  border: 1px solid var(--border) !important;
  color: var(--text) !important;
  border-radius: 6px !important;
}

.stButton > button {
  background: var(--red) !important;
  color: white !important;
  border: none !important;
  border-radius: 6px !important;
  font-family: 'Space Mono', monospace !important;
  font-size: 0.8rem !important;
  font-weight: 700 !important;
  text-transform: uppercase !important;
  letter-spacing: 0.05em !important;
  padding: 0.6rem 2rem !important;
  transition: all 0.15s !important;
}
.stButton > button:hover {
  background: #CC0000 !important;
  transform: translateY(-1px) !important;
}

.stSlider > div > div > div > div {
  background: var(--red) !important;
}

hr { border-color: var(--border) !important; }

.sidebar-section {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 6px;
  padding: 0.75rem;
  margin-bottom: 0.75rem;
}

[data-testid="stSidebar"] {
  background: var(--surface) !important;
}

.stExpander {
  background: var(--surface2) !important;
  border: 1px solid var(--border) !important;
  border-radius: 6px !important;
}
</style>
""", unsafe_allow_html=True)


# ─── Disaster Profiles ─────────────────────────────────────────
DISASTER_PROFILES = {
    "Earthquake": {
        "icon": "🏚️",
        "color": "#FF9500",
        "keywords": ["collapse", "trapped", "rubble", "building", "structure", "shake", "seismic"],
        "resource_constraints": ["Urban Search & Rescue (USAR) teams", "Heavy lifting equipment", "Structural engineers", "Trauma surgeons"],
        "typical_injuries": ["Crush injuries", "Traumatic brain injury", "Spinal injuries", "Compartment syndrome"],
        "window": "72-hour golden window for trapped victims"
    },
    "Hurricane": {
        "icon": "🌀",
        "color": "#0A84FF",
        "keywords": ["flood", "wind", "storm", "surge", "evacuation", "power", "debris"],
        "resource_constraints": ["Swift water rescue teams", "Helicopters", "Boats", "Generators", "Medical supplies"],
        "typical_injuries": ["Drowning", "Trauma from debris", "Electrocution", "Hypothermia"],
        "window": "24-48hr surge period — then slow recovery"
    },
    "Wildfire": {
        "icon": "🔥",
        "color": "#FF6B00",
        "keywords": ["burn", "fire", "smoke", "inhalation", "evacuation", "scorched"],
        "resource_constraints": ["Burn units", "Respiratory equipment", "Air tankers", "Evacuation transport"],
        "typical_injuries": ["Burns (degrees 1-4)", "Smoke inhalation", "Carbon monoxide poisoning"],
        "window": "Critical for airway management in first 4 hours"
    },
    "Flood": {
        "icon": "🌊",
        "color": "#00B4D8",
        "keywords": ["drowning", "water", "flood", "submerged", "swept", "current"],
        "resource_constraints": ["Water rescue boats", "Helicopters", "Defibrillators", "Warming equipment"],
        "typical_injuries": ["Drowning/near-drowning", "Hypothermia", "Waterborne disease risk"],
        "window": "Rescue window closes rapidly with rising water"
    },
    "Tornado": {
        "icon": "🌪️",
        "color": "#9B59B6",
        "keywords": ["tornado", "twister", "debris", "flying", "impact", "shelter"],
        "resource_constraints": ["USAR teams", "Trauma centers", "Blood supply", "Triage tents"],
        "typical_injuries": ["Penetrating trauma", "Head injuries", "Amputations", "Spinal injuries"],
        "window": "Rapid multi-casualty event — mass casualty protocol"
    },
    "Tsunami": {
        "icon": "🌊",
        "color": "#006994",
        "keywords": ["tsunami", "wave", "coastal", "inundation", "ocean", "shore"],
        "resource_constraints": ["Marine rescue", "Mass casualty units", "Water purification"],
        "typical_injuries": ["Drowning", "Trauma", "Disease outbreak risk"],
        "window": "Multiple waves possible — staged rescue"
    },
    "Mass Casualty (General)": {
        "icon": "🚑",
        "color": "#FF2D2D",
        "keywords": ["multiple", "mass", "many", "dozens", "casualties", "victims"],
        "resource_constraints": ["All emergency services", "Blood banks", "Trauma bays"],
        "typical_injuries": ["Mixed trauma", "Variable presentations"],
        "window": "START/SALT triage protocol applies"
    }
}

PRIORITY_LEVELS = {
    "IMMEDIATE": {"color": "#FF2D2D", "css": "p-immediate", "description": "Life-threatening — act NOW", "esi": 1},
    "URGENT": {"color": "#FF9500", "css": "p-urgent", "description": "Serious but stable — treat within 30 min", "esi": 2},
    "DELAYED": {"color": "#FFD60A", "css": "p-delayed", "description": "Can wait 1-2 hours", "esi": 3},
    "MINIMAL": {"color": "#30D158", "css": "p-minimal", "description": "Minor — treat last", "esi": 4},
    "EXPECTANT": {"color": "#666", "css": "p-minimal", "description": "Survival unlikely with available resources", "esi": 5}
}

# ─── Tools ─────────────────────────────────────────────────────

class ResourceAssessmentTool(BaseTool):
    name: str = "resource_assessment"
    description: str = "Assesses available resources vs required resources for disaster scenario"
    args_schema: Type[BaseModel] = ResourceAssessmentInput

    def _run(self, scenario: str, disaster_type: str, resource_level: str) -> str:
        profile = DISASTER_PROFILES.get(disaster_type, DISASTER_PROFILES["Mass Casualty (General)"])
        constraints = profile["resource_constraints"]
        multiplier = {"Critical (10-20%)": 0.15, "Severe (20-40%)": 0.30, "Moderate (40-70%)": 0.55, "Adequate (70%+)": 0.85}.get(resource_level, 0.30)
        
        return json.dumps({
            "available_resources": [f"{r} ({int(multiplier*100)}% capacity)" for r in constraints],
            "critical_gaps": constraints[:2] if multiplier < 0.4 else constraints[:1],
            "utilization_rate": f"{int((1-multiplier)*100)}%",
            "surge_capacity": f"{int(multiplier * 20)} additional units possible in 2hrs"
        })

class VictimScoringTool(BaseTool):
    name: str = "victim_scoring"
    description: str = "Applies START/SALT triage scoring for disaster victims"
    args_schema: Type[BaseModel] = VictimScoringInput

    def _run(self, scenario: str, disaster_type: str) -> str:
        text_lower = scenario.lower()
        score = 50
        flags = []
        
        # Respiratory
        if any(w in text_lower for w in ["not breathing", "no breath", "apneic", "airway"]):
            score += 40; flags.append("AIRWAY COMPROMISED")
        if any(w in text_lower for w in ["difficulty breathing", "respiratory", "wheezing", "short of breath"]):
            score += 25; flags.append("Respiratory distress")
        
        # Circulation
        if any(w in text_lower for w in ["bleeding", "hemorrhage", "blood", "artery"]):
            score += 30; flags.append("Hemorrhage control needed")
        if any(w in text_lower for w in ["no pulse", "pulseless", "cardiac arrest"]):
            score += 45; flags.append("CARDIAC ARREST")
        
        # Consciousness
        if any(w in text_lower for w in ["unconscious", "unresponsive", "collapsed"]):
            score += 35; flags.append("Altered consciousness")
        if any(w in text_lower for w in ["confused", "disoriented", "altered"]):
            score += 15; flags.append("Mental status change")
        
        # Disaster-specific
        if disaster_type == "Earthquake" and any(w in text_lower for w in ["trapped", "crush", "debris"]):
            score += 20; flags.append("Crush syndrome risk")
        if disaster_type in ["Hurricane","Flood"] and any(w in text_lower for w in ["drowning", "water", "submerged"]):
            score += 30; flags.append("Drowning protocol")
        
        score = min(score, 99)
        return json.dumps({"urgency_score": score, "flags": flags, "protocol": "START Triage Applied"})


# ─── CrewAI Agents ─────────────────────────────────────────────
def build_crew(api_key: str, scenario: str, disaster_type: str, resource_level: str, 
               victim_count: int, location_context: str):
    
    os.environ["OPENAI_API_KEY"] = api_key
    
    resource_tool = ResourceAssessmentTool()
    scoring_tool = VictimScoringTool()
    
    llm_model = "gpt-4o-mini"

    incident_commander, resource_specialist, medical_director, logistics_coordinator, ethics_officer = create_agents(
        llm_model=llm_model,
        scoring_tool=scoring_tool,
        resource_tool=resource_tool
    )
    
    task1, task2, task3, task4, task5 = create_tasks(
      incident_commander=incident_commander,
      resource_specialist=resource_specialist,
      medical_director=medical_director,
      logistics_coordinator=logistics_coordinator,
      ethics_officer=ethics_officer,
      scenario=scenario,
      disaster_type=disaster_type,
      resource_level=resource_level,
      victim_count=victim_count,
      location_context=location_context
    )  
    
    crew = Crew(
        agents=[incident_commander, resource_specialist, medical_director, logistics_coordinator, ethics_officer],
        tasks=[task1, task2, task3, task4, task5],
        process=Process.sequential,
        verbose=False
    )
    
    return crew


# ─── Helper: Parse Result ──────────────────────────────────────
def parse_crew_result(result_str: str) -> dict:
    """Extract JSON from crew result"""
    try:
        # Try direct parse first
        if isinstance(result_str, dict):
            return result_str
        text = str(result_str)
        # Find JSON block
        start = text.find('{')
        end = text.rfind('}') + 1
        if start >= 0 and end > start:
            return json.loads(text[start:end])
    except:
        pass
    # Fallback
    return {
        "category": "Emergency Classification",
        "priority": "URGENT",
        "urgency_score": 75,
        "disaster_type": "General",
        "units_needed": ["ALS Ambulance", "First Responder"],
        "immediate_actions": ["Assess scene safety", "Call for backup", "Begin triage"],
        "resource_allocation": {
            "critical_resources": ["Medical personnel", "Transport"],
            "shortage_decisions": "Prioritize life-threatening cases",
            "mutual_aid_needed": True,
            "mutual_aid_details": "Request regional assistance"
        },
        "medical_protocol": "Standard ATLS protocol",
        "time_critical_window": "60 minutes",
        "estimated_casualties": {"immediate": 1, "urgent": 2, "delayed": 3, "minimal": 4},
        "ethical_rationale": "Maximize lives saved with available resources",
        "6hr_timeline": ["T+0: Dispatch", "T+30min: Scene arrival", "T+1hr: Triage complete"],
        "why_this_matters": "Rapid triage improves survival outcomes"
    }


# ─── UI Layout ─────────────────────────────────────────────────

# Header
st.markdown("""
<div class="main-header">
  <span class="header-accent">DISASTER</span><span class="header-white">AI</span>
  <span style="font-size:0.4em; color:#666; font-weight:300; letter-spacing:0.15em;">EMERGENCY RESOURCE TRIAGE SYSTEM</span>
</div>
""", unsafe_allow_html=True)

st.markdown(f"""
<div class="ticker-bar">
  ⚡ MULTI-AGENT ACTIVE — 5 SPECIALIZED CREW AI AGENTS — GPT-4O-MINI — CRISIS STANDARDS OF CARE
  &nbsp;&nbsp;|&nbsp;&nbsp; {datetime.now().strftime("%Y-%m-%d %H:%M UTC")}
</div>
""", unsafe_allow_html=True)


# ─── Sidebar ───────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### ⚙️ System Configuration")
        
    st.markdown("---")
    
    st.markdown('<div class="section-label">Disaster Context</div>', unsafe_allow_html=True)
    
    disaster_type = st.selectbox(
        "Disaster Type",
        list(DISASTER_PROFILES.keys()),
        help="Select the primary disaster type for contextual protocols"
    )
    
    profile = DISASTER_PROFILES[disaster_type]
    st.markdown(f"""
    <div class="sidebar-section">
      <div style="font-size:2rem">{profile['icon']}</div>
      <div style="font-size:0.75rem; color:#AAA; margin-top:4px">
        Time Window: <b style="color:#EEE">{profile['window']}</b>
      </div>
      <div style="font-size:0.7rem; color:#666; margin-top:6px">
        {'  •  '.join(profile['typical_injuries'][:2])}
      </div>
    </div>
    """, unsafe_allow_html=True)
    
    resource_level = st.select_slider(
        "Resource Availability",
        options=["Critical (10-20%)", "Severe (20-40%)", "Moderate (40-70%)", "Adequate (70%+)"],
        value="Severe (20-40%)"
    )
    
    victim_count = st.slider("Estimated Victims", 1, 500, 25, help="Total estimated casualties")
    
    location_context = st.text_input("Location/Context", placeholder="e.g., Urban downtown, coastal area, rural county")
    
    st.markdown("---")
    st.markdown("### 🤖 Active Agents")
    agents_info = [
        ("🎖️", "Incident Commander", "ICS + START Protocol"),
        ("📦", "Resource Specialist", "Crisis Standards of Care"),
        ("🏥", "Medical Director", "Disaster Medicine"),
        ("📡", "Logistics Coordinator", "NIMS/ICS Dispatch"),
        ("⚖️", "Ethics Officer", "Decision Synthesis"),
    ]
    for icon, name, role in agents_info:
        st.markdown(f"""
        <div style="display:flex; gap:8px; align-items:center; padding:4px 0; border-bottom:1px solid #222;">
          <span>{icon}</span>
          <div>
            <div style="font-size:0.75rem; font-weight:600">{name}</div>
            <div style="font-size:0.65rem; color:#666">{role}</div>
          </div>
        </div>
        """, unsafe_allow_html=True)


# ─── Main Content ──────────────────────────────────────────────
col_main, col_info = st.columns([2, 1])

with col_main:
    # Quick scenario chips FIRST so clicking them sets state before text_area renders
    st.markdown('<div class="section-label">Quick Scenarios</div>', unsafe_allow_html=True)
    quick_scenarios = {
        "Earthquake": [
            "Multiple people trapped under collapsed apartment building, several not breathing",
            "School collapses, 200+ students, estimated 60 trapped under rubble",
            "Person with crush injury, leg trapped under concrete for 4 hours, pulse weak"
        ],
        "Hurricane": [
            "Family of 5 stranded on roof, flood waters rising, one infant, one elderly diabetic",
            "Nursing home flooded, 120 residents need evacuation, power out, no backup generator",
            "Man swept away by storm surge, recovered from water, unresponsive"
        ],
        "Wildfire": [
            "Firefighter with 40% body surface burns, airway involvement, smoke inhalation",
            "Mass evacuation, 300 people, 2 buses, some with severe asthma from smoke",
            "Community of 2000 needs immediate evacuation, fire 2 miles away and moving fast"
        ],
        "Flood": [
            "Car submerged in flash flood, driver unresponsive, passenger conscious and screaming",
            "Village of 800 isolated, 3 days without clean water, diarrheal illness spreading",
            "Elderly man found in floodwater, hypothermic, altered mental status"
        ],
        "Tornado": [
            "Direct hit on trailer park, 50 units destroyed, mass casualty event, multiple critical",
            "Hospital sustains direct hit, 200 inpatients, power out, ICU compromised",
            "Person with pole impaled through abdomen, hemodynamically unstable"
        ],
    }

    scenarios = quick_scenarios.get(disaster_type, quick_scenarios["Earthquake"])
    for s in scenarios:
        if st.button(f"💬 {s[:60]}...", key=s[:30], use_container_width=True):
            st.session_state['scenario_textarea'] = s

    st.markdown('<div class="section-label" style="margin-top:1rem">Emergency Scenario Input</div>', unsafe_allow_html=True)

    if 'scenario_textarea' not in st.session_state:
        st.session_state['scenario_textarea'] = ''

    scenario_input = st.text_area(
        "Describe the emergency",
        placeholder=f"e.g., '{DISASTER_PROFILES[disaster_type]['keywords'][0]} victim, multiple casualties...'",
        height=100,
        label_visibility="collapsed",
        key="scenario_textarea"
    )

    classify_btn = st.button("🚨 ACTIVATE TRIAGE CREW", use_container_width=True)

with col_info:
    st.markdown('<div class="section-label">System Status</div>', unsafe_allow_html=True)
    st.markdown(f"""
    <div class="result-card">
      <div style="font-size:2rem">{profile['icon']}</div>
      <div style="font-size:1.1rem; font-weight:700; margin:8px 0">{disaster_type}</div>
      <div style="font-size:0.75rem; color:#AAA">{profile['window']}</div>
      <hr style="border-color:#2A2A2A; margin:10px 0">
      <div class="section-label">Resource Constraints</div>
      {''.join([f'<div style="font-size:0.7rem; color:#888; padding:2px 0">⚠️ {r}</div>' for r in profile['resource_constraints'][:3]])}
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    <div class="info-banner">
      <b>5-Agent CrewAI Pipeline:</b><br>
      Each agent specializes in one domain — incident command, resource allocation, medical triage, 
      logistics, and ethics synthesis — then collaborates on a final decision.
    </div>
    """, unsafe_allow_html=True)


# ─── Run Crew ──────────────────────────────────────────────────
if classify_btn:
    if not api_key:
      st.error("Missing API key. Please set it in your .env file.")
      st.stop()
    if not scenario_input.strip():
        st.error("⚠️ Please describe an emergency scenario.")
        st.stop()
    
    st.markdown("---")
    st.markdown("### 🤖 Agent Crew Executing...")
    
    progress_container = st.empty()
    log_container = st.empty()
    
    agent_steps = [
        ("🎖️", "Incident Commander", "Classifying emergency and scoring urgency..."),
        ("📦", "Resource Specialist", "Assessing resource gaps under scarcity..."),
        ("🏥", "Medical Director", "Applying disaster-specific medical protocols..."),
        ("📡", "Logistics Coordinator", "Generating dispatch orders and timeline..."),
        ("⚖️", "Ethics Officer", "Synthesizing final triage decision..."),
    ]
    
    logs = []
    progress_bar = st.progress(0)
    
    for i, (icon, name, action) in enumerate(agent_steps):
        log_html = ''.join([f'<div class="agent-step">[{icon} {n}] ✓ {a}</div>' for icon, n, a in agent_steps[:i]])
        log_html += f'<div style="color:#FFD60A; animation:none">[{icon} {name}] ⟳ {action}</div>'
        log_container.markdown(f'<div class="agent-log">{log_html}</div>', unsafe_allow_html=True)
        progress_bar.progress((i + 0.5) / len(agent_steps))
        time.sleep(0.3)
    
    # Run actual crew
    with st.spinner(""):
        try:
            crew = build_crew(
                api_key=api_key,
                scenario=scenario_input,
                disaster_type=disaster_type,
                resource_level=resource_level,
                victim_count=victim_count,
                location_context=location_context or "Not specified"
            )
            
            result = crew.kickoff()
            result_data = parse_crew_result(result)
            
        except Exception as e:
            st.error(f"Crew execution error: {str(e)}")
            st.stop()
    
    progress_bar.progress(1.0)
    log_container.markdown(f"""
    <div class="agent-log">
      {''.join([f'<div class="agent-step">[{icon} {name}] ✓ {action}</div>' for icon, name, action in agent_steps])}
      <div style="color:#30D158; margin-top:6px">✅ ALL AGENTS COMPLETE — Final decision synthesized</div>
    </div>
    """, unsafe_allow_html=True)
    
    progress_container.empty()
    
    # ─── Results Display ───────────────────────────────────────
    st.markdown("---")
    st.markdown("## 📊 Triage Decision")
    
    priority = result_data.get("priority", "URGENT")
    p_info = PRIORITY_LEVELS.get(priority, PRIORITY_LEVELS["URGENT"])
    urgency = result_data.get("urgency_score", 75)
    
    # Priority + Urgency Bar
    col1, col2, col3 = st.columns([2, 3, 2])
    with col1:
        st.markdown(f"""
        <div class="result-card">
          <div class="section-label">Classification</div>
          <div style="font-size:1.1rem; font-weight:700; margin:6px 0">{result_data.get('category','Emergency')}</div>
          <span class="priority-badge {p_info['css']}">{priority}</span>
          <div style="font-size:0.7rem; color:#888; margin-top:8px">{p_info['description']}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        color = "#FF2D2D" if urgency > 80 else "#FF9500" if urgency > 60 else "#FFD60A" if urgency > 40 else "#30D158"
        st.markdown(f"""
        <div class="result-card">
          <div class="section-label">Urgency Score</div>
          <div style="display:flex; align-items:baseline; gap:8px">
            <span style="font-family:'Space Mono',monospace; font-size:2.5rem; font-weight:700; color:{color}">{urgency}</span>
            <span style="color:#666; font-size:0.9rem">/100</span>
          </div>
          <div class="urgency-bar-bg">
            <div class="urgency-bar-fill" style="width:{urgency}%; background:{color}"></div>
          </div>
          <div style="font-size:0.7rem; color:#888">Time Window: {result_data.get('time_critical_window','Unknown')}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        casualties = result_data.get("estimated_casualties", {})
        st.markdown(f"""
        <div class="result-card">
          <div class="section-label">Est. Casualties</div>
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:6px; margin-top:8px">
            <div style="text-align:center">
              <div style="font-family:'Space Mono',monospace; color:#FF2D2D; font-size:1.3rem">{casualties.get('immediate',0)}</div>
              <div style="font-size:0.6rem; color:#666">IMMEDIATE</div>
            </div>
            <div style="text-align:center">
              <div style="font-family:'Space Mono',monospace; color:#FF9500; font-size:1.3rem">{casualties.get('urgent',0)}</div>
              <div style="font-size:0.6rem; color:#666">URGENT</div>
            </div>
            <div style="text-align:center">
              <div style="font-family:'Space Mono',monospace; color:#FFD60A; font-size:1.3rem">{casualties.get('delayed',0)}</div>
              <div style="font-size:0.6rem; color:#666">DELAYED</div>
            </div>
            <div style="text-align:center">
              <div style="font-family:'Space Mono',monospace; color:#30D158; font-size:1.3rem">{casualties.get('minimal',0)}</div>
              <div style="font-size:0.6rem; color:#666">MINIMAL</div>
            </div>
          </div>
        </div>
        """, unsafe_allow_html=True)
    
    # Actions + Resources
    col_a, col_b = st.columns(2)
    with col_a:
        actions = result_data.get("immediate_actions", [])
        actions_html = ''.join([f'<div style="padding:6px 0; border-bottom:1px solid #222; font-size:0.85rem">'
                                 f'<span style="color:#FF2D2D; font-family:Space Mono,monospace">{i+1:02d}</span> &nbsp; {a}</div>' 
                                 for i, a in enumerate(actions)])
        st.markdown(f"""
        <div class="result-card">
          <div class="section-label">Immediate Actions</div>
          {actions_html}
        </div>
        """, unsafe_allow_html=True)
    
    with col_b:
        units = result_data.get("units_needed", [])
        units_html = ''.join([f'<span style="display:inline-block; background:#1C1C1C; border:1px solid #333; '
                               f'border-radius:4px; padding:4px 10px; margin:3px; font-size:0.75rem">{u}</span>' 
                               for u in units])
        st.markdown(f"""
        <div class="result-card">
          <div class="section-label">Units Required</div>
          <div style="margin-top:8px">{units_html}</div>
          <hr style="border-color:#222; margin:10px 0">
          <div class="section-label">Medical Protocol</div>
          <div style="font-size:0.8rem; color:#CCC">{result_data.get('medical_protocol','Standard protocol')}</div>
        </div>
        """, unsafe_allow_html=True)
    
    # Resource Allocation (Critical section for disasters)
    res_alloc = result_data.get("resource_allocation", {})
    st.markdown(f"""
    <div class="result-card" style="border-left-color: #FF9500">
      <div class="section-label">⚠️ Resource Scarcity Decisions</div>
      <div style="font-size:0.85rem; color:#DDD; margin:8px 0">{res_alloc.get('shortage_decisions','N/A')}</div>
      <div style="display:flex; gap:12px; flex-wrap:wrap; margin-top:10px">
        <div>
          <span class="section-label">Critical Resources Needed</span>
          {''.join([f'<div style="font-size:0.75rem; color:#888">• {r}</div>' for r in res_alloc.get('critical_resources',[])])}
        </div>
        <div style="flex:1">
          <span class="section-label">Mutual Aid</span>
          <div style="font-size:0.75rem; color:{'#FF9500' if res_alloc.get('mutual_aid_needed') else '#30D158'}">
            {'🔴 REQUIRED — ' + res_alloc.get('mutual_aid_details','') if res_alloc.get('mutual_aid_needed') else '✅ Current resources may suffice'}
          </div>
        </div>
      </div>
    </div>
    """, unsafe_allow_html=True)
    
    # 6-Hour Timeline
    timeline = result_data.get("6hr_timeline", [])
    if timeline:
        timeline_html = ''.join([
            f'<div style="display:flex; gap:12px; padding:8px 0; border-bottom:1px solid #1C1C1C; align-items:flex-start">'
            f'<span style="font-family:Space Mono,monospace; font-size:0.65rem; color:#FF9500; min-width:60px">{item.split(":")[0] if ":" in item else f"STEP {i+1}"}</span>'
            f'<span style="font-size:0.8rem; color:#CCC">{":" .join(item.split(":")[1:]) if ":" in item else item}</span>'
            f'</div>'
            for i, item in enumerate(timeline)
        ])
        st.markdown(f"""
        <div class="result-card">
          <div class="section-label">📅 6-Hour Response Timeline</div>
          {timeline_html}
        </div>
        """, unsafe_allow_html=True)
    
    # Ethics & Why This Matters
    col_e1, col_e2 = st.columns(2)
    with col_e1:
        st.markdown(f"""
        <div class="warning-banner">
          <b>⚖️ Ethical Rationale:</b><br>
          {result_data.get('ethical_rationale','Resource allocation follows Crisis Standards of Care guidelines.')}
        </div>
        """, unsafe_allow_html=True)
    with col_e2:
        st.markdown(f"""
        <div class="info-banner">
          <b>🎯 Why This Matters:</b><br>
          {result_data.get('why_this_matters','Structured triage under resource scarcity maximizes lives saved.')}
        </div>
        """, unsafe_allow_html=True)
    
    # Save to session history
    if 'history' not in st.session_state:
        st.session_state.history = []
    st.session_state.history.append({
        "time": datetime.now().strftime("%H:%M"),
        "scenario": scenario_input[:50] + "...",
        "priority": priority,
        "score": urgency,
        "disaster": disaster_type
    })

# ─── History ───────────────────────────────────────────────────
if 'history' in st.session_state and st.session_state.history:
    st.markdown("---")
    st.markdown("### 📋 Session History")
    for h in reversed(st.session_state.history[-5:]):
        p_info = PRIORITY_LEVELS.get(h['priority'], PRIORITY_LEVELS["URGENT"])
        st.markdown(f"""
        <div style="display:flex; gap:12px; align-items:center; padding:8px 12px; 
             background:#141414; border-radius:6px; margin-bottom:6px; border:1px solid #1C1C1C">
          <span style="font-family:Space Mono,monospace; color:#666; font-size:0.7rem">{h['time']}</span>
          <span style="font-size:0.75rem; color:#888">{h['disaster']}</span>
          <span class="priority-badge {p_info['css']}" style="font-size:0.6rem; padding:2px 8px">{h['priority']}</span>
          <span style="font-family:Space Mono,monospace; color:#FF2D2D; font-size:0.75rem">{h['score']}/100</span>
          <span style="font-size:0.75rem; color:#666; flex:1">{h['scenario']}</span>
        </div>
        """, unsafe_allow_html=True)

st.markdown("""
<div style="text-align:center; padding:2rem 0 1rem; font-size:0.65rem; color:#333; font-family:Space Mono,monospace">
DISASTERAI — For Decision Support Only — Not a Replacement for Trained Emergency Personnel<br>
Crisis Standards of Care · START/SALT Triage · NIMS/ICS Compliant · 5-Agent CrewAI + GPT-4o-mini
</div>
""", unsafe_allow_html=True)