// POST /api/inquire — forwards an enquiry to the studio inbox.
// Configure in Vercel → Settings → Environment Variables:
//   RESEND_API_KEY   re_...            (https://resend.com, free tier is fine)
//   INQUIRY_TO       studio@example.com  where enquiries should land
//   INQUIRY_FROM     Enquiries <site@yourdomain.com>  verified sender on Resend
// If the keys are absent the endpoint answers 503 and the site falls back to mailto.

const MAX = 6000;

function bad(res, code, error) {
  res.status(code).json({ sent: false, error });
}

module.exports = async function handler(req, res) {
  if (req.method !== "POST") {
    res.setHeader("Allow", "POST");
    return bad(res, 405, "method_not_allowed");
  }

  let body = req.body;
  if (typeof body === "string") {
    try {
      body = JSON.parse(body);
    } catch {
      return bad(res, 400, "bad_json");
    }
  }
  if (!body || typeof body !== "object") return bad(res, 400, "bad_body");

  const name = String(body.name || "").trim().slice(0, 120);
  const email = String(body.email || "").trim().slice(0, 200);
  const country = String(body.country || "").trim().slice(0, 80);
  const subject = String(body.subject || "").trim().slice(0, 160);
  const message = String(body.message || "").trim().slice(0, MAX);
  const honey = String(body.company || "").trim();

  // Bots fill hidden fields. Answer cheerfully, send nothing.
  if (honey) return res.status(200).json({ sent: true });

  if (!name || !message || !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email)) {
    return bad(res, 422, "invalid_fields");
  }

  const key = process.env.RESEND_API_KEY;
  const to = process.env.INQUIRY_TO;
  const from = process.env.INQUIRY_FROM || "Enquiries <onboarding@resend.dev>";
  if (!key || !to) return bad(res, 503, "not_configured");

  const lines = [
    `Name:    ${name}`,
    `Email:   ${email}`,
    country && `Country: ${country}`,
    `Subject: ${subject || "(none)"}`,
    "",
    message,
  ].filter(Boolean);

  try {
    const r = await fetch("https://api.resend.com/emails", {
      method: "POST",
      headers: {
        Authorization: `Bearer ${key}`,
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        from,
        to: [to],
        reply_to: email,
        subject: `Enquiry — ${subject || name}`,
        text: lines.join("\n"),
      }),
    });

    if (!r.ok) {
      const detail = await r.text();
      console.error("resend error", r.status, detail.slice(0, 400));
      return bad(res, 502, "upstream_failed");
    }
    return res.status(200).json({ sent: true });
  } catch (err) {
    console.error("inquiry send failed", err);
    return bad(res, 502, "network_failed");
  }
};
