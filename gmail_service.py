import smtplib
import logging
from email.message import EmailMessage
import config
from email.utils import make_msgid
import mimetypes

logger = logging.getLogger(__name__)

def send_email(subject, html_content, recipient_email=None):
    if not config.GMAIL_SENDER or not config.GMAIL_APP_PASSWORD:
        raise ValueError("GMAIL_SENDER or GMAIL_APP_PASSWORD is not set in environment variables.")
        
    target_recipient = recipient_email if recipient_email else config.GMAIL_RECIPIENT
    
    if not target_recipient:
        raise ValueError("No recipient email specified in config or passed dynamically.")
        
    msg = EmailMessage()
    msg['Subject'] = subject
    msg['From'] = config.GMAIL_SENDER
    msg['To'] = target_recipient
    
    msg.set_content("Please enable HTML viewing to see this email.")
    msg.add_alternative(html_content, subtype='html')
    
    # Attach logo inline
    try:
        with open("AhmiXen-Logo-WHITE.png", 'rb') as img:
            image_data = img.read()
            maintype, subtype = mimetypes.guess_type("AhmiXen-Logo-WHITE.png")[0].split('/')
            msg.get_payload()[1].add_related(
                image_data, 
                maintype=maintype, 
                subtype=subtype, 
                cid="<logo>"
            )
    except Exception as e:
        logger.warning(f"Could not embed logo image: {e}")
    
    try:
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp:
            smtp.login(config.GMAIL_SENDER, config.GMAIL_APP_PASSWORD)
            smtp.send_message(msg)
        logger.info(f"Email sent successfully to {config.GMAIL_RECIPIENT}")
    except Exception as e:
        logger.error(f"An error occurred while sending email: {e}")
