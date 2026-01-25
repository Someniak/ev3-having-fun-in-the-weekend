import { useCallback, useEffect, useRef, useState } from 'react'

/**
 * WebSocket hook for real-time communication with the backend.
 */
export function useWebSocket(url = '/ws') {
    const wsRef = useRef(null)
    const [isConnected, setIsConnected] = useState(false)
    const [lastMessage, setLastMessage] = useState(null)
    const [messages, setMessages] = useState([])
    const reconnectTimeoutRef = useRef(null)

    const connect = useCallback(() => {
        try {
            const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
            const wsUrl = url.startsWith('/')
                ? `${protocol}//${window.location.host}${url}`
                : url

            wsRef.current = new WebSocket(wsUrl)

            wsRef.current.onopen = () => {
                setIsConnected(true)
                console.log('WebSocket connected')
            }

            wsRef.current.onclose = () => {
                setIsConnected(false)
                console.log('WebSocket disconnected')
                // Auto-reconnect after 3 seconds
                reconnectTimeoutRef.current = setTimeout(connect, 3000)
            }

            wsRef.current.onerror = (error) => {
                console.error('WebSocket error:', error)
            }

            wsRef.current.onmessage = (event) => {
                try {
                    const message = JSON.parse(event.data)
                    setLastMessage(message)
                    setMessages(prev => [...prev.slice(-99), message])
                } catch (e) {
                    console.error('Failed to parse message:', e)
                }
            }
        } catch (error) {
            console.error('Failed to connect:', error)
        }
    }, [url])

    const disconnect = useCallback(() => {
        if (reconnectTimeoutRef.current) {
            clearTimeout(reconnectTimeoutRef.current)
        }
        if (wsRef.current) {
            wsRef.current.close()
            wsRef.current = null
        }
    }, [])

    const sendCommand = useCallback((action, params = {}) => {
        if (wsRef.current?.readyState === WebSocket.OPEN) {
            const message = {
                type: 'command',
                payload: { action, params },
            }
            wsRef.current.send(JSON.stringify(message))
        }
    }, [])

    const sendMessage = useCallback((type, payload) => {
        if (wsRef.current?.readyState === WebSocket.OPEN) {
            wsRef.current.send(JSON.stringify({ type, payload }))
        }
    }, [])

    useEffect(() => {
        connect()
        return () => disconnect()
    }, [connect, disconnect])

    return {
        isConnected,
        lastMessage,
        messages,
        sendCommand,
        sendMessage,
        connect,
        disconnect,
    }
}
