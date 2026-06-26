import frappe
from frappe.utils import now_datetime, add_to_date, get_datetime

def send_interview_reminders():

    now = frappe.utils.now_datetime()

    # Tomorrow same time window (1 hour slot)
    window_start = frappe.utils.add_to_date(now, hours=24)
    window_end = frappe.utils.add_to_date(now, hours=25)
    

    interviews = frappe.get_all(
        "Interview",
        filters={
            "status": "Pending",
            "custom_remainder_sent": 0
        },
        fields=["name", "scheduled_on", "from_time", "job_applicant"]
    )

    for interview in interviews:
        try:
            interview_dt = frappe.utils.get_datetime(
                f"{interview.scheduled_on} {interview.from_time}"
            )

            # check if interview is in tomorrow 1-hour window
            if window_start <= interview_dt <= window_end:

                interviewers = frappe.get_all(
                    "Interview Detail",
                    filters={"parent": interview.name},
                    fields=["interviewer"]
                )

                for row in interviewers:
                    if not row.interviewer:
                        continue

                    frappe.get_doc({
                        "doctype": "Notification Log",
                        "subject": (
                            f"Interview Reminder: {interview.job_applicant} "
                            f"scheduled on {interview.scheduled_on} at {interview.from_time}"
                        ),
                        "for_user": row.interviewer,
                        "from_user": "Administrator",
                        "type": "Alert",
                        "document_type": "Interview",
                        "document_name": interview.name
                    }).insert(ignore_permissions=True)

                frappe.db.set_value(
                    "Interview",
                    interview.name,
                    "custom_remainder_sent",
                    1
                )

        except Exception as e:
            frappe.log_error(
                title=f"Interview Reminder Error - {interview.name}",
                message=str(e)
            )

    frappe.db.commit()