import { Routes, Route, NavLink } from 'react-router-dom'
import { useWebSocket } from './hooks/useWebSocket'
import Dashboard from './components/Dashboard'
import IOConfig from './components/IOConfig'
import CodeEditor from './components/CodeEditor'
import './App.css'

function App() {
    const { isConnected, lastMessage, messages, sendCommand } = useWebSocket()

    return (
        <div className="app">
            <header className="app-header">
                <div className="container flex items-center justify-between">
                    <div className="logo">
                        <span className="logo-icon">🤖</span>
                        <span className="logo-text">Mindstorms Control</span>
                    </div>

                    <nav className="nav">
                        <NavLink to="/" className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}>
                            Dashboard
                        </NavLink>
                        <NavLink to="/io-config" className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}>
                            I/O Config
                        </NavLink>
                        <NavLink to="/code" className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}>
                            Code Editor
                        </NavLink>
                    </nav>

                    <div className="connection-status">
                        <span className={`status-dot ${isConnected ? 'connected' : 'disconnected'}`}></span>
                        <span className="status-text">{isConnected ? 'Connected' : 'Disconnected'}</span>
                    </div>
                </div>
            </header>

            <main className="app-main">
                <Routes>
                    <Route
                        path="/"
                        element={
                            <Dashboard
                                isConnected={isConnected}
                                lastMessage={lastMessage}
                                messages={messages}
                                sendCommand={sendCommand}
                            />
                        }
                    />
                    <Route
                        path="/io-config"
                        element={<IOConfig sendCommand={sendCommand} />}
                    />
                    <Route
                        path="/code"
                        element={
                            <CodeEditor
                                messages={messages}
                                sendCommand={sendCommand}
                            />
                        }
                    />
                </Routes>
            </main>
        </div>
    )
}

export default App
