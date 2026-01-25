#!/usr/bin/env python3
"""
EV3 Connection Auto-Scanner
Loops through all available serial ports and attempts to play a tone on each.
"""

import sys
import time
import struct
import serial
import serial.tools.list_ports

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

def test_port(port_device, description):
    print(f"[-] Testing {port_device} ({description})...", end="", flush=True)
    
    try:
        # Open port with short timeout to avoid hanging
        s = serial.Serial(port_device, 115200, timeout=1, write_timeout=1)
        
        # Send tone command
        cmd = create_tone_command()
        s.write(cmd)
        s.flush()
        
        print(" SENT! (Check for beep)")
        s.close()
        return True
        
    except serial.SerialException as e:
        print(f" Failed to open: {e}")
    except Exception as e:
        print(f" Error: {e}")
    
    return False

def main():
    print("=== EV3 Connection Auto-Scanner ===")
    print("Scanning all serial ports and sending beep command...")
    
    ports = serial.tools.list_ports.comports()
    
    if not ports:
        print("No serial ports found! Is Bluetooth enabled and paired?")
        return

    for p in ports:
        # Skip obviously internal/system ports if desired, but user asked for "all"
        # We'll skip wlan-debug usually as it hangs, but let's try everything
        test_port(p.device, p.description)
        time.sleep(0.5) 

    print("\nScan complete. If you heard a beep, note which port triggered it.")

if __name__ == "__main__":
    main()
