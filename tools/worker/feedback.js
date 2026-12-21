// 島嶼善行 feedback form -> email (Cloudflare Worker, Email Service binding SEB; TO must be a verified destination)
const ORIGINS = ["https://twislandgood.org", "https://www.twislandgood.org"];
const FROM = "feedback@twislandgood.org", TO = "twislandgood@gmail.com";
const KINDS = ["網站建議", "資料有誤", "推薦新團體", "其他"];
const clean = (v, n) => String(v ?? "").replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f\u007f]/g, "").trim().slice(0, n);
const oneLine = (v, n) => clean(v, n).replace(/[\r\n]+/g, " ");
export default {
  async fetch(req, env) {
    const origin = req.headers.get("Origin") || "";
    const ok = ORIGINS.includes(origin);
    const cors = { "Access-Control-Allow-Origin": ok ? origin : ORIGINS[0], "Access-Control-Allow-Methods": "POST, OPTIONS",
      "Access-Control-Allow-Headers": "Content-Type", "Access-Control-Max-Age": "86400", "Vary": "Origin" };
    const reply = (body, status = 200) => new Response(body, { status, headers: cors });
    if (req.method === "OPTIONS") return reply(null, 204);
    if (req.method !== "POST" || !ok) return reply("forbidden", 403);
    if (Number(req.headers.get("Content-Length") || 0) > 20000) return reply("too large", 413);
    let d; try { d = await req.json(); } catch { return reply("bad request", 400); }
    if (d.website) return reply("ok");                      // honeypot: bots fill hidden field
    const msg = clean(d.msg, 3000);
    if (msg.length < 2) return reply("empty", 400);
    const kind = KINDS.includes(d.kind) ? d.kind : "其他";
    const org = oneLine(d.org, 80), page = oneLine(d.page, 300);
    let email = oneLine(d.email, 200);
    if (email && !/^[^\s@<>"]+@[^\s@<>"]+\.[^\s@<>"]+$/.test(email)) email = "";
    const text = `類型：${kind}\n相關團體：${org || "（未填）"}\n回覆 Email：${email || "（未填）"}\n來自頁面：${page}\n\n${msg}\n\n---\n由 twislandgood.org 意見表單送出（IP 國家：${req.cf?.country || "?"}）`;
    const subject = `[島嶼善行意見] ${kind}${org ? "｜" + org : ""}`;
    try { await env.SEB.send({ from: { email: FROM, name: "島嶼善行網站" }, to: TO, subject, text, ...(email ? { replyTo: email } : {}) }); }
    catch (e) { console.log("send failed", e?.code || String(e)); return reply("send failed", 502); }
    return reply("ok");
  },
};
