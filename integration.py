"""
WhatsApp → AI Triage → PerfexCRM Integration
Blue + Marina — Demo Version (no live credentials)
"""

import os
import json
import requests
from dataclasses import dataclass
from enum import Enum

# ─── Config (fill in before going live) ───────────────────────────────────────
PERFEX_URL = os.getenv("PERFEX_URL", "https://crm.yourdomain.com")
PERFEX_API_KEY = os.getenv("PERFEX_API_KEY", "YOUR_API_KEY")
OPENCLAW_WEBHOOK = os.getenv("OPENCLAW_WEBHOOK", "http://localhost:3000/webhook")

# ─── Models ───────────────────────────────────────────────────────────────────
class Priority(str, Enum):
    URGENT = "urgent"
    NORMAL = "normal"
    LOW = "low"
    SPAM = "spam"

class Sentiment(str, Enum):
    ANGRY = "angry"
    FRUSTRATED = "frustrated"
    NEUTRAL = "neutral"
    HAPPY = "happy"

@dataclass
class TriageResult:
    priority: Priority
    sentiment: Sentiment
    category: str
    summary: str
    personalized_reply: str

# ─── AI Triage ────────────────────────────────────────────────────────────────
def ai_triage(message: str, sender_name: str = "πελάτης") -> TriageResult:
    """
    Αναλύει το εισερχόμενο μήνυμα και επιστρέφει:
    - priority (urgent/normal/low/spam)
    - sentiment (angry/frustrated/neutral/happy)
    - category (billing/technical/general/complaint)
    - personalized reply
    """
    # Keywords για γρήγορο triage (extendable με AI model)
    urgent_keywords = ["επείγον", "urgent", "κατεπείγον", "τώρα", "αμέσως", "δεν λειτουργεί", "crash", "down"]
    spam_keywords = ["casino", "bitcoin", "κέρδισες", "δωρεάν iPhone"]
    complaint_keywords = ["παράπονο", "αισχρό", "απαράδεκτο", "αγανακτισμένος", "θυμωμένος"]
    billing_keywords = ["τιμολόγιο", "πληρωμή", "invoice", "χρέωση", "payment"]
    technical_keywords = ["σφάλμα", "error", "bug", "δεν ανοίγει", "πρόβλημα", "τεχνικό"]

    import unicodedata
    def strip_accents(s):
        return ''.join(c for c in unicodedata.normalize('NFD', s) if unicodedata.category(c) != 'Mn')

    msg_lower = strip_accents(message.lower())

    # Strip accents from keyword lists too
    urgent_keywords = [strip_accents(k) for k in urgent_keywords]
    spam_keywords = [strip_accents(k) for k in spam_keywords]
    complaint_keywords = [strip_accents(k) for k in complaint_keywords]
    billing_keywords = [strip_accents(k) for k in billing_keywords]
    technical_keywords = [strip_accents(k) for k in technical_keywords]

    # Priority detection
    if any(k in msg_lower for k in spam_keywords):
        priority = Priority.SPAM
    elif any(k in msg_lower for k in urgent_keywords):
        priority = Priority.URGENT
    elif any(k in msg_lower for k in complaint_keywords):
        priority = Priority.URGENT
    else:
        priority = Priority.NORMAL

    # Sentiment detection
    if any(k in msg_lower for k in ["θυμωμένος", "αισχρό", "απαράδεκτο", "αγανακτισμένος"]):
        sentiment = Sentiment.ANGRY
    elif any(k in msg_lower for k in ["πρόβλημα", "δεν λειτουργεί", "παράπονο"]):
        sentiment = Sentiment.FRUSTRATED
    else:
        sentiment = Sentiment.NEUTRAL

    # Category detection
    if any(k in msg_lower for k in billing_keywords):
        category = "billing"
    elif any(k in msg_lower for k in technical_keywords):
        category = "technical"
    elif any(k in msg_lower for k in complaint_keywords):
        category = "complaint"
    else:
        category = "general"

    # Personalized reply
    if priority == Priority.SPAM:
        reply = None
    elif priority == Priority.URGENT and sentiment == Sentiment.ANGRY:
        reply = f"Γεια σου! Καταλαβαίνουμε πόσο σημαντικό είναι αυτό για σένα. Το θέμα σου έχει χαρακτηριστεί ως *επείγον* και ένας εκπρόσωπός μας θα επικοινωνήσει μαζί σου άμεσα εντός 30 λεπτών."
    elif priority == Priority.URGENT:
        reply = f"Γεια σου! Λάβαμε το αίτημά σου και το χειριζόμαστε ως *επείγον*. Αναμένετε απάντηση εντός 1 ώρας."
    else:
        reply = f"Γεια σου! Λάβαμε το μήνυμά σου και δημιουργήσαμε ticket για το θέμα σου. Θα απαντήσουμε εντός 24 ωρών."

    return TriageResult(
        priority=priority,
        sentiment=sentiment,
        category=category,
        summary=message[:100] + "..." if len(message) > 100 else message,
        personalized_reply=reply
    )

# ─── PerfexCRM API ────────────────────────────────────────────────────────────
def create_perfex_ticket(
    subject: str,
    message: str,
    priority: str,
    category: str,
    sender_phone: str,
    sender_name: str = "WhatsApp User"
) -> dict:
    """Δημιουργεί ticket στο PerfexCRM μέσω API"""

    priority_map = {
        "urgent": 4,   # Critical
        "normal": 2,   # Medium
        "low": 1,      # Low
        "spam": None
    }

    perfex_priority = priority_map.get(priority, 2)
    if perfex_priority is None:
        return {"status": "skipped", "reason": "spam"}

    headers = {
        "authtoken": PERFEX_API_KEY,
        "Content-Type": "application/json"
    }

    payload = {
        "subject": f"[WhatsApp] {subject}",
        "message": f"📱 Από: {sender_name} ({sender_phone})\n\n{message}",
        "priority": perfex_priority,
        "status": 1,  # Open
        "tags": f"whatsapp,{category}",
    }

    # Demo mode — δεν στέλνει πραγματικό request
    if PERFEX_API_KEY == "YOUR_API_KEY":
        print(f"[DEMO] Ticket που θα δημιουργούνταν:\n{json.dumps(payload, ensure_ascii=False, indent=2)}")
        return {"status": "demo", "ticket_id": "DEMO-001", "payload": payload}

    response = requests.post(
        f"{PERFEX_URL}/api/tickets",
        headers=headers,
        json=payload
    )
    return response.json()

# ─── Main Handler ─────────────────────────────────────────────────────────────
def handle_whatsapp_message(sender_phone: str, sender_name: str, message: str) -> dict:
    """
    Main flow:
    WhatsApp message → AI triage → PerfexCRM ticket → personalized reply
    """
    print(f"\n{'='*50}")
    print(f"📱 Νέο μήνυμα από {sender_name} ({sender_phone})")
    print(f"💬 '{message}'")
    print(f"{'='*50}")

    # Step 1: AI Triage
    triage = ai_triage(message, sender_name)
    print(f"\n🧠 Triage:")
    print(f"  Priority: {triage.priority.value}")
    print(f"  Sentiment: {triage.sentiment.value}")
    print(f"  Category: {triage.category}")

    if triage.priority == Priority.SPAM:
        print("  → Spam detected, skipping ticket creation")
        return {"status": "spam_filtered"}

    # Step 2: Create PerfexCRM ticket
    ticket = create_perfex_ticket(
        subject=triage.summary,
        message=message,
        priority=triage.priority.value,
        category=triage.category,
        sender_phone=sender_phone,
        sender_name=sender_name
    )
    print(f"\n🎫 Ticket: {ticket}")

    # Step 3: Personalized reply
    print(f"\n💬 Reply προς πελάτη:")
    print(f"  '{triage.personalized_reply}'")

    return {
        "status": "ok",
        "triage": {
            "priority": triage.priority.value,
            "sentiment": triage.sentiment.value,
            "category": triage.category
        },
        "ticket": ticket,
        "reply": triage.personalized_reply
    }

# ─── Demo Test ────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("🔵 WhatsApp → PerfexCRM Integration — DEMO MODE\n")

    test_messages = [
        ("Γιώργος", "+30 6901234567", "Έχω ένα τεχνικό πρόβλημα με την εφαρμογή, δεν μπορώ να συνδεθώ"),
        ("Μαρία", "+30 6907654321", "Αυτό είναι απαράδεκτο! Δεν μου απαντάτε εδώ και 3 μέρες, είμαι αγανακτισμένη!"),
        ("Κώστας", "+30 6912345678", "Γεια σας, θα ήθελα μια πληροφορία για το τιμολόγιό μου"),
        ("Unknown", "+30 6999999999", "Κέρδισες iPhone 15! Κλικ εδώ: bit.ly/spam"),
    ]

    for name, phone, msg in test_messages:
        result = handle_whatsapp_message(phone, name, msg)
        print(f"\n✅ Result: {result.get('status')}\n")
