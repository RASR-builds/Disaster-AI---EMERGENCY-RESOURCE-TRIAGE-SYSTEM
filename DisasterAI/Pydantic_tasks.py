from crewai import Task


def create_tasks(
    incident_commander,
    resource_specialist,
    medical_director,
    logistics_coordinator,
    ethics_officer,
    scenario,
    disaster_type,
    resource_level,
    victim_count,
    location_context
):
    task1 = Task(
        description=f"""
        Analyze this emergency scenario and classify it:
        
        SCENARIO: {scenario}
        DISASTER TYPE: {disaster_type}
        ESTIMATED VICTIMS: {victim_count}
        LOCATION CONTEXT: {location_context}
        RESOURCE LEVEL: {resource_level}
        
        Use the victim_scoring tool to assess urgency.
        
        Provide:
        1. Emergency category (specific medical/rescue classification)
        2. Triage priority: IMMEDIATE/URGENT/DELAYED/MINIMAL/EXPECTANT
        3. Urgency score (0-100)
        4. Initial incident command structure needed
        5. Disaster-specific hazards to be aware of
        """,
        agent=incident_commander,
        expected_output="Structured incident classification with priority, urgency score, and command structure"
    )

    task2 = Task(
        description=f"""
        Based on the incident classification, assess resource requirements and allocation:
        
        SCENARIO: {scenario}
        DISASTER TYPE: {disaster_type}
        VICTIM COUNT: {victim_count}
        RESOURCE LEVEL: {resource_level}
        
        Use the resource_assessment tool.
        
        Under resource scarcity (this IS a shortage scenario), apply Crisis Standards of Care:
        1. List required resources vs available resources
        2. Prioritize resource allocation (who gets what limited resources)
        3. Identify mutual aid needed from neighboring jurisdictions
        4. Scarcity decision rationale - what gets cut and why
        5. Estimated time until resource exhaustion at current rate
        """,
        agent=resource_specialist,
        expected_output="Resource allocation plan with scarcity decisions and mutual aid requests",
        context=[task1]
    )

    task3 = Task(
        description=f"""
        Provide medical triage direction for this {disaster_type} scenario:
        
        SCENARIO: {scenario}
        VICTIM COUNT: {victim_count}
        
        Apply disaster-specific medical protocols:
        1. Primary medical interventions (in priority order)
        2. Disaster-specific treatment protocols (e.g., crush syndrome for earthquake, 
           hypothermia for flood, burn protocols for wildfire)
        3. Units/personnel needed: ALS, BLS, USAR, Field Hospital, etc.
        4. Hospital notification requirements (trauma, burn, cardiac)
        5. Time-critical interventions (golden hour considerations)
        6. Expected patient distribution across severity levels
        """,
        agent=medical_director,
        expected_output="Medical triage plan with protocols, unit requirements, and patient distribution",
        context=[task1, task2]
    )

    task4 = Task(
        description=f"""
        Coordinate logistics and communications for this disaster response:
        
        SCENARIO: {scenario}
        DISASTER TYPE: {disaster_type}
        VICTIM COUNT: {victim_count}
        RESOURCE LEVEL: {resource_level}
        LOCATION: {location_context}
        
        Provide:
        1. Dispatch orders (specific units, quantities, locations)
        2. Mutual aid activation (neighboring counties, state, federal)
        3. Hospital notification script (brief, actionable)
        4. Public communication strategy
        5. Staging area and command post recommendations
        6. 6-hour logistics timeline
        """,
        agent=logistics_coordinator,
        expected_output="Logistics coordination plan with dispatch orders and communication strategy",
        context=[task1, task2, task3]
    )

    task5 = Task(
        description=f"""
        Synthesize all agent reports into a FINAL TRIAGE DECISION in JSON format.
        
        CRITICAL: Return ONLY valid JSON matching this exact structure:
        {{
          "category": "string (specific emergency category)",
          "priority": "IMMEDIATE|URGENT|DELAYED|MINIMAL|EXPECTANT",
          "urgency_score": number (0-100),
          "disaster_type": "string",
          "units_needed": ["list of specific units"],
          "immediate_actions": ["action 1", "action 2", "action 3"],
          "resource_allocation": {{
            "critical_resources": ["list"],
            "shortage_decisions": "string explaining hard choices made",
            "mutual_aid_needed": true|false,
            "mutual_aid_details": "string"
          }},
          "medical_protocol": "string describing key medical interventions",
          "time_critical_window": "string (e.g., '72 hours for trapped victims')",
          "estimated_casualties": {{
            "immediate": number,
            "urgent": number, 
            "delayed": number,
            "minimal": number
          }},
          "ethical_rationale": "string explaining resource allocation ethics",
          "6hr_timeline": ["T+0: action", "T+30min: action", "T+1hr: action", "T+2hr: action", "T+4hr: action", "T+6hr: action"],
          "why_this_matters": "string explaining systemic significance"
        }}
        
        Return ONLY the JSON object, no other text.
        """,
        agent=ethics_officer,
        expected_output="Valid JSON triage decision object",
        context=[task1, task2, task3, task4]
    )

    return task1, task2, task3, task4, task5