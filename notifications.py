
def send_emergency_alert(contacts, emergency):
    """
    Simulate sending emergency notifications.
    No real SMS messages are sent.
    """

    notifications = []

    for contact in contacts:
        message = (
            f"SAFEHER AI EMERGENCY ALERT! "
            f"{emergency.get('reason', 'Emergency reported')}. "
            f"Location: "
            f"https://www.google.com/maps?q="
            f"{emergency.get('latitude')},"
            f"{emergency.get('longitude')}"
        )

        notifications.append({
            "contact_name": contact["name"],
            "phone": contact["phone"],
            "message": message,
            "status": "simulated"
        })

    return notifications

