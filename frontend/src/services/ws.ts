type Handler = (msg: any) => void

class ELBSocket {
  private ws: WebSocket | null = null
  private handlers: Map<string, Handler[]> = new Map()
  private reconnectTimer: any = null
  private _sessionId = ''
  private _token = ''

  connect(sessionId: string, token: string): Promise<void> {
    this._sessionId = sessionId
    this._token = token
    const proto = location.protocol === 'https:' ? 'wss' : 'ws'
    return new Promise((resolve, reject) => {
      this.ws = new WebSocket(`${proto}://${location.host}/api/v1/ws/chat/${sessionId}`)
      this.ws.onopen = () => { this.send({ type: 'auth', token }); resolve() }
      this.ws.onmessage = (e) => {
        try {
          const msg = JSON.parse(e.data)
          ;(this.handlers.get(msg.type) || []).forEach(h => h(msg))
          ;(this.handlers.get('*') || []).forEach(h => h(msg))
        } catch {}
      }
      this.ws.onerror = reject
      this.ws.onclose = () => {
        this.reconnectTimer = setTimeout(() => this.connect(this._sessionId, this._token).catch(() => {}), 3000)
      }
    })
  }

  on(type: string, h: Handler) { this.handlers.set(type, [...(this.handlers.get(type) || []), h]) }
  off(type: string, h: Handler) { this.handlers.set(type, (this.handlers.get(type) || []).filter(x => x !== h)) }
  send(data: object) { if (this.ws?.readyState === WebSocket.OPEN) this.ws.send(JSON.stringify(data)) }
  query(text: string) { this.send({ type: 'query', query: text }) }
  clarify(term: string, answer: string) { this.send({ type: 'clarification', term, answer }) }
  disconnect() { clearTimeout(this.reconnectTimer); this.ws?.close(); this.ws = null }
  get ready() { return this.ws?.readyState === WebSocket.OPEN }
}

export const elbWS = new ELBSocket()
