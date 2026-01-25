"""EV3 Direct Command Protocol Generator."""

import struct
from enum import IntEnum

class OpCode(IntEnum):
    OUTPUT_SPEED = 0xA5
    OUTPUT_POWER = 0xA4
    OUTPUT_START = 0xA6
    OUTPUT_STOP = 0xA3
    INPUT_DEVICE_GET_TYPEMODE = 0x99
    INPUT_DEVICE_GET_SI = 0x9D

class EV3Protocol:
    """Generates EV3 Direct Commands (byte arrays)."""

    @staticmethod
    def _pack_command(opcode: int, *args) -> bytes:
        """Pack an opcode and arguments into a Direct Command packet."""
        # Header: Length(2), Counter(2), Type(1), Header(2)
        # We usually omit length when writing to serial depending on transport, 
        # but for standard EV3 USB/BT, the length bytes are expected to be part of the stream.
        
        # Payload = Type + Header + OpCode + Args
        # Type: 0x80 (Direct Command, No Reply)
        # Header: 0x00, 0x00
        payload = bytearray([0x80, 0x00, 0x00, opcode])
        
        for arg in args:
            if isinstance(arg, int):
                # Simple single byte encoding for small ints
                if 0 <= arg <= 255: # Actually EV3 encoding is complex for params
                    # 0x81 = 1 byte constant, 0x82 = 2 byte, 0x83 = 4 byte
                    # But for short constants (0-31), they are literal 0x00-0x1F? 
                    # Actually standard parameter encoding (Lego Protocol):
                    # Short (Sign extended): 0x00-0x3F (pos), 0x3F-0x00 (neg? no)
                    # Let's use specific encoding:
                    # 0x81 + signed byte
                    payload.extend([0x81, arg & 0xFF])
                else: 
                     # Fallback to 2 bytes
                    payload.extend([0x82, arg & 0xFF, (arg >> 8) & 0xFF])
            elif isinstance(arg, bytes):
                payload.extend(arg)
                
        # Message Counter can be 0x0000
        msg_counter = b'\x00\x00'
        
        # Length does ONLY includes the payload + counter, NOT itself.
        length = len(payload) + 2
        
        return struct.pack('<H', length) + msg_counter + payload

    @staticmethod
    def encode_parameter(val: int) -> bytes:
        """Encodes an integer parameter according to EV3 bytecode rules."""
        # Simple implementation using Long format (0x81 + 1 byte) for reliability
        return b'\x81' + struct.pack('b', val) # 'b' is signed char

    @staticmethod
    def get_port_bitfield(port: str) -> int:
        """Convert port string (A, B, C, D) to bitfield."""
        mapping = {'A': 1, 'B': 2, 'C': 4, 'D': 8}
        return mapping.get(port.upper(), 0)

    @classmethod
    def run_motor(cls, port: str, speed: int) -> bytes:
        """Generate command to run motor at speed."""
        ports = cls.get_port_bitfield(port)
        
        # We chain two commands: Set speed (OUTPUT_SPEED) + Start (OUTPUT_START)
        
        # 1. Output_Speed: Layer(0), Port(s), Speed
        # 2. Output_Start: Layer(0), Port(s)
        
        # Construct payload manually for precise EV3 parameter encoding
        # Command Type: 0x80 (No Reply)
        # Globals/Locals: 0x00, 0x00
        cmd = bytearray([0x80, 0x00, 0x00])
        
        # OpCode: OUTPUT_SPEED (0xA5)
        # Args: Layer(0), Ports(ports), Speed(speed)
        cmd.append(OpCode.OUTPUT_SPEED)
        cmd.append(0x00) # Layer 0
        cmd.append(ports) # Ports (encoded as literal byte, not packed param if using simplified calls?) 
        # Wait, standard opcodes expect standard parameter encoding.
        # Layer is 0 (literal). Ports is literal? No, args are usually encoded.
        # But some documentation says Layer is literal.
        
        # Let's stick to a robust encoding style.
        # OpCode | LC0(0) | LC1(ports) | LC1(speed)
        # LC0(0) = 0x00 (Short constant 0)
        # LC1(ports) = 0x81 + byte
        
        cmd = bytearray([0x80, 0x00, 0x00]) # No Reply header
        
        # --- OUTPUT_SPEED ---
        cmd.append(0xA5) 
        cmd.append(0x00) # Layer 0 (short const)
        cmd.append(ports) # Ports (short const, since 1,2,4,8 fits in 0x00-0x1F)
        cmd.extend(cls.encode_parameter(speed)) # Speed needs full encoding usually
        
        # --- OUTPUT_START ---
        cmd.append(0xA6)
        cmd.append(0x00) # Layer 0
        cmd.append(ports) # Ports
        
        # Wrap in length
        msg_counter = b'\x00\x00'
        length = len(cmd) + 2
        return struct.pack('<H', length) + msg_counter + cmd

    @classmethod
    def stop_motor(cls, port: str) -> bytes:
        """Generate command to stop motor."""
        ports = cls.get_port_bitfield(port)
        
        # Command Type: 0x80 (No Reply)
        cmd = bytearray([0x80, 0x00, 0x00])
        
        # OpCode: OUTPUT_STOP (0xA3)
        # Args: Layer(0), Ports(ports), Brake(1=Brake, 0=Coast)
        cmd.append(0xA3)
        cmd.append(0x00)
        cmd.append(ports)
        cmd.append(0x01) # Brake
        
        msg_counter = b'\x00\x00'
        length = len(cmd) + 2
        return struct.pack('<H', length) + msg_counter + cmd

