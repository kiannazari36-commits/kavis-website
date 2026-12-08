// Edge Function notify-signup: e-mails the app owner as soon as a new account is created.
// Called by the database (trigger on public.profiles → private.call_job) with header x-cron-key; nobody else can call it.
// The mail goes to the owner account's own e-mail (read from auth.users, so no address in git).
// Live: Resend (RESEND_API_KEY). Local copy: Mailpit (MAILPIT_URL), like _shared/mail.ts.
import { createClient } from 'npm:@supabase/supabase-js@2';

const OWNER = '9a69763b-e12c-4e47-a993-739188d9d652';

function secretKey() {
  const legacy = Deno.env.get('SUPABASE_SERVICE_ROLE_KEY') ?? Deno.env.get('SUPABASE_SECRET_KEY');
  if (legacy) return legacy;
  const keys = JSON.parse(Deno.env.get('SUPABASE_SECRET_KEYS') ?? '{}') as Record<string, string>;
  return Object.values(keys)[0] ?? '';
}

const json = (b: unknown, status = 200) => Response.json(b, { status });
const esc = (s: string) => s.replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);

async function send(to: string, subject: string, text: string) {
  const from = Deno.env.get('MAIL_FROM') ?? 'Kavis Study <kod@kavis.study>';
  const html = `<div style="font-family:Helvetica,Arial,sans-serif;font-size:15px;line-height:1.6;color:#2A2420">${esc(text).replace(/\n/g, '<br>')}</div>`;
  const key = Deno.env.get('RESEND_API_KEY');
  if (key) {
    const r = await fetch('https://api.resend.com/emails', {
      method: 'POST',
      headers: { Authorization: `Bearer ${key}`, 'Content-Type': 'application/json' },
      body: JSON.stringify({ from, to: [to], subject, html, text }),
    });
    if (!r.ok) throw new Error(`resend ${r.status}: ${await r.text()}`);
    return;
  }
  const mailpit = Deno.env.get('MAILPIT_URL');
  if (!mailpit) throw new Error('no email service');
  const m = from.match(/^(.*)<(.+)>$/);
  const r = await fetch(`${mailpit.replace(/\/$/, '')}/api/v1/send`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ From: { Email: m ? m[2] : from, Name: m ? m[1].trim() : '' }, To: [{ Email: to }], Subject: subject, HTML: html, Text: text }),
  });
  if (!r.ok) throw new Error(`mailpit ${r.status}: ${await r.text()}`);
}

Deno.serve(async (req) => {
  if (req.method !== 'POST') return json({ error: 'method' }, 405);
  const db = createClient(Deno.env.get('SUPABASE_URL')!, secretKey(), { auth: { persistSession: false } });
  const { data: ok } = await db.rpc('check_cron_key', { key: req.headers.get('x-cron-key') ?? '' });
  if (ok !== true) return json({ error: 'key' }, 401);

  const { user_id } = await req.json().catch(() => ({}));
  if (typeof user_id !== 'string') return json({ error: 'user_id' }, 400);

  const owner = (Deno.env.get('ADMIN_USER_IDS') ?? OWNER).split(',')[0].trim();
  const [{ data: who }, { data: me }, { count }] = await Promise.all([
    db.auth.admin.getUserById(user_id),
    db.auth.admin.getUserById(owner),
    db.from('profiles').select('id', { count: 'exact', head: true }),
  ]);
  const to = me?.user?.email;
  if (!to) return json({ error: 'no owner email' }, 500);
  const u = who?.user;
  const provider = (u?.app_metadata?.provider as string | undefined) ?? '?';
  const time = new Date(u?.created_at ?? Date.now()).toLocaleString('tr-TR', { timeZone: 'Europe/Istanbul' });

  const text = `Yeni kullanıcı kaydoldu.\n\nE-posta: ${u?.email ?? '(yok)'}\nGiriş türü: ${provider}\nZaman: ${time}\nToplam hesap: ${count ?? '?'}\n\nAyrıntılar: https://kavis.study/admin`;
  try {
    await send(to, `Kavis Study · Yeni kullanıcı (${count ?? '?'})`, text);
  } catch (e) {
    console.error(String(e));
    return json({ error: 'mail' }, 502);
  }
  return json({ ok: true });
});
