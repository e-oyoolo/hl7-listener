# app/management/commands/hl7_listener.py

import socket
import logging
from datetime import datetime
from django.core.management.base import BaseCommand
from app.models import HL7Message
from app.hl7_utils import build_ack
from app.models import TraumaSuite

logger = logging.getLogger(__name__)

START_BLOCK = b"\x0b"
END_BLOCK = b"\x1c"
CARRIAGE_RETURN = b"\x0d"


class Command(BaseCommand):
    help = "Starts an HL7 v2 MLLP listener"

    def add_arguments(self, parser):
        parser.add_argument("--host", type=str, default="0.0.0.0")
        parser.add_argument("--port", type=int, default=2575)

    def handle(self, *args, **options):
        host = options["host"]
        port = options["port"]

        self.stdout.write(self.style.SUCCESS(f"Starting HL7 listener on {host}:{port}"))

        server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((host, port))
        server.listen(5)

        while True:
            client_socket, address = server.accept()
            self.stdout.write(f"Connection received from {address}")

            try:
                data = self.receive_mllp_message(client_socket)

                # print('data : ' + str(data))
                # self.stdout.write(f"data {data}")
                
                rows = data.decode('utf-8').split('\r')
                # for row in rows:
                #     self.stdout.write(f"ROW : {row}")
                if not data:
                    continue

                raw_hl7 = data.decode("utf-8", errors="replace")

                self.message_handler(raw_hl7)
                message = self.save_hl7_message(raw_hl7)

                ack = build_ack(raw_hl7, ack_code="AA")
                self.send_mllp_message(client_socket, ack)

                message.processed = True
                message.save(update_fields=["processed"])

                self.stdout.write(
                    self.style.SUCCESS(
                        f"HL7 message received and ACK sent: {message.message_control_id}"
                    )
                )

            except Exception as e:
                logger.exception("HL7 listener error")

                try:
                    error_ack = build_ack(raw_hl7, ack_code="AE", error_message=str(e))
                    self.send_mllp_message(client_socket, error_ack)
                except Exception:
                    pass

            finally:
                client_socket.close()

    def receive_mllp_message(self, client_socket):
        buffer = b""

        while True:
            chunk = client_socket.recv(4096)

            if not chunk:
                break

            buffer += chunk

            if END_BLOCK in buffer:
                break

        buffer = buffer.replace(START_BLOCK, b"")
        buffer = buffer.replace(END_BLOCK, b"")
        buffer = buffer.strip(CARRIAGE_RETURN)

        return buffer

    def get_admission_type_over_id(self, id):
        admission_type = ""

        match id:
            case "B":
                admission_type = "Obstetrics"
            case "C":
                admission_type = "Commercial Account"
            case "E":
                admission_type = "Emergency"
            case "I":
                admission_type = "Inpatient"
            case "N":
                admission_type = "Not Applicable"
            case "O":
                admission_type = "Outpatient"
            case "P":
                admission_type = "Preadmit"
            case "R":
                admission_type = "Recurring patient"
            case "U":
                admission_type = "Unknown"

        return admission_type

    def send_mllp_message(self, client_socket, message):
        framed_message = (
            START_BLOCK +
            message.encode("utf-8") +
            END_BLOCK +
            CARRIAGE_RETURN
        )

        client_socket.sendall(framed_message)

    def message_handler(self, raw_hl7):
        segments = raw_hl7.split("\r")
        t = TraumaSuite()
        
        for segment in segments:
            segment_sections = segment.split('|')
            segment_type = segment_sections[0]

            match segment_type:
                case "MSH":
                    start_date_time = segment_sections[6]

                    dt = datetime.strptime(start_date_time, "%Y%m%d%H%M")
                    date_part = dt.strftime("%Y-%m-%d")
                    time_part = dt.strftime("%H:%M")

                    t.transferring_facility_arrival_date = date_part
                    t.transferring_facility_arrival_time = time_part

                    t.ems_RF_facility_id = segment_sections[5]
                    # return {"segment": "MSH", "description": "Message Header"}
                    pass

                case "EVN":
                    # return {"segment": "EVN", "description": "Event Details"}
                    pass

                case "PID":
                    patient_id = segment_sections[2]
                    t.patient_id = patient_id
                    t.patient_no = patient_id
                    t.system_mrn_no = segment_sections[3]
                    name = segment_sections[5]
                    name_sections = name.split('^')
                    t.last_name = name_sections[0]
                    t.StateTraumaNumber = segment_sections[3]
                    t.HospitalSystemTraumaNumber = segment_sections[3]
                    t.first_name = name_sections[1]
                    t.middle_name = name_sections[2]
                    suffix = name_sections[3]
                    t.date_of_birth = segment_sections[7]
                    t.sex = segment_sections[8]
                    t.race = segment_sections[10]
                    address_sections = segment_sections[11].split('^')
                    t.home_address1 = address_sections[0]
                    t.home_city = address_sections[2]
                    t.home_state = address_sections[3]
                    t.home_postal_code = address_sections[4]
                    t.home_country = address_sections[5]
                    t.home_county = segment_sections[12]
                    t.ethnicity = segment_sections[22]
                    # t.language = segment_sections[15]
                    # t.marital_status = segment_sections[16]
                    # t.religion = segment_sections[17]
                    t.HospitalAccountRecord = segment_sections[18]
                    t.ssn = segment_sections[19]
                    # t.birth_place = segment_sections[19]


                    # return {"segment": "PID", "description": "Patient Demographics"}

                case "PD1":
                    # return {"segment": "PD1", "description": "Additional Patient Information"}
                    pass

                case "NK1":
                    # return {"segment": "NK1", "description": "Emergency Contact / Next of Kin"}
                    pass

                case "PV1":
                    admission_id = segment_sections[2]
                    admission_type = self.get_admission_type_over_id(admission_id)
                    t.hospital_admission_type = admission_type
                    t.visit_id = segment_sections[19]

                    t.HospitalAccountRecord = segment_sections[19]
                    admission_datetime = segment_sections[44]

                    dt = datetime.strptime(admission_datetime, "%Y%m%d%H%M")
                    date_part = dt.strftime("%Y-%m-%d")
                    time_part = dt.strftime("%H:%M")

                    t.hospital_admission_date = date_part
                    t.hospital_admission_time = time_part
                    t.hospital_arrival_date = date_part
                    t.hospital_arrival_time = time_part

                    t.ed_discharge_disposition = segment_sections[36] if segment_sections[19] is not None else ""

                    pass

                case "PV2":
                    # return {"segment": "PV2", "description": "Additional Visit Details"}
                    pass

                case "AL1":
                    # return {"segment": "AL1", "description": "Allergies"}
                    pass

                case "DG1":
                    # return {"segment": "DG1", "description": "Diagnoses"}
                    pass

                case "PR1":
                    # return {"segment": "PR1", "description": "Procedures"}
                    pass

                case "GT1":
                    # return {"segment": "GT1", "description": "Guarantor Information"}
                    pass

                case "IN1":
                    # return {"segment": "IN1", "description": "Insurance Information"}
                    pass

                case "IN2":
                    # return {"segment": "IN2","description": "Insurance Information"}
                    pass

                case "ORC":
                    # return {"segment": "ORC", "description": "Order Control"}
                    pass

                case "OBR":
                    # return {"segment": "OBR", "description": "Observation Request"}
                    pass

                case "OBX":

                    # return {"segment": "OBX", "description": "Observation Results"}
                    pass

                case "NTE":
                    # return {"segment": "NTE", "description": "Notes / Comments"}
                    pass

                case "RXE":
                    # return {"segment": "RXE", "description": "Medication Details"}
                    pass

                case "RXR":
                    # return {"segment": "RXR", "description": "Medication Route"}
                    pass

                case "FT1":
                    # return {"segment": "FT1", "description": "Financial Transaction"}
                    pass

                case "ZTR" | "ZINS":
                    # return {
                    #     "segment": segment_type,
                    #     "description": "Custom Site-Specific Segment"
                    # }
                    pass

                case _:
                    # return {
                    #     "segment": segment_type,
                    #     "description": "Unknown Segment"
                    # }
                    pass

        t.save()

    def save_hl7_message(self, raw_hl7):
        segments = raw_hl7.split("\r")
        msh = segments[0].split("|")

        message_type = msh[8] if len(msh) > 8 else None
        message_control_id = msh[9] if len(msh) > 9 else None
        sending_application = msh[2] if len(msh) > 2 else None
        sending_facility = msh[3] if len(msh) > 3 else None

        return HL7Message.objects.create(
            raw_message=raw_hl7,
            message_type=message_type,
            message_control_id=message_control_id,
            sending_application=sending_application,
            sending_facility=sending_facility,
        )
        