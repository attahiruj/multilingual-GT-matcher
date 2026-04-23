# Village Agent: WhatsApp Audio Grant Notifier

## 1. Persona — Marie

| Field         | Detail                                                                                        |
| ------------- | --------------------------------------------------------------------------------------------- |
| Name          | Marie Uwimana                                                                                 |
| Age           | 52                                                                                            |
| Location      | Musanze District, Northern Province, Rwanda                                                   |
| Role          | Leader, Urugo Women's Cooperative (38 members, agritech/dairy)                                |
| Device        | KaiOS feature phone (Itel IT2173)                                                             |
| Languages     | Kinyarwanda only — no functional EN or FR literacy                                            |
| Connectivity  | MTN Rwanda SIM, 2G/3G, WhatsApp Basic pre-installed                                           |
| Grant history | Applied once in 2021 via MINAGRI extension officer; missed 2 deadlines she never knew existed |

**The gap**: Every relevant tender is published in EN or FR, in dense bureaucratic language, behind a URL Marie cannot read and a device that cannot render PDFs. The matcher solves retrieval — this agent solves last-mile delivery.

---

## 2. Distribution Channel — WhatsApp Audio with Kinyarwanda Phrase Stitching

**Channel**: WhatsApp Business API (audio messages, `.ogg` format)

**Why WhatsApp Audio over alternatives**:

| Option | Verdict |
| --- | --- |
| Voice/IVR | Requires inbound call; Marie must initiate; high friction |
| Printed bulletin | Requires field agent visit for every delivery; not scalable |
| WhatsApp Audio | Push delivery, no literacy required, KaiOS native, asynchronous |
| Umuganda (oral) | Free, mandatory attendance, no technology needed - used as monthly amplifier layer |

**Umuganda as dissemination layer**: Rwanda's national community work program (*umuganda*) runs the last Saturday of every month. All citizens aged 18–65 attend — including Marie and her cooperative members. MINAGRI extension officers are routinely present. The agent prints a one-page Kinyarwanda brief (top-3 matches, amounts, deadlines) for the officer to read aloud during the community session. No phone required, no data cost, 100% reach. This is the backup channel for the ~15% of cooperatives without WhatsApp, and a monthly reinforcement for everyone else.

**Why not Kinyarwanda NLP/TTS**: No production-quality Kinyarwanda TTS model exists at <150MB. Hallucinated translations destroy trust immediately.

**Solution — Field Agent Phrase Stitching**:

Rwanda's MINAGRI already deploys ~3,000 extension officers (known locally as *abahinzi b'inzobere*) who visit cooperatives monthly. In a one-time 2-hour recording session, each officer speaks ~60 short Kinyarwanda phrases covering greetings, sector names, region names, budget introductions, deadline prompts, and calls to action. The system assembles these pre-recorded clips around the live data from each match — tender title, budget amount, and deadline are read verbatim in French, which Marie recognises from market transactions ("cinq cent mille francs"). Only the connective language is Kinyarwanda. The result is a natural-sounding 30-second audio message with no AI translation and no ongoing language cost beyond the one recording session.

---

## 3. Weekly Cadence

| Day | Time | Action |
| --- | --- | --- |
| Monday | 00:00 | Matcher runs on latest tenders; top-3 matches selected per cooperative; low-confidence matches flagged for field agent review |
| Tuesday | 08:00 | Audio clips sent via WhatsApp — 3 messages per cooperative (one per match); delivery confirmed |
| Thursday | 08:00 | Deadline reminder sent only if a matched tender closes within 14 days; otherwise silent |
| Sunday | 09:00 | Weekly digest — single audio with the top match only, to keep Marie engaged |
| Last Saturday (monthly) | 08:00 | Umuganda: extension officer reads the top-3 matches aloud at community gathering; one-page Kinyarwanda brief printed and posted |

**Silence discipline**: No messages on Wednesday, Friday, or Saturday. Rural users mute bots that over-message. Trust is built by relevance, not frequency.

---

## 4. Interactive Chatbot Layer

The weekly push cadence is proactive — the system finds tenders and tells you. The chatbot is reactive — you ask about a deadline, a budget, or whether your cooperative qualifies. Together they cover both sides of the information gap.

Marie is our most constrained user, not our only user. The same backend serves four user tiers through progressive enhancement: the same match data, delivered differently depending on what the user's device and literacy allow.

| User Type | Device | Language | Chatbot Experience |
| --- | --- | --- | --- |
| Rural illiterate leader (Marie) | KaiOS feature phone | Kinyarwanda | Reply with a single digit → audio response sent back |
| Semi-literate cooperative leader | Android entry-level | EN or FR | Keyword shortcuts → text + audio reply |
| Urban cooperative manager | Smartphone | EN or FR | Full text conversation — ask anything, get structured replies |
| MINAGRI field agent | Smartphone | EN or FR | Agent dashboard — query all cooperatives in their district at once |

### Keyword Menu (available to all tiers)

After any audio message, the user can reply with:

| Reply | Action |
| --- | --- |
| 1, 2, or 3 | Full details on match #1, #2, or #3 sent as audio |
| D | All upcoming deadlines for this week's matches, read aloud |
| B | Budget amounts for current matches |
| H or HELP | Kinyarwanda audio instructions menu |
| STOP | Opt out immediately |

The keyword menu is announced in the registration confirmation audio so every user knows it exists from day one — including Marie.

### Registration Chatbot

During onboarding, after a cooperative leader sends "JOIN [sector] [district]", an automated chatbot responds immediately with:

1. A confirmation audio in their language (Kinyarwanda, FR, or EN)
2. A short walkthrough: when to expect messages, how to reply, how to opt out
3. One sample match for their sector so they understand what the service delivers before committing

The field agent can also use the chatbot on behalf of cooperative members who have no phone — asking "What are the agritech deadlines this month in Northern Province?" and relaying the answer at the next Umuganda gathering.

---

## 5. Audio Scripts

### 5a. English Template (~70 words, ~28 seconds at 150 WPM)

> "Hello Marie. A new funding opportunity matches your cooperative. The tender is: **[tender title]**. It offers RWF [budget] for [sector] initiatives in [region]. The application deadline is [deadline]. Your cooperative is eligible because: [eligibility summary]. To apply, contact your local extension officer or visit [website]. This message was generated by the AIMS Grant Matcher."

**Filled example** (Profile P07 — agritech, Kenya):
> "Hello Marie. A new funding opportunity matches your cooperative. The tender is: East Africa Agritech Innovation Fund Round 3. It offers RWF 105,000,000 for agritech initiatives in East Africa. The application deadline is 2027-03-15. Your cooperative is eligible because: smallholder farmer cooperatives with 20+ members. To apply, contact your local extension officer or visit grants.eadb.org. This message was generated by the AIMS Grant Matcher."

Word count: 72 words. Runtime: ~29 seconds. ✓

---

### 5b. French Template (~68 words, ~27 seconds at 150 WPM)

> "Bonjour Marie. Une nouvelle opportunité de financement correspond à votre coopérative. L'appel d'offres est: **[titre]**. Il propose RWF [budget] pour des initiatives dans le secteur [secteur] en [région]. La date limite de candidature est le [date limite]. Votre coopérative est éligible car: [résumé d'éligibilité]. Pour postuler, contactez votre agent de terrain ou visitez [site web]. Ce message a été généré par AIMS Grant Matcher."

**Filled example** (Profile P03 — fintech, Senegal):
> "Bonjour Marie. Une nouvelle opportunité de financement correspond à votre coopérative. L'appel d'offres est: Fonds d'Innovation Fintech Afrique de l'Ouest. Il propose RWF 168,000,000 pour des initiatives dans le secteur fintech en Afrique de l'Ouest. La date limite de candidature est le 2026-11-30. Votre coopérative est éligible car: PMEs enregistrées avec historique de transactions mobiles. Pour postuler, contactez votre agent de terrain ou visitez afreximbank.com/fintech. Ce message a été généré par AIMS Grant Matcher."

Word count: 68 words. Runtime: ~27 seconds. ✓

---

### 5c. Kinyarwanda Stitching Example (~32 seconds)

The officer's pre-recorded Kinyarwanda phrases are assembled around the live match data:

> *"Muraho Marie... Hano hari amahirwe mashya y'inkunga...* **East Africa Agritech Innovation Fund Round 3** *...Ingengo y'imari ni...* **RWF 105,000,000** *...Igihe cyo gusaba kirangira...* **2027-03-15** *...mu bijyanye n'ubuhinzi bw'ikoranabuhanga... mu karere ka Afrika y'Uburasirazuba... Vugana na inzobere yawe cyangwa sura...* **grants.eadb.org** *...Ubutumwa bwatanzwe na AIMS Grant Matcher."*

Bold text is read verbatim from the match data; italics are the officer's pre-recorded Kinyarwanda. One-time recording cost: 2 hours per officer at RWF 21,000/hour = RWF 42,000 total.

---

## 6. From Matcher to Marie's Phone

The village agent is a delivery wrapper around the existing matcher — no changes to the matching logic required. The pipeline has four steps:

1. **Match** — Every Monday, the matcher ranks the top-3 tenders per cooperative and writes a summary file for each match containing the tender title, budget, deadline, sector, region, and eligibility summary.
2. **Review** — Low-confidence matches are flagged and held in a shared review queue for a MINAGRI field agent to approve or reject within 24 hours. This ensures Marie never receives an irrelevant message.
3. **Render** — Approved matches are converted to audio in the profile's language: English and French summaries use text-to-speech; Kinyarwanda messages use the pre-recorded phrase stitching described above.
4. **Deliver** — Audio clips are sent via WhatsApp Business API on Tuesday morning. If delivery fails after 6 hours (2G drop, phone off), an SMS text summary is sent as fallback.

One bad match destroys more trust than ten correct matches build. The review step is the single most important safeguard in the pipeline.

---

## 7. System Flowchart

```mermaid
flowchart TD
    A[Monday\nMatcher selects top-3\nper cooperative] --> B{Low-confidence\nmatch?}
    B -->|Yes| C[Hold for field\nagent review]
    B -->|No| D[Render audio\nEN / FR / Kinyarwanda]
    C --> E{Agent approves?}
    E -->|Yes| D
    E -->|No| F[Skip — no message sent]
    D --> G[Tuesday 8AM\nWhatsApp audio sent\n3 messages per cooperative]
    G --> H{Delivered\nwithin 6 hours?}
    H -->|Yes| I[Delivery logged]
    H -->|No| J[SMS text\nfallback sent]
    J --> I
    I --> K{Tender deadline\nwithin 14 days?}
    K -->|Yes| L[Thursday 8AM\nDeadline reminder sent]
    K -->|No| M[No mid-week message]
    L --> N[Sunday 9AM\nWeekly digest\ntop match only]
    M --> N
    N --> O{Last Saturday\nof month?}
    O -->|Yes| P[Umuganda gathering\nOfficer reads bulletin\naloud in Kinyarwanda]
    O -->|No| A
    P --> A
```

---

## 8. Unit Economics

### Cost per Month (100 cooperatives, 3 matches each = 300 audio messages)

| Item | Cost/month | Notes |
| --- | --- | --- |
| WhatsApp Business API | RWF 2,800 | ~RWF 9/message × 300 messages |
| VPS (script + audio storage) | RWF 7,000 | DigitalOcean Nairobi region, Rwanda data residency |
| SMS fallback (no WhatsApp) | RWF 5,600 | ~15% of coops, MTN Rwanda bulk rate |
| **Total** | **RWF 15,400** | **RWF 154/coop/month** |

### Cost at Scale

| Cooperatives | API cost | VPS | SMS | Total | Per coop |
| --- | --- | --- | --- | --- | --- |
| 100 | RWF 2,800 | RWF 7,000 | RWF 5,600 | RWF 15,400 | RWF 154 |
| 500 | RWF 11,200 | RWF 7,000 | RWF 25,200 | RWF 43,400 | RWF 87 |
| 1,000 | RWF 19,600 | RWF 14,000 | RWF 49,000 | RWF 82,600 | RWF 83 |
| 7,000 (all RCA) | RWF 126,000 | RWF 28,000 | RWF 336,000 | RWF 490,000 | RWF 70 |

WhatsApp volume pricing reduces per-message cost by ~40% above 250k messages/month.

### CAC (Cost per Activated Cooperative)

| Component | Cost | Assumption |
| --- | --- | --- |
| Onboarding SMS ("Reply JOIN") | RWF 140 | MTN bulk rate |
| First month of service | RWF 154 | See above |
| Field agent time (amortized) | RWF 2,800 | 1 hour @ RWF 14,000/hr, covers 5 coops |
| **Total CAC** | **RWF 3,094** | |

### LTV & ROI

Rwanda Cooperative Agency data: average successful grant application yields **RWF 49,000,000–168,000,000** for agricultural cooperatives. If the matcher improves application rate from 5% to 15% (3× lift from timely, relevant notification):

- Expected value per cooperative per year: 0.15 × RWF 70,000,000 avg = **RWF 10,500,000**
- CAC: RWF 3,094
- **LTV:CAC ratio: ~3,400:1**

This justifies subsidizing the service entirely through MINAGRI's digitization budget (they currently spend ~RWF 11,200/coop/year on extension officer visits delivering the same information manually).

### Revenue Path

- **Months 1–6**: Free, funded by MINAGRI as part of their digital extension mandate
- **Month 7+**: RWF 700/coop/month for cooperatives wanting priority matching + Kinyarwanda audio
- **MINAGRI partnership**: RWF 70/coop/month in data-sharing agreement (anonymized match analytics feed their agricultural planning dashboards)
- **Breakeven**: 280 paid cooperatives at RWF 700/month covers all costs at that tier

---

## 9. Privacy Plan

**Consent**:

- Opt-in: cooperative leader sends "JOIN [sector] [district]" to dedicated MTN shortcode
- Explicit confirmation audio sent immediately: "Kwiyandikisha byagenze neza. Uzakira ubutumwa buri cyumweru."
- Opt-out: reply "STOP" at any time — removed within 1 business day, confirmed by SMS

**Data stored** (minimum viable, Rwanda DPA 2021 Article 29 — data minimization):

- Phone number (hashed after delivery)
- Sector preference
- District (not GPS coordinates)
- Delivery receipt timestamps

**Data NOT stored**:

- Full name
- Cooperative membership list
- Application outcomes
- Message content after delivery

**Retention** (Rwanda DPA 2021 Article 35 — storage limitation):

- Delivery receipts: deleted after 30 days
- Opt-in logs: retained for audit (3 years, required by RCA)
- All data stored on VPS in Rwanda (Kigali), never transferred outside EAC

**Regulatory compliance**:

- Rwanda Data Protection and Privacy Act 2021 (Law No. 058/2021)
  - Article 29: data minimization — only phone + sector collected
  - Article 32: freely given, specific, informed consent — "JOIN" keyword model
  - Article 35: storage limitation — 30-day delivery receipt deletion
- WhatsApp Business Policy: verified business account required, no promotional messages without opt-in

**Breach protocol**: If VPS is compromised, all hashed phone numbers rotate within 24 hours. RCA notified within 72 hours per Article 40.

---

## 10. Failure Handling & Trust Safeguards

| Failure Mode | Detection | Response |
| --- | --- | --- |
| Low-confidence match | Automated quality check every Monday | Withheld; routed to field agent review queue |
| Wrong sector match | Field agent weekly spot-check (5 random audits) | Incorrect matches flagged for re-review |
| WhatsApp undelivered (2G drop) | No delivery receipt after 6 hours | SMS text summary sent as fallback |
| Cooperative opts out | Reply "STOP" received | Removed within 1 business day; added to suppression list |
| Tender deadline already passed | Deadline check before Tuesday send | Expired tenders excluded from that week's batch |
| Audio too long (over 45 seconds) | Duration check after rendering | Eligibility summary shortened and re-rendered |

**Trust principle**: One bad match costs more than 10 correct matches earn. The low-confidence hold queue is the single most important safeguard. Marie has one phone and limited data — every message must be worth her attention.

---

## 11. Connection to the Matcher

The village agent is a delivery layer on top of the matcher — the two systems share a common interface through the summary files the matcher produces. For each profile-tender pair, the matcher writes a structured summary containing the tender title, budget, deadline, sector, region, and eligibility text. The audio agent reads these summaries, selects the language for each cooperative, renders the audio, and delivers it. No data transformation is needed between the two systems, and no changes to the matching logic are required to plug in the delivery layer.
