import { useState, useEffect, useRef } from 'react'
import Editor from '@monaco-editor/react'
import './CodeEditor.css'

const DEFAULT_CODE = `# LEGO Mindstorms Python Control
# Available functions:
#   motor_run(port, speed)  - Run motor (port: A-D, speed: -100 to 100)
#   motor_stop(port)        - Stop motor
#   read_sensor(port)       - Read sensor value (port: 1-4)
#   print(message)          - Print to console
#   sleep(seconds)          - Wait (max 10 seconds)

# Example: Drive forward for 2 seconds
print("Starting motors...")
motor_run("A", 50)
motor_run("B", 50)
sleep(2)
motor_stop("A")
motor_stop("B")
print("Done!")
`

function CodeEditor({ messages, sendCommand }) {
    const [code, setCode] = useState(DEFAULT_CODE)
    const [programs, setPrograms] = useState([])
    const [selectedProgram, setSelectedProgram] = useState(null)
    const [programName, setProgramName] = useState('')
    const [isRunning, setIsRunning] = useState(false)
    const [output, setOutput] = useState([])
    const outputRef = useRef(null)

    // Fetch saved programs
    useEffect(() => {
        fetchPrograms()
    }, [])

    // Process execution output from WebSocket
    useEffect(() => {
        const executionMsgs = messages.filter(m => m.type === 'execution_output')
        if (executionMsgs.length > 0) {
            const lastMsg = executionMsgs[executionMsgs.length - 1]
            setOutput(prev => [...prev, {
                text: lastMsg.payload.line,
                time: new Date(lastMsg.payload.timestamp).toLocaleTimeString()
            }])
        }
    }, [messages])

    // Auto-scroll output
    useEffect(() => {
        if (outputRef.current) {
            outputRef.current.scrollTop = outputRef.current.scrollHeight
        }
    }, [output])

    const fetchPrograms = async () => {
        try {
            const res = await fetch('/api/programs')
            const data = await res.json()
            setPrograms(data)
        } catch (err) {
            console.error('Failed to fetch programs:', err)
        }
    }

    const handleRun = () => {
        setOutput([])
        setIsRunning(true)
        sendCommand('run_code', { code })

        // Auto-stop indicator after timeout
        setTimeout(() => setIsRunning(false), 30000)
    }

    const handleStop = () => {
        sendCommand('stop_code')
        setIsRunning(false)
    }

    const handleSave = async () => {
        if (!programName.trim()) {
            alert('Please enter a program name')
            return
        }

        try {
            if (selectedProgram) {
                await fetch(`/api/programs/${selectedProgram.id}`, {
                    method: 'PUT',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ code, name: programName })
                })
            } else {
                await fetch('/api/programs', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ name: programName, code })
                })
            }
            fetchPrograms()
        } catch (err) {
            console.error('Failed to save program:', err)
        }
    }

    const handleLoad = (program) => {
        setSelectedProgram(program)
        setCode(program.code)
        setProgramName(program.name)
    }

    const handleNew = () => {
        setSelectedProgram(null)
        setCode(DEFAULT_CODE)
        setProgramName('')
        setOutput([])
    }

    const handleDelete = async (programId) => {
        if (!confirm('Delete this program?')) return

        try {
            await fetch(`/api/programs/${programId}`, { method: 'DELETE' })
            fetchPrograms()
            if (selectedProgram?.id === programId) {
                handleNew()
            }
        } catch (err) {
            console.error('Failed to delete program:', err)
        }
    }

    return (
        <div className="container">
            <div className="page-header">
                <h1 className="page-title">Code Editor</h1>
                <p className="page-subtitle">Write and run Python code on your Mindstorms</p>
            </div>

            <div className="editor-layout">
                {/* Sidebar - Saved Programs */}
                <div className="editor-sidebar">
                    <div className="sidebar-header">
                        <h3>Saved Programs</h3>
                        <button className="btn btn-secondary btn-icon" onClick={handleNew} title="New Program">
                            +
                        </button>
                    </div>

                    <div className="program-list">
                        {programs.map(program => (
                            <div
                                key={program.id}
                                className={`program-item ${selectedProgram?.id === program.id ? 'active' : ''}`}
                                onClick={() => handleLoad(program)}
                            >
                                <span className="program-name">{program.name}</span>
                                <button
                                    className="delete-btn"
                                    onClick={(e) => { e.stopPropagation(); handleDelete(program.id); }}
                                >
                                    ×
                                </button>
                            </div>
                        ))}
                        {programs.length === 0 && (
                            <div className="no-programs">No saved programs</div>
                        )}
                    </div>
                </div>

                {/* Main Editor Area */}
                <div className="editor-main">
                    {/* Toolbar */}
                    <div className="editor-toolbar">
                        <div className="toolbar-left">
                            <input
                                className="input program-name-input"
                                type="text"
                                value={programName}
                                onChange={e => setProgramName(e.target.value)}
                                placeholder="Program name..."
                            />
                            <button className="btn btn-secondary" onClick={handleSave}>
                                💾 Save
                            </button>
                        </div>

                        <div className="toolbar-right">
                            {!isRunning ? (
                                <button className="btn btn-success" onClick={handleRun}>
                                    ▶ Run
                                </button>
                            ) : (
                                <button className="btn btn-danger" onClick={handleStop}>
                                    ⏹ Stop
                                </button>
                            )}
                        </div>
                    </div>

                    {/* Monaco Editor */}
                    <div className="monaco-container">
                        <Editor
                            height="100%"
                            language="python"
                            theme="vs-dark"
                            value={code}
                            onChange={value => setCode(value || '')}
                            options={{
                                fontSize: 14,
                                fontFamily: "'JetBrains Mono', monospace",
                                minimap: { enabled: false },
                                scrollBeyondLastLine: false,
                                automaticLayout: true,
                                tabSize: 4,
                                insertSpaces: true,
                                wordWrap: 'on',
                                lineNumbers: 'on',
                                renderLineHighlight: 'line',
                                cursorBlinking: 'smooth',
                            }}
                        />
                    </div>

                    {/* Output Console */}
                    <div className="output-panel">
                        <div className="output-header">
                            <span>📟 Output Console</span>
                            {isRunning && <span className="running-indicator">Running...</span>}
                            <button
                                className="btn btn-secondary btn-icon"
                                onClick={() => setOutput([])}
                                title="Clear"
                            >
                                🗑
                            </button>
                        </div>
                        <div className="output-content" ref={outputRef}>
                            {output.map((line, idx) => (
                                <div key={idx} className="output-line">
                                    <span className="output-time">[{line.time}]</span>
                                    <span className="output-text">{line.text}</span>
                                </div>
                            ))}
                            {output.length === 0 && (
                                <div className="output-empty">Output will appear here when you run your code...</div>
                            )}
                        </div>
                    </div>
                </div>
            </div>
        </div>
    )
}

export default CodeEditor
