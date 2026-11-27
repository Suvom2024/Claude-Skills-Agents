---
name: social-media-institutional-style
description: Drafts platform-specific social media content (LinkedIn, Instagram, Facebook, X, TikTok, YouTube) consistent with the institution's voice and brand. Use when the social media manager, school or college communicator, or athletics communicator needs platform-tailored copy, alt text, captions, and hashtags for a single news moment, recurring content series, or campaign. Accessibility-compliant — alt text on every image, captions on every video, plain-language captions. FERPA-aware on student references; copyright-aware on third-party content.
---

# Social Media — Institutional Style

> Structured drafts of platform-specific social media content matched to the institution's voice and brand standards. Used by social media managers, school and college communicators, athletics communicators, advancement digital teams, and student affairs communicators. Output is a per-platform copy block with caption, alt text, hashtags, and posting notes. Approved by the social media manager or chief communications officer before publication.

## When to Use

- A single news moment needs platform-tailored posts (LinkedIn, Instagram, Facebook, X, TikTok, YouTube)
- A recurring content series — "Faculty Friday," "First-gen Wednesday," "Throwback Thursday" — needs a templated draft
- A campaign moment — annual giving, application deadline, commencement, homecoming, accreditation reaffirmation, athletic championship — needs cross-platform deployment
- An institutional account is being launched and needs its first 30 days of content
- A school, college, athletic team, or student-affairs unit is aligning its account with the institutional voice
- Crisis communications social posts are needed — for tactical crisis posts, also use the `crisis-comms-template` skill in this plugin; for presidential-voice crisis messages, use the president-cabinet plugin's `crisis-comms-template`

## Inputs Needed

Collect before drafting:

1. The news moment or campaign concept in one or two sentences
2. Audience — prospective students, current students, alumni, donors, faculty and staff, parents and families, peer institutions, general public
3. Platforms to draft for — each platform has its own conventions, character limits, and audience norms
4. Image or video assets — file paths, photographer credit, subject release status, and any FERPA considerations if a current student appears
5. Hashtags the institution uses consistently (the institutional handle, brand hashtags, campaign hashtags)
6. Tone — celebratory, informational, urgent, somber, recruitment-focused
7. Call to action — link, hashtag follow, registration, gift, application
8. Posting schedule — date, time, time zone; whether posts are scheduled or live
9. Account and approver — which account posts, who approves
10. AI use disclosure — whether AI assistance is disclosed for AI-generated images or copy, in line with institutional AI policy

## Process

1. Confirm the news moment, audience, and platforms with the user.
2. Run a FERPA check on any named or identifiable current student. Apply 20 U.S.C. § 1232g and 34 C.F.R. Part 99. Confirm directory information status under 34 C.F.R. § 99.37 or signed written consent under 34 C.F.R. § 99.30 before tagging or naming a current student in a public post.
3. Run a copyright check on every image, video, audio clip, and quoted text under 17 U.S.C. § 101 et seq. Music in short-form video requires platform-licensed audio or an institutional license.
4. Run an accessibility check — alt text on every image, open captions on every video (in addition to platform-generated captions), color contrast on graphic text, no flashing or strobing content.
5. Draft per-platform posts using the Output Format below. Each platform's quirks (character limits, hashtag norms, link behavior, audience tone) are respected.
6. Apply the institutional voice — plain language, warm where appropriate, avoid AI buzzwords, no "I hope this helps" closers, no inflated symbolism.
7. Note any platform-specific compliance issues — COPPA at 15 U.S.C. § 6501 et seq. on TikTok and YouTube where the content reaches under-13 audiences; FTC endorsement rules if a student or alumnus is being compensated as a content creator.
8. Confirm approval routing — social media manager for routine content; chief communications officer or general counsel for sensitive content (federal investigation references, donor naming, accreditation status, legal action).

## Output Format

```
Moment: [One-sentence description]
Audience: [Primary audience]
Asset: [File path] · Photographer: [credit] · Subject release: [status]
Alt text: [≤ 150 characters]
Approver: [Social media manager / CCO / GC where required]
Posting: [Date, time, zone] · Account: [@institutional handle]

LinkedIn — Caption (≤ 1,300 chars, professional, strong first line, clear next step). First comment with link. 3–5 hashtags on a separate line.

Instagram (feed) — Caption (≤ 2,200 chars, front-loaded). 5–10 hashtags (often in first comment). Native alt-text field set.

Instagram Stories/Reels — Short on-screen text, high contrast. Open captions on Reels. Sticker prompts where applicable.

Facebook — Warmer, ≤ 500 chars preferred. Verified link preview.

X — ≤ 280 chars, one sentence, one link, 1–2 hashtags. Thread continuation as needed.

TikTok — 3-second hook on-screen and verbal. Caption (first 100 chars carry weight). Licensed or platform-native audio; AI voiceover disclosed if used. Open captions burned in. 3–5 hashtags.

YouTube — Title (≤ 70 chars). Description (first 150 chars carry weight; chapters). 5–10 tags. Closed captions reviewed.

Cross-platform notes
  • FERPA flag if a current student is named — directory information or consent on file
  • Copyright flag for any third-party content — license on file
  • Accessibility flag — alt text, captions, contrast verified
  • AI disclosure for any AI-generated image, voice, or copy
```

## Compliance Notes

- FERPA — 20 U.S.C. § 1232g; 34 C.F.R. Part 99 — applies to current student references. Naming, tagging, or showing a current student in identifiable form requires directory information status under 34 C.F.R. § 99.37 or signed written consent under 34 C.F.R. § 99.30. Opt-outs are honored.
- HIPAA — 45 C.F.R. Parts 160 and 164 — student health center and academic medical center content involving identifiable patient information requires HIPAA authorization.
- Copyright — 17 U.S.C. § 101 et seq. — every image, video clip, audio clip, and quoted passage has a license, fair-use justification, or institutional ownership. Trending audio on TikTok and Reels has platform licensing for non-commercial accounts; institutional commercial use may require a separate license.
- Right of publicity — state law — using a person's name and likeness in branded social content typically requires the institution's photo and video release.
- Section 504 / ADA — 29 U.S.C. § 794; 42 U.S.C. § 12131 et seq. — alt text on every image, open captions on every video, high-contrast on-screen text, no flashing content.
- COPPA — 15 U.S.C. § 6501 et seq.; 16 C.F.R. Part 312 — TikTok and YouTube content directed to children under 13 triggers COPPA. K-12 outreach posts need separate review.
- FTC endorsement rules — student or alumni influencers paid for content disclose the relationship per 16 C.F.R. Part 255.
- Clery Act — 20 U.S.C. § 1092(f); 34 C.F.R. § 668.46 — social is a secondary channel for Clery messages; the president-cabinet plugin's `crisis-comms-template` drafts those notifications.
- AI governance — NIST AI Risk Management Framework — disclose AI-generated images, voiceovers, and copy where institutional policy requires it. Identifiable individual data is not sent to non-enterprise AI tools.

## References

- See `references/platform-norms-cheat-sheet.md` for a per-platform norms and character-limit reference.
- See `references/social-media-accessibility-checklist.md` for the platform-by-platform accessibility checklist.

## Examples

- See `examples/research-grant-cross-platform.md` for a worked example of a research grant announcement across six platforms.

---

*Built by [WhitegloveAI](https://whitegloveai.com) — your Managed AI Service Provider™. Need this operationalized across your institution? [Talk to us.](https://whitegloveai.com/contact)*
