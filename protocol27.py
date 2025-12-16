"""
Author: Danielle Lieberman
Program name: protocol27
Description: Defining a common language for sending and receiving data
Date: 21.11.25
"""

def protocol_send(command, message, socket_obj):
    """
    Sends a command with a message.

    :param: command: The command to be called
            message: The message to be sent
            socket_obj: The socket object.
    """
    padded_command = command.rjust(10, '0')
    command_and_msg = str(padded_command) + message
    whole_length = len(command_and_msg)
    final_message = str(whole_length) + "!" + str(command_and_msg)
    socket_obj.sendall(final_message.encode())
    return


def protocol_receive(socket_obj):
    """
    Extracts the command and message

    :param: socket_obj: The socket object

    :return: decrypted message
    """
    length_part = ""
    temp_char = socket_obj.recv(1).decode()
    while temp_char != '!':
        length_part += temp_char
        temp_char = socket_obj.recv(1).decode()
    whole_length = int(length_part)
    command_and_msg = socket_obj.recv(whole_length).decode()
    command = command_and_msg[:10]
    command = command.replace('0', '')
    msg = command_and_msg[10:]
    return command, msg
