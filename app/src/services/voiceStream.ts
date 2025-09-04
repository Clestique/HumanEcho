import { WS_BASE_URL } from '../config/api';

export type TranscriptEvent =
  | { type: 'start'; sessionId?: string }
  | { type: 'partial'; text: string }
  | { type: 'final'; text: string }
  | { type: 'stop' };

export class VoiceStreamClient {
  private socket?: WebSocket;
  private url: string;
  private isOpen: boolean = false;
  private pendingQueue: TranscriptEvent[] = [];

  constructor(pathOrAbsolute?: string) {
    const defaultPath = '/v1/chat/stream';
    const target = pathOrAbsolute || defaultPath;
    if (target.startsWith('ws://') || target.startsWith('wss://')) {
      this.url = target;
    } else {
      this.url = `${WS_BASE_URL}${target}`;
    }
  }

  connect(onOpen?: () => void, onClose?: (code?: number, reason?: string) => void, onError?: (e: any) => void) {
    if (this.socket) return;
    try {
      this.socket = new WebSocket(this.url);
      this.socket.onopen = () => {
        this.isOpen = true;
        if (this.pendingQueue.length > 0) {
          this.pendingQueue.forEach((evt) => this._send(evt));
          this.pendingQueue = [];
        }
        onOpen && onOpen();
      };
      this.socket.onclose = (ev) => {
        this.isOpen = false;
        onClose && onClose(ev.code, ev.reason);
        this.socket = undefined;
      };
      this.socket.onerror = (ev) => {
        onError && onError(ev);
      };
    } catch (e) {
      onError && onError(e);
    }
  }

  private _send(event: TranscriptEvent) {
    if (!this.socket || !this.isOpen) return;
    try {
      this.socket.send(JSON.stringify(event));
    } catch {}
  }

  send(event: TranscriptEvent) {
    if (!this.isOpen) {
      this.pendingQueue.push(event);
      return;
    }
    this._send(event);
  }

  close() {
    try {
      this.socket?.close();
    } catch {}
  }
}

export default VoiceStreamClient;