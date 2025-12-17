"""
Author: Danielle Lieberman
Program name: client2.7
Description: sends commands to the server and gets the response
Date: 07.11.25
"""

import socket
import os
import logging
import protocol27


PORT = 2009
LOG_DIR = "log"
LOG_FILE_CLIENT = os.path.join(LOG_DIR, "client.log")
#VALID_COMMANDS = ["DIR", "DELETE", "COPY", "EXECUTE", "SCREENSHOT", "EXIT"]


def main():
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        server_socket.connect(('127.0.0.1', PORT))
        logging.info(f"Connected to server at 127.0.0.1:{PORT}")
        print("Connected to server. Available commands: DIR, DELETE, COPY, EXECUTE, SCREENSHOT, EXIT")

        while True:
            command = input("Please enter a command: ").strip().upper()
            if not command:
                continue
            msg = (input("Please enter a msg: ").strip()).encode()
            if not msg:
                continue

            protocol27.protocol_send(command, msg, server_socket)
            logging.info("Sent command: " + command + ", sent message: " + msg.decode())

            stat, msg = protocol27.protocol_receive(server_socket)
            logging.info("Received response: stat: " + stat + ", msg: " + msg.decode())
            print("Server response:" + stat, msg.decode())

            if command == "EXIT":
               logging.info("Disconnected from server by user request")
               print("Disconnected from server")
               server_socket.close()
               break

    except socket.error as err:
        print("Socket error:", err)
        logging.error("Socket error: " + err)

    except Exception as e:
        print("Unexpected error:" + str(e))
        logging.exception("Unexpected error: " + str(e))

    finally:
        server_socket.close()
        logging.info("Socket closed")


if __name__ == "__main__":
    # create folder if it doesn't exist
    if not os.path.isdir(LOG_DIR):
        os.makedirs(LOG_DIR)

    # Configure logging: save all messages to a file
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        filename=LOG_FILE_CLIENT,
        filemode="a"
    )
    main()
