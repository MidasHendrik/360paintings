import http from 'node:http';
import { WebSocketServer } from 'ws';
import { relay } from '../lib/relay.js';
const server = http.createServer((q, r) => { r.statusCode = 426; r.end('WebSocket'); });
relay(new WebSocketServer({ server, maxPayload: 16384 }));
export default server;
