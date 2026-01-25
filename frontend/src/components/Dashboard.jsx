import { useState, useEffect } from 'react'
import './Dashboard.css'

function Dashboard({ isConnected, lastMessage, messages, sendCommand }) {
    const [serialPorts, setSerialPorts] = useState([])
    const [selectedPort, setSelectedPort] = useState('')
    const [serialConnected, setSerialConnected] = useState(false)
    const [sensorReadings, setSensorReadings] = useState({})
    const [motorStatus, setMotorStatus] = useState({})
    const [connectionMode, setConnectionMode] = useState('serial') // 'serial' or 'network'

    // Fetch available serial ports
    useEffect(() => {
        if (connectionMode === 'serial') {
            fetch('/api/serial/ports')
                .then(res => res.json())
                .then(ports => setSerialPorts(ports))
                .catch(err => console.error('Failed to fetch ports:', err))
        }
    }, [connectionMode])

    // Process WebSocket messages
    useEffect(() => {
        if (!lastMessage) return

        switch (lastMessage.type) {
            case 'sensor_update':
                setSensorReadings(prev => ({
                    ...prev,
                    [lastMessage.payload.port]: lastMessage.payload
                }))
                break
            case 'motor_status':
                setMotorStatus(prev => ({
                    ...prev,
                    [lastMessage.payload.port]: lastMessage.payload
                }))
                break
            case 'connection_status':
                setSerialConnected(lastMessage.payload.connected)
                break
        }
    }, [lastMessage])

    const handleConnect = async () => {
        if (selectedPort) {
            sendCommand('connect', { port: selectedPort })
        }
    }

    const handleDisconnect = () => {
        sendCommand('disconnect')
    }

    const handleMockMode = () => {
        sendCommand('enable_mock')
    }

    // Helper to switch modes
    const switchMode = (mode) => {
        setConnectionMode(mode)
        if (mode === 'network') {
            setSelectedPort('192.168.2.3')
        } else {
            setSelectedPort('')
        }
    }

    return (
        <div className="container">
            <div className="page-header">
                <h1 className="page-title">Dashboard</h1>
                <p className="page-subtitle">Monitor and control your LEGO Mindstorms</p>
            </div>

            <div className="dashboard-grid">
                {/* Connection Card */}
                <div className="card connection-card">
                    <div className="card-header">
                        <h3 className="card-title">🔌 Connection</h3>
                        <span className={`status-badge ${serialConnected ? 'connected' : ''}`}>
                            {serialConnected ? 'Connected' : 'Disconnected'}
                        </span>
                    </div>

                    <div className="connection-controls">
                        <div className="form-group">
                            <label className="form-label">Connection Type</label>
                            <div className="connection-tabs">
                                <button
                                    className={`tab-btn ${connectionMode === 'serial' ? 'active' : ''}`}
                                    onClick={() => switchMode('serial')}
                                >
                                    Serial Port
                                </button>
                                <button
                                    className={`tab-btn ${connectionMode === 'network' ? 'active' : ''}`}
                                    onClick={() => switchMode('network')}
                                >
                                    Network (IP)
                                </button>
                            </div>

                            {connectionMode === 'network' ? (
                                <input
                                    type="text"
                                    className="input-text"
                                    placeholder="Enter EV3 IP (e.g. 192.168.2.3)"
                                    value={selectedPort}
                                    onChange={e => setSelectedPort(e.target.value)}
                                    disabled={serialConnected}
                                />
                            ) : (
                                <select
                                    className="select"
                                    value={selectedPort}
                                    onChange={e => setSelectedPort(e.target.value)}
                                    disabled={serialConnected}
                                >
                                    <option value="">Select a port...</option>
                                    {serialPorts.map(port => (
                                        <option key={port.device} value={port.device}>
                                            {port.device} - {port.description}
                                        </option>
                                    ))}
                                </select>
                            )}
                        </div>

                        <div className="button-group">
                            {!serialConnected ? (
                                <>
                                    <button
                                        className="btn btn-primary"
                                        onClick={handleConnect}
                                        disabled={!selectedPort}
                                    >
                                        Connect
                                    </button>
                                    <button
                                        className="btn btn-secondary"
                                        onClick={handleMockMode}
                                    >
                                        Mock Mode
                                    </button>
                                </>
                            ) : (
                                <button
                                    className="btn btn-danger"
                                    onClick={handleDisconnect}
                                >
                                    Disconnect
                                </button>
                            )}
                        </div>
                    </div>
                </div>

                {/* Sensors Card */}
                <div className="card sensors-card">
                    <div className="card-header">
                        <h3 className="card-title">📡 Sensor Readings</h3>
                    </div>

                    <div className="sensor-grid">
                        {['1', '2', '3', '4'].map(port => {
                            const reading = sensorReadings[port]
                            return (
                                <div key={port} className="sensor-item">
                                    <div className="sensor-port">Port {port}</div>
                                    <div className="sensor-value">
                                        {reading ? reading.value : '--'}
                                    </div>
                                    <div className="sensor-type">
                                        {reading?.sensor_type || 'Not configured'}
                                    </div>
                                </div>
                            )
                        })}
                    </div>
                </div>

                {/* Motors Card */}
                <div className="card motors-card">
                    <div className="card-header">
                        <h3 className="card-title">⚙️ Motor Status</h3>
                    </div>

                    <div className="motor-grid">
                        {['A', 'B', 'C', 'D'].map(port => {
                            const status = motorStatus[port]
                            return (
                                <div key={port} className="motor-item">
                                    <div className="motor-port">Motor {port}</div>
                                    <div className={`motor-indicator ${status?.is_running ? 'running' : ''}`}>
                                        {status?.is_running ? '🔄' : '⏹️'}
                                    </div>
                                    <div className="motor-speed">
                                        Speed: {status?.speed || 0}
                                    </div>
                                </div>
                            )
                        })}
                    </div>
                </div>

                {/* Activity Log */}
                <div className="card activity-card">
                    <div className="card-header">
                        <h3 className="card-title">📋 Activity Log</h3>
                    </div>

                    <div className="activity-log">
                        {messages.slice(-10).reverse().map((msg, idx) => (
                            <div key={idx} className={`log-entry log-${msg.type}`}>
                                <span className="log-type">{msg.type}</span>
                                <span className="log-content">
                                    {JSON.stringify(msg.payload).slice(0, 60)}
                                </span>
                            </div>
                        ))}
                        {messages.length === 0 && (
                            <div className="log-empty">No activity yet</div>
                        )}
                    </div>
                </div>
            </div>
        </div>
    )
}

export default Dashboard
