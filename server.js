import crypto from "node:crypto";
import path from "node:path";
import { fileURLToPath } from "node:url";
import cookieParser from "cookie-parser";
import express from "express";

const app = express();
const port = Number(process.env.NODE_PORT || 3000);
const fastApiUrl = process.env.FASTAPI_URL || "http://127.0.0.1:8000";
const users = new Map();
const sessions = new Map();

app.use(express.json());
app.use(cookieParser());

function currentUser(req) {
  const username = sessions.get(req.cookies.trek_session);
  return username ? users.get(username) : null;
}

function publicUser(user) {
  if (!user) return null;
  return {
    username: user.username,
    name: user.name,
    email: user.email,
    enquiries: user.enquiries,
  };
}

async function proxyFastApi(req, res, endpoint) {
  try {
    const query = new URLSearchParams(req.query).toString();
    const response = await fetch(`${fastApiUrl}${endpoint}${query ? `?${query}` : ""}`);
    const data = await response.json();
    res.status(response.status).json(data);
  } catch {
    res.status(503).json({ error: "The recommendation service is unavailable." });
  }
}

app.get("/api/health", async (req, res) => {
  try {
    const response = await fetch(`${fastApiUrl}/health`);
    res.json({ node: "ok", fastapi: response.ok ? "ok" : "error" });
  } catch {
    res.status(503).json({ node: "ok", fastapi: "unavailable" });
  }
});

app.get("/api/treks", (req, res) => proxyFastApi(req, res, "/api/treks"));
app.get("/api/collections", (req, res) => proxyFastApi(req, res, "/api/collections"));
app.get("/api/treks/:slug", (req, res) =>
  proxyFastApi(req, res, `/api/treks/${encodeURIComponent(req.params.slug)}`),
);

app.get("/api/auth/me", (req, res) => {
  res.json({ user: publicUser(currentUser(req)) });
});

app.post("/api/auth/login", (req, res) => {
  const username = String(req.body.username || "").trim().toLowerCase();
  const name = String(req.body.name || "").trim();
  const email = String(req.body.email || "").trim();

  if (!username || !name || !email) {
    return res.status(400).json({ error: "Username, name, and email are required." });
  }

  const user = users.get(username) || { username, enquiries: [] };
  Object.assign(user, { name, email });
  users.set(username, user);

  const sessionId = crypto.randomUUID();
  sessions.set(sessionId, username);
  res.cookie("trek_session", sessionId, {
    httpOnly: true,
    sameSite: "lax",
    maxAge: 1000 * 60 * 60 * 24 * 7,
  });
  res.json({ user: publicUser(user) });
});

app.post("/api/auth/logout", (req, res) => {
  if (req.cookies.trek_session) sessions.delete(req.cookies.trek_session);
  res.clearCookie("trek_session");
  res.json({ ok: true });
});

app.post("/api/enquiries", (req, res) => {
  const user = currentUser(req);
  if (!user) return res.status(401).json({ error: "Login to save a trip enquiry." });

  const enquiry = {
    id: crypto.randomUUID(),
    trekSlug: String(req.body.trekSlug || ""),
    trekName: String(req.body.trekName || "Selected trek"),
    month: String(req.body.month || ""),
    notes: String(req.body.notes || ""),
    createdAt: new Date().toISOString(),
  };
  user.enquiries.unshift(enquiry);
  res.status(201).json({ enquiry, user: publicUser(user) });
});

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const distPath = path.join(__dirname, "dist");
app.use(express.static(distPath));
app.get(/.*/, (req, res, next) => {
  if (req.path.startsWith("/api")) return next();
  res.sendFile(path.join(distPath, "index.html"));
});

app.listen(port, () => {
  console.log(`Node API running at http://localhost:${port}`);
});
