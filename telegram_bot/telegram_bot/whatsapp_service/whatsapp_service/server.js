import 'dotenv/config';
import express from 'express';
import fs from 'fs';
import path from 'path';
import pino from 'pino';
import makeWASocket, {
  useMultiFileAuthState,
  DisconnectReason
} from '@whiskeysockets/baileys';

const app = express();
app.use(express.json());

const PORT = process.env.PORT || 3000;
const SECRET = process.env.CONTROL_SECRET || '';
const AUTH_DIR = './auth_info';

let sock = null;
let connected = false;

app.use((req, res, next) => {
  if (!SECRET || req.headers['x-control-secret'] !== SECRET) {
    return res.status(401).json({ error: 'Unauthorized' });
  }
  next();
});

async function startWhatsApp(phone) {
  fs.mkdirSync(AUTH_DIR, { recursive: true });

  const { state, saveCreds } =
    await useMultiFileAuthState(AUTH_DIR);

  sock = makeWASocket({
    auth: state,
    logger: pino({ level: 'silent' }),
    printQRInTerminal: false,
    browser: ['XMAHI BABY', 'Chrome', '1.0.0']
  });

  sock.ev.on('creds.update', saveCreds);

  sock.ev.on('connection.update', ({ connection, lastDisconnect }) => {
    if (connection === 'open') {
      connected = true;
      console.log('WhatsApp Connected');
    }

    if (connection === 'close') {
      connected = false;
      const code = lastDisconnect?.error?.output?.statusCode;

      if (code !== DisconnectReason.loggedOut) {
        setTimeout(() => startWhatsApp(), 5000);
      }
    }
  });

  if (phone && !state.creds.registered) {
    const code = await sock.requestPairingCode(phone);
    return { message: `Pairing Code: ${code}` };
  }

  return { message: 'WhatsApp connection started.' };
}

app.get('/status', (req, res) => {
  res.json({ connected });
});

app.post('/pair', async (req, res) => {
  try {
    const phone = String(req.body.phone || '').replace(/\D/g, '');

    if (phone.length < 10) {
      return res.status(400).json({ message: 'Invalid phone number' });
    }

    res.json(await startWhatsApp(phone));
  } catch (error) {
    res.status(500).json({ message: error.message });
  }
});

app.post('/connect', async (req, res) => {
  try {
    res.json(await startWhatsApp());
  } catch (error) {
    res.status(500).json({ message: error.message });
  }
});

app.post('/send', async (req, res) => {
  try {
    if (!sock || !connected) {
      return res.status(409).json({ message: 'WhatsApp not connected' });
    }

    const phone = String(req.body.phone || '').replace(/\D/g, '');
    const message = String(req.body.text || '').trim();

    if (!phone || !message) {
      return res.status(400).json({ message: 'Phone and message required' });
    }

    await sock.sendMessage(`${phone}@s.whatsapp.net`, {
      text: message
    });

    res.json({ message: 'Message sent.' });
  } catch (error) {
    res.status(500).json({ message: error.message });
  }
});

app.post('/disconnect', async (req, res) => {
  try {
    if (sock) await sock.logout();
    sock = null;
    connected = false;

    res.json({ message: 'WhatsApp disconnected.' });
  } catch (error) {
    res.status(500).json({ message: error.message });
  }
});

app.listen(PORT, () => {
  console.log(`XMAHI BABY running on port ${PORT}`);
});
