# EV3 Firmware Setup (TCP/LAN)

For controlling the EV3 over Ethernet/WiFi/USB-Network via `ev3dev`.

## Usage

1.  **Copy Script**:
    ```bash
    scp firmware/ev3_listener.py robot@ev3dev.local:/home/robot/
    ```

2.  **Run on EV3**:
    ```bash
    ssh robot@ev3dev.local
    chmod +x ev3_listener.py
    python3 ev3_listener.py
    ```
    
    It will start listening on port **9999**.

3.  **Connect in App**:
    Enter the EV3's IP address (e.g., `192.168.2.3`) in the dashboard and click Connect.
