#!/usr/bin/env python3
"""
EV3 WiFi Connection Checker
Connects to EV3 over TCP/IP (WiFi) and attempts to play a tone.
Standard EV3 Port: 5555
"""

import sys
import socket
import struct
import time

def create_tone_command(freq=600, duration_ms=500):
    """
    Creates an EV3 Direct Command to play a tone.
    OpCode: opSound (0x94)
    CMD: [0x80, 0x00, 0x00, 0x94, 0x01, VOL, FREQ(2b), DUR(2b)]
    """
    cmd = bytearray([0x80, 0x00, 0x00]) # No reply, header
    cmd.append(0x94) # opSound
    cmd.append(0x01) # Mode: Tone
    
    # Volume: 50 (encoded as 0x81 + byte)
    cmd.extend([0x81, 50])
    
    # Frequency: 600 (encoded as 0x82 + 2 bytes)
    cmd.extend([0x82, freq & 0xFF, (freq >> 8) & 0xFF])
    
    # Duration: 500 (encoded as 0x82 + 2 bytes)
    cmd.extend([0x82, duration_ms & 0xFF, (duration_ms >> 8) & 0xFF])
    
    # Length packet
    length = len(cmd) + 2
    msg_counter = b'\x00\x00'
    return struct.pack('<H', length) + msg_counter + cmd

def unlock_ev3(sock):
    """
    Some EV3 WiFi dongles/implementations might need a specialized 'unlock' or identification 
    sequence, but standard Direct Command protocol usually just accepts connections on port 5555.
    
    However, the official LEGO EV3 software sends a generic "Unlock" opcode 
    msg: 0x00, 0x00... actually mostly for identifying the brick name.
    
    We will try sending the command directly first.
    """
    pass

def test_wifi_connection(ip_address, port=5555):
    print(f"[-] Attempting to connect to {ip_address}:{port}...", end="", flush=True)
    
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(3)
        s.connect((ip_address, port))
        
        print(" Connected!")
        
        # Send tone command
        print("[-] Sending 'Play Tone' command...", end="", flush=True)
        cmd = create_tone_command()
        
        # TCP requires sending bytes
        s.sendall(cmd)
        
        print(" SENT! (Check for beep)")
        
        # Cleanup
        s.close()
        return True
        
    except socket.timeout:
        print(" Timed out.")
        print("    -> Check if EV3 is on and WiFi is connected.")
        print("    -> Check if IP address is correct.")
    except ConnectionRefusedError:
        print(" Connection Refused.")
        print("    -> EV3 is reachable, but port 5555 is closed.")
        print("    -> Enable 'WiFi' in EV3 settings.")
    except Exception as e:
        print(f" Error: {e}")
    
    return False

def main():
    print("=== EV3 WiFi Connection Checker ===")
    
    if len(sys.argv) > 1:
        ip = sys.argv[1]
    else:
        ip = input("Enter EV3 IP Address: ").strip()
        
    if not ip:
        print("IP Address required.")
        return

    test_wifi_connection(ip)

if __name__ == "__main__":
    main()
