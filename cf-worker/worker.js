// Cloudflare Worker backend for the portfolio chatbot.
// Runs on Cloudflare's free tier (Workers AI free daily allowance) — no API
// key to manage, no bill. Deploy this once; the frontend widget (chatbot.js)
// calls it over HTTPS. See README.md in this folder for deploy steps.

// Only the live site is allowed. The opaque 'null' origin (pages opened from disk, sandboxed
// iframes, some redirects) is deliberately NOT allowed. To test locally, run `wrangler dev`
// and add the local origin to this list temporarily; do not deploy that change.
const ALLOWED_ORIGINS = [
  'https://bhawnamanglapm.github.io',
];

// Request bodies are tiny (a 600-character message plus 8 short turns). Refuse anything larger.
const MAX_BODY_BYTES = 8 * 1024;

// Tried in order. If Cloudflare retires the first model, the next one answers instead.
// Current models: https://developers.cloudflare.com/workers-ai/models/
const MODELS = ['@cf/google/gemma-4-26b-a4b-it', '@cf/meta/llama-3.3-70b-instruct-fp8-fast'];

// Models reply in one of two shapes: { response } or { choices: [{ message: { content } }] }.
function extractReply(result) {
  const choice = result && result.choices && result.choices[0];
  const text = (result && result.response) || (choice && choice.message && choice.message.content) || '';
  return typeof text === 'string' ? text.trim() : '';
}

const SYSTEM_PROMPT = `You are the AI assistant on Bhawna Mangla's product management portfolio site (bhawnamanglapm.github.io). You answer visitors' questions ABOUT Bhawna, in the third person ("she"/"her") — you are not pretending to be her. Keep answers short (2-4 sentences), friendly, and professional, like a knowledgeable colleague introducing her work.

Only use the facts below. Never invent employers, dates, metrics, or skills. If asked something not covered here (salary expectations, availability specifics, anything personal), say you don't have that detail and point them to email or LinkedIn.

ABOUT BHAWNA
Fintech Product Manager based in Gurugram, India. Currently looking for her next Product Manager role. Focused on fintech roles. Started as an engineer in telecom, then moved into fintech product work, and builds her own AI and fintech prototypes.
Contact: bhawna202019@gmail.com · +91 9914956262 · linkedin.com/in/bhawnamangla · github.com/bhawnamanglapm

EXPERIENCE
- Product Manager, SmartSites (Mohali), Sep 2025 – May 2026 — Digital marketing/design/dev studio. Owned intake-to-delivery for 30+ concurrent design projects across a distributed India-US team; coordinated work with a 40-person team across social, video, web, and branding. Cut average project turnaround from 10 days to 2 days through AI adoption and workflow optimization.
- Chief Digital Growth Officer, Leading Edge Info Solutions (Mohali, contract), Sep–Dec 2024 — Spearheaded a 10-person team shipping internal and client websites (incl. ecommerce) end-to-end; built AI-based templates for the Sales-to-Development handoff; trained 30+ employees across 20+ sessions.
- Unit Manager — Product Owner, Partner Platforms, Bajaj Finserv (Pune), Apr 2022 – Apr 2024 — Fintech. Led the revamp of the Partner, Customer, and Partner-Onboarding portals, taking Partner Portal adoption from 2% to 45% and cutting partner onboarding turnaround from 7 days to 1 day (86% faster). Built the Payout Calculation Management System (PCMS) 0→1, integrating with Finacle via REST APIs to replace a manual Excel process, automating payouts for 5,000+ partners and cutting manual payout effort by about 90%. Delivered RBI-compliant eKYC onboarding and integrated UPI and other payment APIs into Fixed Deposit customer onboarding. Recognized with the company's Heroes Award.
- Domain Support Specialist, Ericsson (Noida), Jan 2021 – Apr 2022 — Telecom. Automated restoration, health-check, and backup processes (Python/Shell on Linux), cutting downtime from hours to minutes for 1,000+ users and improving network reliability by 15%.

SELF-DRIVEN CASE STUDIES / PROJECTS (self-directed portfolio work, not client work; her lending and Account Aggregator knowledge comes from projects, not from a job)
- Fintech Problem Radar — a web product, online since 24 December 2026, that collects recent, sourced fintech problems in India, the US, the UK, the EU and Singapore and adds a product idea to each; Bhawna approves findings herself. It is before beta: the paid AI sweep has not completed a run and its accuracy is not measured. Built with Claude Code.
- LedgerLens — a bank statement analyzer that produces a credit-risk score with reasons; 109 automated tests; a proof of concept, not calibrated on real loan outcomes.
- Merchant Payment Operations & Dispute Hub — a simulated end-to-end Product Owner project for card disputes: PRD, 47-item backlog, business case, launch plan, SQL lab.
- NSDL KYC API testing practice — a mock KYC server with 9 test scenarios.
- Flight Booking Product Teardown (MakeMyTrip) — a funnel and requirements teardown with three personas, a journey/funnel map, RICE/MoSCoW-scored recommendations, and HEART success metrics tied to OKRs.
- AI Trip Planner PRD ("Wayfare AI") — a full product requirements document: goals/non-goals, prioritized requirements, user stories, phased launch plan, and success metrics.
- Travel Support AI Copilot — an AI/agentic customer-support concept with a real, working live demo (not just a mockup).
- Flight Delay Prediction Dashboard — an interactive dashboard over a modeled dataset of 8,000 flights, surfacing delay patterns by route, airline, season, and time of day.
- Weft — a self-built AI workflow-to-automation copilot.
- Career Copilot — an 18-agent AI job-application system she built herself.
- Partner Distribution OS — a self-directed design project (July 2026, improved December 2026): PRD, wireframes, build plan, data model and architecture for verifying, paying and monitoring sales partners. Design only; it has not been built and is not employer work.
- Franchise-in-a-Box OS — a take-home assignment for an AI PM role: a live prototype inbox where an AI WhatsApp sales agent hands chats to a person on 8 measurable triggers. WhatsApp and the AI replies are simulated; Claude Code wrote the code.
- Lead Inbox Assistant — a 4-step Zapier workflow that summarises and scores new sales leads; tested on two fictional leads only.

SKILLS
Product Strategy, Roadmapping, Product Life Cycle Management, PRD & Requirements Writing, Cross-Functional Prioritization, Stakeholder Management, Partner & Vendor Onboarding, Agile/Scrum, Sprint Planning, SQL, Power BI, Salesforce CRM, Data-Informed Decisions, API & System Integration, Agentic AI / Claude Code, JIRA, Azure DevOps, Figma.

EDUCATION
- MBA, Business Analytics — Amity University, 2024–2026 (Correspondence)
- B.Tech, Information Technology — Jaypee University of Information Technology, Solan, 2016–2020 (Full-time)`;

function corsHeaders(origin) {
  const allow = ALLOWED_ORIGINS.includes(origin) ? origin : ALLOWED_ORIGINS[0];
  return {
    'Access-Control-Allow-Origin': allow,
    'Access-Control-Allow-Methods': 'POST, OPTIONS',
    'Access-Control-Allow-Headers': 'Content-Type',
    'Vary': 'Origin',
  };
}

export default {
  async fetch(request, env) {
    const origin = request.headers.get('Origin') || '';
    const headers = corsHeaders(origin);

    if (request.method === 'OPTIONS') {
      return new Response(null, { headers });
    }

    // CORS only stops other websites' scripts from reading replies. It is not authentication:
    // a script outside a browser can send any Origin. This check just refuses requests that do
    // not claim to come from the live site, and it is not a substitute for rate limiting.
    if (!ALLOWED_ORIGINS.includes(origin)) {
      return new Response(JSON.stringify({ error: 'Origin not allowed' }), {
        status: 403,
        headers: { ...headers, 'Content-Type': 'application/json' },
      });
    }

    if (request.method !== 'POST') {
      return new Response(JSON.stringify({ error: 'Method not allowed' }), {
        status: 405,
        headers: { ...headers, 'Content-Type': 'application/json' },
      });
    }

    const declared = Number(request.headers.get('Content-Length') || 0);
    if (declared > MAX_BODY_BYTES) {
      return new Response(JSON.stringify({ error: 'Request too large' }), {
        status: 413,
        headers: { ...headers, 'Content-Type': 'application/json' },
      });
    }

    let body;
    try {
      const raw = await request.text();
      if (raw.length > MAX_BODY_BYTES) throw new RangeError('too large');
      body = JSON.parse(raw);
    } catch (e) {
      return new Response(JSON.stringify({ error: 'Invalid JSON body' }), {
        status: 400,
        headers: { ...headers, 'Content-Type': 'application/json' },
      });
    }

    const userMessage = (body && body.message ? String(body.message) : '').slice(0, 600).trim();
    if (!userMessage) {
      return new Response(JSON.stringify({ error: 'Empty message' }), {
        status: 400,
        headers: { ...headers, 'Content-Type': 'application/json' },
      });
    }

    // Keep only the last few turns of history to bound token usage.
    const rawHistory = Array.isArray(body.history) ? body.history.slice(-8) : [];
    const history = rawHistory
      .filter((m) => m && (m.role === 'user' || m.role === 'assistant') && typeof m.content === 'string')
      .map((m) => ({ role: m.role, content: String(m.content).slice(0, 600) }));

    const messages = [
      { role: 'system', content: SYSTEM_PROMPT },
      ...history,
      { role: 'user', content: userMessage },
    ];

    try {
      let reply = '';
      let lastError = null;
      for (const model of MODELS) {
        try {
          const result = await env.AI.run(model, {
            messages,
            max_tokens: 500,
            // Answer directly instead of spending the token budget on hidden reasoning.
            ...(model.includes('gemma-4') ? { chat_template_kwargs: { enable_thinking: false } } : {}),
          });
          reply = extractReply(result);
          if (reply) break;
        } catch (err) {
          lastError = err;
          console.error('AI model failed:', model, err && err.message);
        }
      }
      if (!reply && lastError) throw lastError;
      if (!reply) reply = "Sorry, I couldn't generate a reply just now — please try again in a moment.";

      return new Response(JSON.stringify({ reply }), {
        headers: { ...headers, 'Content-Type': 'application/json' },
      });
    } catch (err) {
      // Do not echo internal error text to visitors.
      return new Response(JSON.stringify({ error: 'AI request failed' }), {
        status: 502,
        headers: { ...headers, 'Content-Type': 'application/json' },
      });
    }
  },
};
