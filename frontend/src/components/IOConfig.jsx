import { useState, useEffect } from 'react'
import './IOConfig.css'

const SENSOR_TYPES = [
    { value: 'touch', label: 'Touch Sensor', icon: '👆' },
    { value: 'color', label: 'Color Sensor', icon: '🌈' },
    { value: 'ultrasonic', label: 'Ultrasonic Sensor', icon: '📏' },
    { value: 'gyro', label: 'Gyro Sensor', icon: '🔄' },
    { value: 'infrared', label: 'Infrared Sensor', icon: '📡' },
]

const MOTOR_TYPES = [
    { value: 'large', label: 'Large Motor', icon: '⚙️' },
    { value: 'medium', label: 'Medium Motor', icon: '🔧' },
]

function IOConfig({ sendCommand }) {
    const [config, setConfig] = useState(null)
    const [loading, setLoading] = useState(true)
    const [saving, setSaving] = useState(false)

    useEffect(() => {
        fetchConfig()
    }, [])

    const fetchConfig = async () => {
        try {
            const res = await fetch('/api/io/config')
            const data = await res.json()
            setConfig(data)
        } catch (err) {
            console.error('Failed to fetch config:', err)
        } finally {
            setLoading(false)
        }
    }

    const updatePort = (portId, field, value) => {
        setConfig(prev => ({
            ...prev,
            ports: prev.ports.map(p =>
                p.port === portId ? { ...p, [field]: value } : p
            )
        }))
    }

    const saveConfig = async () => {
        setSaving(true)
        try {
            await fetch('/api/io/config', {
                method: 'PUT',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(config)
            })
        } catch (err) {
            console.error('Failed to save config:', err)
        } finally {
            setSaving(false)
        }
    }

    const resetConfig = async () => {
        setLoading(true)
        try {
            const res = await fetch('/api/io/config/reset', { method: 'POST' })
            const data = await res.json()
            setConfig(data)
        } catch (err) {
            console.error('Failed to reset config:', err)
        } finally {
            setLoading(false)
        }
    }

    if (loading) {
        return (
            <div className="container">
                <div className="loading">Loading configuration...</div>
            </div>
        )
    }

    const motorPorts = config?.ports.filter(p => p.type === 'motor') || []
    const sensorPorts = config?.ports.filter(p => p.type === 'sensor') || []

    return (
        <div className="container">
            <div className="page-header flex justify-between items-center">
                <div>
                    <h1 className="page-title">I/O Configuration</h1>
                    <p className="page-subtitle">Configure motors and sensors for your Mindstorms</p>
                </div>
                <div className="button-group">
                    <button className="btn btn-secondary" onClick={resetConfig}>
                        Reset to Default
                    </button>
                    <button
                        className="btn btn-primary"
                        onClick={saveConfig}
                        disabled={saving}
                    >
                        {saving ? 'Saving...' : 'Save Configuration'}
                    </button>
                </div>
            </div>

            {/* Mindstorms Visual */}
            <div className="brick-visual">
                <div className="brick">
                    <div className="brick-header">
                        <span className="brick-title">EV3 Brick</span>
                    </div>
                    <div className="brick-screen">
                        <div className="screen-text">{config?.name || 'Default Configuration'}</div>
                    </div>
                    <div className="brick-buttons">
                        <div className="brick-button"></div>
                        <div className="brick-button main"></div>
                        <div className="brick-button"></div>
                    </div>
                </div>

                <div className="port-labels motor-labels">
                    {['A', 'B', 'C', 'D'].map(port => (
                        <div key={port} className="port-label">{port}</div>
                    ))}
                </div>

                <div className="port-labels sensor-labels">
                    {['1', '2', '3', '4'].map(port => (
                        <div key={port} className="port-label">{port}</div>
                    ))}
                </div>
            </div>

            {/* Motor Configuration */}
            <div className="config-section">
                <h2 className="section-title">⚙️ Motor Ports (A-D)</h2>
                <div className="port-grid">
                    {motorPorts.map(port => (
                        <div key={port.port} className="port-card">
                            <div className="port-header">
                                <span className="port-id">Port {port.port}</span>
                                <label className="toggle">
                                    <input
                                        type="checkbox"
                                        checked={port.enabled}
                                        onChange={e => updatePort(port.port, 'enabled', e.target.checked)}
                                    />
                                    <span className="toggle-slider"></span>
                                </label>
                            </div>

                            <div className="form-group">
                                <label className="form-label">Name</label>
                                <input
                                    className="input"
                                    type="text"
                                    value={port.name}
                                    onChange={e => updatePort(port.port, 'name', e.target.value)}
                                    placeholder="Motor name"
                                />
                            </div>

                            <div className="form-group">
                                <label className="form-label">Motor Type</label>
                                <div className="type-buttons">
                                    {MOTOR_TYPES.map(type => (
                                        <button
                                            key={type.value}
                                            className={`type-btn ${port.motor_type === type.value ? 'active' : ''}`}
                                            onClick={() => updatePort(port.port, 'motor_type', type.value)}
                                        >
                                            <span className="type-icon">{type.icon}</span>
                                            <span className="type-label">{type.label}</span>
                                        </button>
                                    ))}
                                </div>
                            </div>
                        </div>
                    ))}
                </div>
            </div>

            {/* Sensor Configuration */}
            <div className="config-section">
                <h2 className="section-title">📡 Sensor Ports (1-4)</h2>
                <div className="port-grid">
                    {sensorPorts.map(port => (
                        <div key={port.port} className="port-card">
                            <div className="port-header">
                                <span className="port-id">Port {port.port}</span>
                                <label className="toggle">
                                    <input
                                        type="checkbox"
                                        checked={port.enabled}
                                        onChange={e => updatePort(port.port, 'enabled', e.target.checked)}
                                    />
                                    <span className="toggle-slider"></span>
                                </label>
                            </div>

                            <div className="form-group">
                                <label className="form-label">Name</label>
                                <input
                                    className="input"
                                    type="text"
                                    value={port.name}
                                    onChange={e => updatePort(port.port, 'name', e.target.value)}
                                    placeholder="Sensor name"
                                />
                            </div>

                            <div className="form-group">
                                <label className="form-label">Sensor Type</label>
                                <div className="type-buttons sensor-types">
                                    {SENSOR_TYPES.map(type => (
                                        <button
                                            key={type.value}
                                            className={`type-btn ${port.sensor_type === type.value ? 'active' : ''}`}
                                            onClick={() => updatePort(port.port, 'sensor_type', type.value)}
                                        >
                                            <span className="type-icon">{type.icon}</span>
                                            <span className="type-label">{type.label}</span>
                                        </button>
                                    ))}
                                </div>
                            </div>
                        </div>
                    ))}
                </div>
            </div>
        </div>
    )
}

export default IOConfig
