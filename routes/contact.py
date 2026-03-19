# routes/contact.py
import os
import resend
from fastapi import APIRouter, HTTPException
from dotenv import load_dotenv
from models import ContactRequest, ContactResponse
from database import save_contact

load_dotenv()

router = APIRouter()

resend.api_key = os.getenv("RESEND_API_KEY")
RECEIVER_EMAIL = os.getenv("CONTACT_RECEIVER_EMAIL")


@router.post("/contact", response_model=ContactResponse)
async def submit_contact(data: ContactRequest):
    try:
        # ── 1. Save to Supabase database ──────────────────────────────
        save_contact(
            name=data.name,
            email=data.email,
            subject=data.subject,
            message=data.message
        )

        # ── 2. Send email via Resend ───────────────────────────────────
        params: resend.Emails.SendParams = {
            "from": "onboarding@resend.dev",
            "to": [RECEIVER_EMAIL],
            "reply_to": [data.email],
            "subject": f"[Portfolio] {data.subject}",
            "html": f"""
                <div style="font-family: sans-serif; max-width: 600px; margin: 0 auto;">
                    <h2 style="color: #00d4c8; border-bottom: 1px solid #eee; padding-bottom: 10px;">
                        New Message from Portfolio
                    </h2>
                    <table style="width: 100%; border-collapse: collapse;">
                        <tr>
                            <td style="padding: 8px 0; color: #666; width: 100px;">
                                <strong>Name</strong>
                            </td>
                            <td style="padding: 8px 0;">{data.name}</td>
                        </tr>
                        <tr>
                            <td style="padding: 8px 0; color: #666;">
                                <strong>Email</strong>
                            </td>
                            <td style="padding: 8px 0;">
                                <a href="mailto:{data.email}">{data.email}</a>
                            </td>
                        </tr>
                        <tr>
                            <td style="padding: 8px 0; color: #666;">
                                <strong>Subject</strong>
                            </td>
                            <td style="padding: 8px 0;">{data.subject}</td>
                        </tr>
                        <tr>
                            <td style="padding: 8px 0; color: #666; vertical-align: top;">
                                <strong>Message</strong>
                            </td>
                            <td style="padding: 8px 0; white-space: pre-wrap;">{data.message}</td>
                        </tr>
                    </table>
                    <p style="color: #999; font-size: 12px; margin-top: 20px;">
                        Sent from your portfolio contact form
                    </p>
                </div>
            """
        }

        resend.Emails.send(params)

        return ContactResponse(
            success=True,
            message="Message sent successfully!"
        )

    except Exception as e:
        print(f"❌ Contact form error: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Error: {str(e)}"
        )