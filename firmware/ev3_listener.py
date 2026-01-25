#!/usr/bin/env python3
"""
EV3 TCP Listener Script.
Runs on the LEGO Mindstorms EV3 (ev3dev OS).
Listens on TCP port 9999 for commands and controls motors/sensors.
"""

import sys
import time
import socket
import threading
import logging


try:
    from ev3dev2.motor import LargeMotor, MediumMotor, OUTPUT_A, OUTPUT_B, OUTPUT_C, OUTPUT_D
    from ev3dev2.sensor import INPUT_1, INPUT_2, INPUT_3, INPUT_4
    from ev3dev2.sensor.lego import TouchSensor, ColorSensor, UltrasonicSensor, GyroSensor
except ImportError:
    print("Error: ev3dev2 library not found. Please install it or run on ev3dev OS.")
    # Mocking for testing on non-EV3
    class LargeMotor:
        def __init__(self, port): pass
        def on(self, speed): print("MOCK: Motor on " + str(speed))
        def off(self): print("MOCK: Motor off")
    class MediumMotor(LargeMotor): pass

logging.basicConfig(level=logging.INFO, stream=sys.stdout)
logger = logging.getLogger("ev3-tcp")

PORT = 9999
BUFFER_SIZE = 1024

# Map port names to objects
MOTORS = {}
SENSORS = {}

def get_motor(port_str):
    """Get or auto-detect motor on port."""
    port_str = port_str.upper()
    
    # Map 'A' -> 'outA' etc if needed, but ev3dev2 handles 'OUTPUT_A'
    # Actually ev3dev2 uses 'outA', 'outB'. 
    # The ev3dev2 constants OUTPUT_A are 'outA'.
    
    if port_str in MOTORS:
        return MOTORS[port_str]
    
    ev3_port = "out" + port_str # 'outA', 'outB'
    
    # Try to initialize LargeMotor by default, then Medium
    try:
        m = LargeMotor(ev3_port)
        MOTORS[port_str] = m
        return m
    except Exception:
        pass
        
    try:
        m = MediumMotor(ev3_port)
        MOTORS[port_str] = m
        return m
    except Exception:
        logger.error("No motor found on port " + port_str)
        return None

def sensor_loop(conn):
    """Background loop to read sensors and update client."""
    # We'll just define the ports we care about
    ports = ['in1', 'in2', 'in3', 'in4']
    
    # Cache objects to avoid re-init overhead
    sensor_objs = {}
    
    while True:
        try:
            for p_name in ports:
                try:
                    from ev3dev2.sensor import Sensor
                    
                    s = sensor_objs.get(p_name)
                    if s is None:
                        try:
                            s = Sensor(p_name)
                            sensor_objs[p_name] = s
                        except Exception:
                            continue
                    
                    # Read value (mode 0 is default)
                    val = s.value(0)
                    driver = s.driver_name
                    
                    # Format: SENSOR:PORT(1-4):TYPE:VALUE
                    port_num = p_name.replace("in", "")
                    
                    msg = "SENSOR:" + port_num + ":" + str(driver) + ":" + str(val) + "\n"
                    try:
                        conn.sendall(msg.encode())
                    except Exception:
                        break # Socket likely closed
                        
                except Exception:
                    # Sensor might have been unplugged
                    if p_name in sensor_objs:
                        del sensor_objs[p_name]
                        
            time.sleep(0.5) # 2Hz update rate
            
        except Exception as e:
            logger.error("Sensor loop error: " + str(e))
            break

def handle_command(line, conn):
    """Handle a single command line."""
    parts = line.strip().split(":")
    if not parts:
        return

    cmd_type = parts[0].upper()

    if cmd_type == "MOTOR":
        # Format: MOTOR:PORT:ACTION[:SPEED]
        if len(parts) < 3:
            return
        
        port = parts[1]
        action = parts[2]
        
        motor = get_motor(port)
        if not motor:
            return

        if action == "RUN":
            speed = int(parts[3]) if len(parts) > 3 else 50
            # ev3dev2 on_sp is speed_sp. on() uses duty_cycle by default or speed if configured.
            # simpler is on(speed) which is percentage if speed_sp is not set?
            # on() takes SpeedPercent usually.
            from ev3dev2.motor import SpeedPercent
            motor.on(SpeedPercent(speed))
            
            resp = "MOTOR:" + port + ":running:" + str(speed) + "\n"
            try:
                conn.sendall(resp.encode())
            except Exception:
                pass
            
        elif action == "STOP":
            motor.off()
            resp = "MOTOR:" + port + ":stopped:0\n"
            try:
                conn.sendall(resp.encode())
            except Exception:
                pass

def client_handler(conn, addr):
    """Handle connected client."""
    logger.info("Accepted connection from " + str(addr))
    
    # Start sensor thread for this connection
    t = threading.Thread(target=sensor_loop, args=(conn,))
    t.daemon = True
    t.start()

    try:
        conn.sendall(b"STATUS:CONNECTED\n")
        
        buffer = ""
        while True:
            data = conn.recv(BUFFER_SIZE)
            if not data:
                break
            
            buffer += data.decode("utf-8")
            
            while "\n" in buffer:
                line, buffer = buffer.split("\n", 1)
                if line.strip():
                    handle_command(line, conn)
                    
    except Exception as e:
        logger.error("Connection error: " + str(e))
    finally:
        conn.close()
        logger.info("Closed connection from " + str(addr))

def main():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    
    try:
        server.bind(("0.0.0.0", PORT))
        server.listen(1)
        logger.info("EV3 TCP Listener running on port " + str(PORT))
        
        while True:
            try:
                conn, addr = server.accept()
                t = threading.Thread(target=client_handler, args=(conn, addr))
                t.daemon = True
                t.start()
            except KeyboardInterrupt:
                break
            except Exception as e:
                logger.error("Server error: " + str(e))
                
    finally:
        server.close()

if __name__ == "__main__":
    main()
