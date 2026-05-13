# app/hl7_utils.py

from datetime import datetime

def build_ack(original_message, ack_code="AA", error_message=None):
    try:
        msh = original_message.split("\r")[0].split("|")

        sending_app = msh[2]
        sending_facility = msh[3]
        receiving_app = msh[4]
        receiving_facility = msh[5]
        message_control_id = msh[9]

        ack_control_id = f"ACK{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"

        ack = (
            f"MSH|^~\\&|{receiving_app}|{receiving_facility}|"
            f"{sending_app}|{sending_facility}|"
            f"{datetime.utcnow().strftime('%Y%m%d%H%M%S')}||ACK|"
            f"{ack_control_id}|P|2.5\r"
            f"MSA|{ack_code}|{message_control_id}"
        )

        if error_message:
            ack += f"|{error_message}"

        return ack + "\r"

    except Exception:
        return (
            f"MSH|^~\\&|DJANGO|HL7|UNKNOWN|UNKNOWN|"
            f"{datetime.utcnow().strftime('%Y%m%d%H%M%S')}||ACK|ACKERROR|P|2.5\r"
            f"MSA|AE|UNKNOWN|Unable to generate ACK\r"
        )