from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import JSONResponse
import uvicorn
from audio_engine import transcribe_audio
import tempfile
import uuid
import os
import json
from datetime import datetime


from analyzer import analyze_conversation, generate_executive_summary
from policy_engine import (
    load_policies,
    evaluate_policies,
    calculate_risk_from_alerts,
    calculate_priority,
    estimate_resolution_time,
    detect_resolution_status
)

app = FastAPI(title="Configurable Policy-Driven Conversation Intelligence Engine")


@app.get("/")
def health_check():
    return {"status": "API is running"}


# ----------- MAIN ANALYSIS ENDPOINT -----------
@app.post("/analyze")
async def analyze_conversation_api(
    conversation_type: str = Form(...),
    conversation_text: str = Form(None),
    audio_file: UploadFile = File(None),
    client_id: str = Form(...)
):

    # Step 1: Get Conversation Text
    if conversation_type == "text":
        if not conversation_text:
            return JSONResponse(content={"error": "Text required"}, status_code=400)
        text = conversation_text

    elif conversation_type == "audio":
        if not audio_file:
            return JSONResponse(content={"error": "Audio file required"}, status_code=400)

        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            tmp.write(await audio_file.read())
            tmp_path = tmp.name

        text = transcribe_audio(tmp_path)

    else:
        return JSONResponse(content={"error": "Invalid conversation type"}, status_code=400)

    # Step 2: LLM Structured Analysis
    analysis = analyze_conversation(text)

    # Step 3: Load Client Policies
    policies = load_policies(client_id)
    if not policies:
        return JSONResponse(content={"error": "Invalid client_id"}, status_code=400)

    # Step 4: Policy Evaluation
    alerts = evaluate_policies(
        agent_text=analysis.get("agent_statements", ""),
        full_text=text,
        policies=policies
    )

    priority = calculate_priority(analysis, alerts, policies)
    sla_data = estimate_resolution_time(analysis, policies)
    resolution_status = detect_resolution_status(text)

    # Step 5: Risk Scoring
    risk_data = calculate_risk_from_alerts(alerts)

    # Step 6: Executive Summary
    executive_summary = generate_executive_summary(analysis, alerts)

    # Step 7: Final Structured Output
        # Step 7: Final Structured Output
    conversation_id = str(uuid.uuid4())

    final_output = {
        "conversation_id": conversation_id,
        "client_id": client_id,
        "business_domain": policies["business_domain"],
        "conversation_analysis": analysis,
        "policy_violations": alerts,
        "risk_assessment": risk_data,
        "priority_classification": priority,
        "estimated_resolution": sla_data,
        "resolution_status": resolution_status,
        "executive_summary": executive_summary
    }

    # -------- SAVE JSON FILE --------
    output_folder = "outputs"

    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{output_folder}/analysis_{timestamp}.json"

    with open(filename, "w", encoding="utf-8") as f:
        json.dump(final_output, f, indent=4)

    return final_output


if __name__ == "__main__":
    uvicorn.run("main:app", reload=True)