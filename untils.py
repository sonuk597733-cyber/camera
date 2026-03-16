# untils.py
import re

# --------------------------
# Parse text from OCR or file input
# --------------------------
def parse_text(text):
    """
    Extract medical fields from OCR text.
    Returns dictionary with keys:
    age, bp, cholesterol, hdl, ldl, triglycerides, pulse, smoking, diabetes, family_history
    """
    details = {
        "age": None,
        "bp": None,
        "cholesterol": None,
        "hdl": None,
        "ldl": None,
        "triglycerides": None,
        "pulse": None,
        "smoking": False,
        "diabetes": False,
        "family_history": False
    }

    # Convert text to lowercase for consistency
    text = text.lower()

    # --------------------------
    # Numeric patterns
    # --------------------------
    try:
        age_match = re.search(r'age[:\s]*([0-9]{1,3})', text)
        if age_match: details["age"] = int(age_match.group(1))
    except: pass

    try:
        bp_match = re.search(r'(bp|blood pressure)[:\s]*([0-9]{2,3})', text)
        if bp_match: details["bp"] = int(bp_match.group(2))
    except: pass

    try:
        chol_match = re.search(r'(cholesterol|total cholesterol)[:\s]*([0-9]{2,3})', text)
        if chol_match: details["cholesterol"] = int(chol_match.group(2))
    except: pass

    try:
        hdl_match = re.search(r'hdl[:\s]*([0-9]{2,3})', text)
        if hdl_match: details["hdl"] = int(hdl_match.group(1))
    except: pass

    try:
        ldl_match = re.search(r'ldl[:\s]*([0-9]{2,3})', text)
        if ldl_match: details["ldl"] = int(ldl_match.group(1))
    except: pass

    try:
        tri_match = re.search(r'(triglycerides|tri)[:\s]*([0-9]{2,3})', text)
        if tri_match: details["triglycerides"] = int(tri_match.group(2))
    except: pass

    try:
        pulse_match = re.search(r'(pulse|heart rate)[:\s]*([0-9]{2,3})', text)
        if pulse_match: details["pulse"] = int(pulse_match.group(2))
    except: pass

    # --------------------------
    # Boolean patterns
    # --------------------------
    if "smoking" in text: details["smoking"] = True
    if "diabetes" in text: details["diabetes"] = True
    if "family history" in text: details["family_history"] = True

    return details

# --------------------------
# Risk calculation
# --------------------------
def calculate_risk(details):
    """
    Calculate risk percent, category, and details detected %
    based on realistic doctor thresholds
    """
    fields = ["age","bp","cholesterol","hdl","ldl","triglycerides","pulse","smoking","diabetes","family_history"]
    detected = 0
    risk_count = 0

    # Check each field
    for f in fields:
        val = details.get(f)
        if val is not None and val is not False:
            detected += 1
            # Doctor-level thresholds
            if f == "age":
                if val < 45: pass
                elif val <= 60: risk_count += 1
                else: risk_count += 2
            elif f == "bp":
                if val < 120: pass
                elif val < 140: risk_count += 1
                else: risk_count += 2
            elif f == "cholesterol":
                if val < 200: pass
                elif val < 240: risk_count += 1
                else: risk_count += 2
            elif f == "hdl":
                if val >= 60: pass
                elif val >= 40: risk_count += 1
                else: risk_count += 2
            elif f == "ldl":
                if val < 100: pass
                elif val < 160: risk_count += 1
                else: risk_count += 2
            elif f == "triglycerides":
                if val < 150: pass
                elif val < 200: risk_count += 1
                else: risk_count += 2
            elif f == "pulse":
                if 60 <= val <= 100: pass
                elif 50 <= val < 60 or 101 <= val <= 120: risk_count += 1
                else: risk_count += 2
            elif f in ["smoking","diabetes","family_history"]:
                if val: risk_count += 2

    # --------------------------
    # Risk percent calculation
    # --------------------------
    if detected == 0:
        risk_percent = 0
        details_percent = 0
    else:
        # Max possible risk points = detected*2
        max_points = detected*2
        risk_percent = int((risk_count/max_points)*100)
        details_percent = int((detected/len(fields))*100)

    # --------------------------
    # Risk category
    # --------------------------
    if risk_percent < 20: category = "Low"
    elif risk_percent < 50: category = "Medium"
    else: category = "High"

    return risk_percent, category, details_percent
