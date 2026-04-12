import os
import json
from groq import Groq
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env"))
api_key = os.getenv("GROQ_API_KEY")

# who handles what on campus
routing = {
    "Bathroom & Hygiene": {
        "department": "Maintenance",
        "executive": "Hostel Warden"
    },
    "Anti-Ragging & Safety": {
        "department": "Security",
        "executive": "Chief Proctor"
    },
    "Mess & Food Quality": {
        "department": "Food Services",
        "executive": "Mess Manager"
    },
    "Academic Issues": {
        "department": "Registrar",
        "executive": "Dean Academics"
    },
    "Infrastructure & Maintenance": {
        "department": "Facilities",
        "executive": "Estate Officer"
    },
    "Student Welfare": {
        "department": "Student Affairs",
        "executive": "Dean Student Welfare"
    },
    "Hostel & Accommodation": {
        "department": "Hostel Administration",
        "executive": "Chief Warden"
    },
    "Library & Resources": {
        "department": "Library",
        "executive": "Chief Librarian"
    },
    "IT & Internet": {
        "department": "IT Department",
        "executive": "IT Manager"
    },
    "Health & Medical": {
        "department": "Medical Center",
        "executive": "Chief Medical Officer"
    },
    "Fee & Finance": {
        "department": "Finance Office",
        "executive": "Finance Officer"
    },
    "Sports & Recreation": {
        "department": "Sports Department",
        "executive": "Sports Director"
    },
    "Transportation": {
        "department": "Transport Office",
        "executive": "Transport Manager"
    },
    "Campus Events & Clubs": {
        "department": "Student Activities",
        "executive": "Student Activities Coordinator"
    },
    "Parking & Vehicles": {
        "department": "Security & Transport",
        "executive": "Campus Security Officer"
    },
    "Environment & Cleanliness": {
        "department": "Housekeeping",
        "executive": "Sanitation Officer"
    },
    "Discrimination & Harassment": {
        "department": "IQAC / ICC",
        "executive": "Internal Complaints Committee Chair"
    },
    "Exam & Evaluation Grievance": {
        "department": "Examination Cell",
        "executive": "Controller of Examinations"
    },
    "Placement & Career Services": {
        "department": "Training & Placement",
        "executive": "Placement Officer"
    },
    "Other": {
        "department": "Administration",
        "executive": "Student Welfare Officer"
    }
}


def classify_issue(text):
    if not api_key:
        return keyword_fallback(text)

    try:
        client = Groq(api_key=api_key)

        prompt = f"""
You are an AI assistant for a university complaint management system.
Analyze the student complaint below and classify it into EXACTLY one of these categories:
{list(routing.keys())}

Rules:
1. Return ONLY a valid JSON object — no extra text.
2. Choose the most specific category that fits.
3. Assign a priority: High (urgent/safety), Medium (regular), Low (minor).
4. Provide a confidence score between 0.0 and 1.0.

Complaint: "{text}"

Required JSON:
{{
    "category": "category_name",
    "priority": "High|Medium|Low",
    "confidence": 0.95
}}
        """

        resp = client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model="llama-3.3-70b-versatile",
            response_format={"type": "json_object"}
        )

        result = json.loads(resp.choices[0].message.content)

        if result["category"] in routing:
            result.update(routing[result["category"]])
        else:
            result = keyword_fallback(text)

        return result

    except Exception:
        return keyword_fallback(text)


def check_duplicate(description, category, recent_complaints):
    if not api_key or not recent_complaints:
        return {"is_duplicate": False, "matching_tracking_id": None}

    try:
        client = Groq(api_key=api_key)
        prompt = f"""
You are an AI assistant for a university complaint management system.
A new student complaint has been submitted: "{description}"
Category: "{category}"

Here are recent unresolved complaints in the same category:
{json.dumps(recent_complaints, indent=2)}

Analyze if the new complaint is referring to EXACTLY the SAME SPECIFIC ISSUE (e.g. same location, same specific broken item) as any of the recent complaints.
If yes, return the 'tracking_id' of the matching duplicate complaint.
If no, return null.

Rules:
Return ONLY a valid JSON object.
Required JSON:
{{
    "is_duplicate": true|false,
    "matching_tracking_id": "tracking_id or null"
}}
"""
        resp = client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model="llama-3.3-70b-versatile",
            response_format={"type": "json_object"}
        )
        return json.loads(resp.choices[0].message.content)
    except Exception:
        return {"is_duplicate": False, "matching_tracking_id": None}


def analyze_image(base64_image_data):
    if not api_key:
        return ""
    try:
        client = Groq(api_key=api_key)
        prompt = "Describe the exact problem visible in this image in one concise sentence. Do not add conversational text, just describe the issue."
        
        resp = client.chat.completions.create(
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{base64_image_data}",
                            },
                        },
                    ],
                }
            ],
            model="llama-3.2-11b-vision-preview",
        )
        return resp.choices[0].message.content.strip()
    except Exception as e:
        print("Vision Error:", e)
        return ""


def keyword_fallback(text):
    t = text.lower()

    if any(w in t for w in ["water", "bathroom", "toilet", "hygiene", "leak", "sewage", "drain", "flush"]):
        cat = "Bathroom & Hygiene"
    elif any(w in t for w in ["ragging", "bully", "safety", "security", "threat", "violence", "abuse"]):
        cat = "Anti-Ragging & Safety"
    elif any(w in t for w in ["discriminat", "sexu", "gender", "caste", "racist", "harass", "molest", "icc", "iqac"]):
        cat = "Discrimination & Harassment"
    elif any(w in t for w in ["food", "mess", "canteen", "meal", "menu", "cook", "dining", "taste"]):
        cat = "Mess & Food Quality"
    elif any(w in t for w in ["exam", "revaluation", "answer sheet", "marks correction", "re-exam"]):
        cat = "Exam & Evaluation Grievance"
    elif any(w in t for w in ["class", "result", "marks", "grade", "faculty", "lecture", "attendance", "syllabus", "academic", "semester"]):
        cat = "Academic Issues"
    elif any(w in t for w in ["road", "light", "fan", "ac", "building", "repair", "broken", "electricity", "construction", "ceiling"]):
        cat = "Infrastructure & Maintenance"
    elif any(w in t for w in ["welfare", "mental health", "counseling", "grievance", "helpdesk", "depression", "anxiety"]):
        cat = "Student Welfare"
    elif any(w in t for w in ["hostel", "room", "dormitory", "accommodation", "bed", "allotment", "warden", "curfew"]):
        cat = "Hostel & Accommodation"
    elif any(w in t for w in ["library", "book", "journal", "reading room", "study material", "e-book"]):
        cat = "Library & Resources"
    elif any(w in t for w in ["internet", "wifi", "network", "server", "computer", "lab", "software", "portal", "website", "login"]):
        cat = "IT & Internet"
    elif any(w in t for w in ["health", "sick", "doctor", "medical", "hospital", "ambulance", "medicine", "clinic", "injury", "fever"]):
        cat = "Health & Medical"
    elif any(w in t for w in ["fee", "fine", "scholarship", "refund", "payment", "finance", "dues", "challan", "stipend"]):
        cat = "Fee & Finance"
    elif any(w in t for w in ["sport", "gym", "ground", "playground", "tournament", "recreation", "cricket", "football", "basketball"]):
        cat = "Sports & Recreation"
    elif any(w in t for w in ["bus", "transport", "vehicle", "driver", "route", "shuttle", "pickup", "cab"]):
        cat = "Transportation"
    elif any(w in t for w in ["parking", "bike", "car", "scooter", "two wheeler", "parking lot"]):
        cat = "Parking & Vehicles"
    elif any(w in t for w in ["garbage", "waste", "dust", "litter", "clean", "dirty", "stench", "smell", "mosquito", "pest", "rats"]):
        cat = "Environment & Cleanliness"
    elif any(w in t for w in ["event", "fest", "club", "society", "cultural", "workshop", "seminar", "permission", "nss", "ncc"]):
        cat = "Campus Events & Clubs"
    elif any(w in t for w in ["placement", "internship", "job", "career", "interview", "company", "recruiter", "resume", "offer letter"]):
        cat = "Placement & Career Services"
    else:
        cat = "Other"

    info = routing[cat]
    return {
        "category": cat,
        "department": info["department"],
        "executive": info["executive"],
        "priority": "Medium",
        "confidence": 0.5
    }
