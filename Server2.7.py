"""
Author: Danielle Lieberman
Program name: server2.7
Description: A server that listens for clients and responds to commands:
DIR, DELETE, COPY, EXECUTE, SCREENSHOT, EXIT
Date: 07.11.25
"""

import glob
import os
import shutil
import logging
import socket
import subprocess
import pyautogui
import protocol27


QUEUE_LEN = 1
PORT = 2009
LOG_DIR = "log"
LOG_FILE_SERVER = os.path.join(LOG_DIR, "server.log")


def handle_client(client_socket, client_address):
    """
        Handles communication with a single connected client
        Parameters:
            client_socket: The connected client's socket
            client_address: The IP address and port of the client
    """
    logging.info("Client connected from " + str(client_address))

    try:
        while True:
            request = protocol27.protocol_receive(client_socket)
            command = request[0]
            msg = request[1]
            if not command:
                logging.warning("Client disconnected without sending EXIT")
                break

            logging.info("Received command: " + command)
            if command == "DIR":
                status, response = dir_command(msg)

            elif command == "DELETE":
                status, response = delete_command(msg)

            elif command == "COPY":
                src_and_dst = msg.split("*")
                src = src_and_dst[0]
                dst = src_and_dst[1]
                status, response = copy_file(src, dst)

            elif command == "EXECUTE":
                status, response = execute_command(msg)

            elif command == "SCREENSHOT":
                screenshot_and_send()
                #client_socket
                continue

            elif command == "EXIT":
                exit_command(client_socket)

                logging.info("Client requested disconnection.")
                break

            else:
                response = "Unknown command"
                status = "FAIL"
                logging.warning("Unknown command received: " + request)


            protocol27.protocol_send(status, response, client_socket)
            logging.debug("Sent response to client: " + response)

    except socket.error as err:
        logging.error("Socket error while handling client: " + str(err))

    except Exception as e:
        logging.exception("Unexpected error while handling client: " + str(e))

    finally:
        client_socket.close()
        logging.info("Connection with " + str(client_address) + " closed.")



def dir_command(path):
    """
      Lists all files and directories inside the given path.

      Parameters: path: The full path of the directory to list.

      Returns: A formatted string listing files and directories,
               or an error message if the path doesn't exist or isn't a directory.
      """
    try:
        path = os.path.normpath(path)

        if not os.path.exists(path):
            return "FAIL", "Error: The path " + path + " does not exist."

        if not os.path.isdir(path):
            return "FAIL", "Error: " + path + " is not a directory."
        files_list = glob.glob(os.path.join(path, "*"))
        if not files_list:
            return "SUCCESS", "The directory " + path + " is empty."

        result = "Contents of directory " + path + ":\n"
        for f in files_list:
            if os.path.isdir(f):
                result += "[DIR]  " + f + "\n"
            else:
                result += "       " + f + "\n"
        return "SUCCESS", result
    except FileNotFoundError:
        return "FAIL", "Error: The directory " + path + " was not found."


def delete_command(path):
    """
    Deletes a file from the directory.
    :param path: The full path to the file to delete.
    :return: A status message with success or error.
    """

    try:
        path = os.path.normpath(path)

        if not os.path.isfile(path):
            return "FAIL", "Error: " + path + " is not a file."

        os.remove(path)

        return "SUCCESS", "File " + path + " was deleted successfully."

    except FileNotFoundError:
        return "FAIL", "Error: File " + path + " not found."


def copy_file(src, dst):
    """
    Copies the file from src to dst.
    param:
        src: The full path of the file to copy.
        dst: The full path of the file to paste.

    return:
        message if successful, error otherwise.
    """

    if not os.path.exists(src):
        return "FAIL", "Error: source file does not exist: " + src

    if not os.path.isfile(src):
        return "FAIL","Error: source is not a file: " + src

    abs_src = os.path.abspath(src)
    abs_dst = os.path.abspath(dst)
    if abs_src == abs_dst:
        return "FAIL", "Error: source and destination refer to the same file"

    try:
        shutil.copy(src, dst)
        return "SUCCESS", "Copied to " + dst
    except FileNotFoundError:
        return "FAIL", "Error: destination path invalid: " + dst


def execute_command(path):
    """
    Executes a program on the server.

    Parameters:
        path: The full path of the executable to run.

    Returns:
        str: A message indicating success or failure.
    """
    path = os.path.normpath(path)
    if not os.path.exists(path):
        return "FAIL", "Error: executable does not exist: " + path

    if not os.path.isfile(path):
        return "FAIL", "Error: path is not a file: " + path

    try:
        result = subprocess.call(path)

        if result == 0:
            return "Success", "program executed successfully."
        else:
            return "FAIL", "Error: program returned non-zero exit code."

    except FileNotFoundError:
        return "FAIL", "Error: executable not found: " + path


def screenshot_and_send():
    """
    Takes a screenshot on the server, saves it to a fixed file,
    and sends the image file to the client

    Parameters:
        #client_socket: A connected socket object

    Returns:
        The photo in bytes
    """
   ##OK way:
    #try:
     #   image = pyautogui.screenshot()
      #  path = "screen.jpg"
       # image.save(path)

        #with open(path, "rb") as f:
         #   screen_data = f.read()

        #protocol27.protocol_send(
         #   "SUCCESS",
          #  str(len(screen_data)),
           ## client_socket
        #)

        #client_socket.sendall(screen_data)

    try:
        image = pyautogui.screenshot()
        path = "received_screen.jpg"
        image.save(path)

        with open(path, "rb") as f:
            screen_data = f.read()

        return "SUCCESS", "Screenshot saved as received_screen.jpg"
        #protocol27.protocol_send(
            #return "SUCCESS", "Screenshot saved as received_screen.jpg"


            #str(len(screen_data)),
            #client_socket
        #)

        #client_socket.sendall(screen_data)

    except Exception as e:
        return "FAIL", "Error while taking or sending screenshot: " + str(e)

def exit_command(client_socket):
    """
    Closes the connection

    Parameters:
        client_socket: The socket object representing the client connection

    Returns:
         Success message if the socket was closed
    """
    protocol27.protocol_send("SUCCESS", "Connection closed successfully.", client_socket)
    try:
        client_socket.close()
        return

    except OSError:
        return


def main():

    my_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        my_socket.bind(('0.0.0.0', PORT))
        my_socket.listen(QUEUE_LEN)
        logging.info("Server is up and listening")
        print("Server is up and listening")
        while True:
            try:
                client_socket, client_address = my_socket.accept()
                handle_client(client_socket, client_address)
                logging.info("Server is ready for a new client.")

            except socket.error as err:
                logging.error("Socket error while accepting new client: " + str(err))

            except Exception as e:
                logging.exception("Unexpected error while accepting client: " + str(e))

    except socket.error as err:
        logging.critical("Socket error while initializing server: " + str(err))

    except Exception as e:
        logging.exception("Unexpected error while running server: " + str(e))


if __name__ == "__main__":
    # create folder if it doesn't exist
    if not os.path.isdir(LOG_DIR):
        os.makedirs(LOG_DIR)

    # Configure logging: save all messages to a file
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        filename=LOG_FILE_SERVER,
        filemode="a"
    )

    #assert isinstance(path, str), "Path must be a string"
    #assert len(path) > 0, "Path cannot be empty"
    #assert isinstance(src, str) and src.strip(), "src must be a non-empty string"
    #assert isinstance(dst, str) and dst.strip(), "dst must be a non-empty string"
    #assert isinstance(path, str), "Path must be a string"
    #assert path.strip(), "Path cannot be empty"
    #assert client_socket is not None, "Client socket cannot be None"
    #assert hasattr(client_socket, "sendall"), "Invalid socket object"
    #assert client_socket is not None, "Client socket cannot be None"
    #assert hasattr(client_socket, "close"), "Invalid socket object"

    main()

#C:\Users\USER\Desktop\Notepad++\Notepad++.exe