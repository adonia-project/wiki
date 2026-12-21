// Send stdin to the Takeru Letta agent in a new conversation; print the reply, log tokens.
import fs from "fs";
const agent = "agent-f6a113c8-fff0-4942-9905-3d8ccc8b4250";
const key = process.env.LETTA_API_KEY;
const api = "https://api.letta.com/v1";
const headers = { Authorization: `Bearer ${key}`, "Content-Type": "application/json" };
const post = async (url, body) => {
  const r = await fetch(api + url, { method: "POST", headers, body: JSON.stringify(body), signal: AbortSignal.timeout(600000) });
  const text = await r.text();
  if (!r.ok) throw new Error(`HTTP ${r.status}: ${text.slice(0, 400)}`);
  return text;
};
const content = fs.readFileSync(0, "utf8").trim();
// The user watches this conversation in Letta; set LETTA_CONV to use another.
const conv = process.env.LETTA_CONV || "conv-47f8f569-99b0-42f2-8359-c8e8edc7e8ca";
const raw = await post(`/conversations/${conv}/messages`, { messages: [{ role: "user", content }] });
let reply = "", usage = {}, other = [];
for (const line of raw.split("\n")) {
  if (!line.startsWith("data:")) continue;
  let e; try { e = JSON.parse(line.slice(5)); } catch { continue; }
  if (e.message_type === "assistant_message")
    reply += typeof e.content === "string" ? e.content : e.content.map(p => p.text || "").join("");
  else if (e.message_type === "usage_statistics") usage = e;
  else if (e.message_type !== "reasoning_message" && e.message_type !== "ping") other.push(e);
}
fs.appendFileSync(new URL("letta-usage.log", import.meta.url), `${new Date().toISOString()} ${conv} in=${usage.prompt_tokens} out=${usage.completion_tokens}\n`);
if (!reply) { console.error("No reply. " + JSON.stringify(other).slice(0, 800) + raw.slice(0, 300)); process.exit(1); }
console.log(reply);
