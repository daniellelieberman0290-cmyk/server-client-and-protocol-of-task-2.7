# server-client-and-protocol-of-task-2.7
server, client and protocol of task 2.7

## How the protocol works:

### Send:
My protocol gets from the application the length of bytes to send followed by the command padded by zeros before it then the message.

### Recieve:
When reciving a data (length + command + message) the protocol reads  the bytes till it reaches the length of bytes starting from the exclamation mark.
Then the protocol devides what it has just read to command (always length of 10 bytes) and message (starting from the eleventh byte till reaching the length of the command + message(before the exclamation mark)). 

## Exemples:

### send:                                                             ### recieve: 
19!0000000DIRC:\\Cyber                                                28!000SUCCESSf1.py
                                                                      f2.txt
                                                                      f3.cs
                                                                      f4
                                                                        
39!0000DELETEC:\\Cyber\\test\\copy\\to.txt                            69!000SUCCESSFile C:\\Cyber\\test\\copy\\to.txt was deleted successfully

54!000000COPYC:\\Cyber\\test\\copy\\to.txt*C:\\Cyber\\2.7             34!000SUCCESSCopied to C:\\Cyber\\2.7

60!000EXECUTEC:\\Users\\USER\\Desktop\\Notepad++\\Notepad++.exe       39!000SUCCESSprogram executed successfully

10!SCREENSHOT                                                         16!000SUCCESS136625

00!000000EXIT                                                         40!000SUCCESSConnection closed successfully
