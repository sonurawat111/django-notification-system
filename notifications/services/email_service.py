
import os
import sib_api_v3_sdk
from sib_api_v3_sdk.rest import ApiException


def send_email(to_email, subject, body):

    configuration = sib_api_v3_sdk.Configuration()
    configuration.api_key['api-key'] = os.getenv('BREVO_API_KEY')

    api_instance = sib_api_v3_sdk.TransactionalEmailsApi(
        sib_api_v3_sdk.ApiClient(configuration)
    )

    sender_email = os.getenv('BREVO_FROM_EMAIL')

    email = sib_api_v3_sdk.SendSmtpEmail(
        to=[{"email": to_email}],
        sender={"email": sender_email},
        subject=subject,
        text_content=body
    )

    try:
        response = api_instance.send_transac_email(email)
        return response.to_dict()

    except ApiException as error:
        raise Exception(f"Brevo email error: {error}")
