# app/management/commands/hl7_listener.py

import socket
import logging
from django.core.management.base import BaseCommand
from app.models import HL7Message
from app.hl7_utils import build_ack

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
                for row in rows:
                    self.stdout.write(f"ROW : {rows}")
                if not data:
                    continue

                raw_hl7 = data.decode("utf-8", errors="replace")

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

    def send_mllp_message(self, client_socket, message):
        framed_message = (
            START_BLOCK +
            message.encode("utf-8") +
            END_BLOCK +
            CARRIAGE_RETURN
        )

        client_socket.sendall(framed_message)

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
        