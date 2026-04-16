from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail

sg = SendGridAPIClient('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')

def send_email(to_email, link):
    try:
        message = Mail(
            from_email='sudharshana2k2@gmail.com',
            to_emails=to_email,
            subject='Verify Your Email',
            html_content=f'<p>Click here to verify: <a href="{link}">Verify Email</a></p>'
        )
        sg.send(message)
        print("Email sent successfully")
    except Exception as e:
        print("Error sending email:", e)