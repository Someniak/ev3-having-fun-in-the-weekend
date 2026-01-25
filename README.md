# Edward Ideetje - LEGO Mindstorms Control Platform

A modern web-based platform for programming and controlling LEGO Mindstorms EV3 robots. This system allows you to write Python code, monitor sensors in real-time, and control motors remotely via a beautiful web interface.

## System Architecture

The system consists of two main parts:
1.  **The Device (Robot)**: An EV3 Brick running the `ev3dev` operating system and a Python listener script.
2.  **The Host (Computer)**: A computer running the web application (Backend + Frontend) that connects to the robot over WiFi.

```
[ Web Browser ] <-> [ React Frontend ] <-> [ FastAPI Backend ] <--- TCP/Network ---> [ EV3 Robot ]
     (PC)               (PC)                   (PC)                                  (Device)
```

---

## Part 1: Device Setup (The Robot)

This section explains how to set up your LEGO Mindstorms EV3 brick. You need a MicroSD card and a compatible WiFi dongle (or USB cable for tethering).

### 1. Install ev3dev OS
1.  Download the latest **ev3dev-stretch** image from [ev3dev.org](https://www.ev3dev.org/downloads/).
2.  Flash the image to a MicroSD card using a tool like [Etcher](https://www.balena.io/etcher/).
3.  Insert the SD card into the EV3 and turn it on. It will take a few minutes to boot.

### 2. Connect to Network
1.  On the EV3 menu, go to **Wireless and Networks** > **Wi-Fi**.
2.  Enable Wi-Fi and connect to your local network.
3.  Note down the **IP Address** displayed at the top of the EV3 screen (e.g., `192.168.1.100`).

### 3. Install the Listener Script
You need to copy the `ev3_listener.py` script to the robot. You can use `scp` (Secure Copy) from your computer's terminal.

**Default Credentials:**
-   **User:** `robot`
-   **Password:** `maker`

Run this command from the `edward-ideetje` project root on your computer:

```bash
# Replace <EV3_IP_ADDRESS> with your robot's actual IP
scp firmware/ev3_listener.py robot@<EV3_IP_ADDRESS>:/home/robot/
```

### 4. Run the Listener
SSH into the robot to start the listener:

```bash
ssh robot@<EV3_IP_ADDRESS>
# Password: maker

# Start the listener manually
python3 /home/robot/ev3_listener.py
```

You should see: `EV3 TCP Listener running on port 9999`.

### 5. (Optional) Auto-start on Boot
To make the robot "foolproof", set up the script to run automatically when the robot turns on.

1.  SSH into the robot.
2.  Create a systemd service file:
    ```bash
    sudo nano /etc/systemd/system/ev3-listener.service
    ```
    (Password is `maker`)
3.  Paste the following content:
    ```ini
    [Unit]
    Description=EV3 TCP Listener Service
    After=network.target

    [Service]
    ExecStart=/usr/bin/python3 /home/robot/ev3_listener.py
    WorkingDirectory=/home/robot
    StandardOutput=inherit
    StandardError=inherit
    Restart=always
    User=robot

    [Install]
    WantedBy=multi-user.target
    ```
4.  Save and exit (Ctrl+O, Enter, Ctrl+X).
5.  Enable and start the service:
    ```bash
    sudo systemctl enable ev3-listener.service
    sudo systemctl start ev3-listener.service
    ```

The robot is now ready! It will automatically listen for connections on port 9999 whenever it is turned on and connected to the network.

---

## Part 2: Host Setup (The Computer)

This section explains how to run the control software on your Mac or PC.

### Prerequisites
-   **Python 3.11+** installed.
-   **Node.js** and **npm** installed.

### 1. Backend Setup
The backend handles the communication with the robot.

1.  Open a terminal and navigate to the `backend` folder:
    ```bash
    cd backend
    ```
2.  Create a virtual environment:
    ```bash
    python -m venv .venv
    ```
3.  Activate the environment:
    -   **Mac/Linux:** `source .venv/bin/activate`
    -   **Windows:** `.venv\Scripts\activate`
4.  Install dependencies:
    ```bash
    pip install -e ".[dev]"
    ```
5.  Start the backend server:
    ```bash
    fastapi dev app/main.py
    # OR
    uvicorn app.main:app --reload --port 8000
    ```

### 2. Frontend Setup
The frontend provides the user interface.

1.  Open a **new terminal window**.
2.  Navigate to the `frontend` folder:
    ```bash
    cd frontend
    ```
3.  Install dependencies:
    ```bash
    npm install
    ```
4.  Start the development server:
    ```bash
    npm run dev
    ```

---

## Usage Guide

1.  Make sure the **Robot** is ON and connected to WiFi.
2.  Make sure **Backend** and **Frontend** are running on your computer.
3.  Open your browser and go to `http://localhost:5173`.
4.  In the connection panel (top right or settings):
    -   Enter the **IP Address** of the EV3 (e.g., `192.168.1.100`).
    -   Click **Connect**.
5.  Once connected, you will see real-time sensor data.
6.  Go to the **Code** tab to write Python scripts and upload them to the robot.

### Troubleshooting
-   **Connection Refused**: Check if the EV3 is on the same network. Try `ping <IP_ADDRESS>` from your computer. Ensure `ev3_listener.py` is running on the robot.
-   **Dependencies Error**: Ensure you are running Python 3.11 or newer.
-   **Mock Mode**: If you don't have a robot, you can enable "Mock Mode" in the API (`POST /api/serial/mock`) to simulate a connected device.
