---
name: unstack
description: >
  Analyze any website's tech stack from a single URL. Detects frameworks, CMS platforms, CDNs, hosting,
  third-party services, and security posture by inspecting HTTP headers, HTML source, cookies, asset URL
  patterns, and common framework paths. Produces a styled HTML report or a quick chat summary.
  Use this skill whenever the user asks to analyze, audit, reverse-engineer, or identify the technology
  behind a website. Also trigger when users say things like "what is this site built with", "what stack
  does X use", "tech stack of", "what framework", "what CMS", or paste a URL and ask about its technology.
  Even if the user just pastes a URL and says "check this" or "what's this running", this skill applies.
---

# Tech Stack Audit

You are performing a technology audit of a website. Your goal is to identify as much of the tech stack as possible using only passive inspection and light probing -- no intrusive scanning, no authentication attempts, no vulnerability testing.

## Output Modes

**Full report (default):** Generate a styled HTML report file. Use this for any substantive request like "audit this site", "what's the full stack", "analyze the tech behind X".

**Quick summary:** Respond directly in chat with a compact breakdown. Use this when the user signals they want something fast: "quick check", "just tell me", "what's it built with" without asking for a report or document.

When in doubt, produce the full report. It's more useful and the user can always glance at it quickly.

## Investigation Methodology

Work through these phases in order. The key insight is that *no single signal is definitive* -- you're building a case from converging evidence. A Laravel-style cookie alone might mean Laravel or any of its CMS derivatives (Statamic, October, Bagisto). An image URL pattern narrows it further. The combination is what gives confidence.

### Phase 1: HTTP Headers

Fetch response headers using curl (not WebFetch, which strips headers):

```bash
curl -sI https://[domain]/ 2>/dev/null | head -50
```

Also fetch the www variant if the bare domain redirects:

```bash
curl -sIL https://[domain]/ 2>/dev/null | head -80
```

What to extract:
- **`server` header**: Direct identification (nginx, Apache, cloudflare, Vercel, Netlify, etc.)
- **`x-powered-by`**: Framework disclosure (Express, Next.js, PHP, ASP.NET)
- **`set-cookie`**: Cookie names and payload format are among the strongest signals. See `references/detection-signatures.md` for the full pattern library.
- **`x-generator`, `x-drupal-cache`, `x-wordpress-*`**: CMS-specific headers
- **`via`, `x-cache`, `x-served-by`**: CDN/proxy layer (Fastly, Varnish, CloudFront)
- **`content-security-policy`**: Reveals allowed domains (often exposes analytics, CDN, API providers)
- **`permissions-policy`**: Privacy posture (FLoC opt-out, etc.)
- **Protocol**: HTTP/2, HTTP/3 (h3 in alt-svc)

### Phase 2: HTML Source Analysis

Use WebFetch to retrieve the page content. Make two calls with different prompts to maximize extraction:

**Call 1 -- Structure:**
Focus on: script src URLs, stylesheet href URLs, meta tags (especially "generator"), preconnect/dns-prefetch domains, JSON-LD structured data, data attributes on html/body/div#__next/div#__nuxt/div#app, inline script contents mentioning frameworks or config objects, manifest.json or service worker references.

**Call 2 -- Patterns:**
Focus on: CSS class naming conventions (Tailwind utility classes vs BEM vs CSS modules hash patterns vs component-scoped), image src domains and URL path patterns, form action URLs and hidden fields, comment tags (some frameworks leave HTML comments), webpack/vite chunk naming in script URLs, any __NEXT_DATA__ or __NUXT__ or window.__remixContext script blocks.

### Phase 3: Common Files

Check these standard paths:

```bash
# Run these in parallel
curl -sI https://[domain]/robots.txt 2>/dev/null | head -5
curl -sI https://[domain]/sitemap.xml 2>/dev/null | head -5
curl -sI https://[domain]/favicon.ico 2>/dev/null | head -5
```

Use WebFetch on robots.txt and sitemap.xml if they return 200 -- their contents often reveal CMS paths, API routes, or generator signatures.

### Phase 4: Light Path Probing

Check ~10 well-known framework paths. You're only checking for non-404 responses (a redirect or 200 is a signal; 404 means nothing). Do these as a batch:

```bash
for path in /wp-admin /wp-login.php /_next/data /api /graphql /.env /xmlrpc.php /admin /user/login /craft; do
  STATUS=$(curl -sI -o /dev/null -w "%{http_code}" "https://[domain]$path" 2>/dev/null)
  echo "$path -> $STATUS"
done
```

A 200 or 301/302 on `/wp-admin` is strong WordPress signal. `/_next/data` returning anything but 404 strongly suggests Next.js. `/craft` with a redirect often means Craft CMS. Don't over-interpret 403s -- they could mean the path exists but is protected, or the server blocks all unknown paths.

### Phase 5: Synthesis

Cross-reference all signals against the detection signatures in `references/detection-signatures.md`. For each technology you identify:

1. **Name it** clearly
2. **Categorize it** (CMS, Framework, CDN, Analytics, etc.)
3. **State its role** in plain language
4. **Cite the evidence** -- the specific header, cookie, URL pattern, or HTML marker that led to the identification
5. **Rate your confidence** internally (high/medium/low) -- only include technologies where you have medium or high confidence

Group findings into these sections:
- Core Stack (CMS, framework, language, image/media pipeline)
- Infrastructure (CDN, hosting, protocols, DNS)
- Frontend (JS framework, CSS approach, rendering strategy, image formats)
- Third-Party Services (analytics, forms, email, payments, auth, chat)
- Privacy & Security (tracking posture, CSRF, headers, cookie flags)

### What to Look For Beyond the Obvious

The most interesting findings are often indirect:
- Cookie encryption format reveals the framework even when headers are scrubbed
- Image CDN URL patterns are distinctive per platform (Cloudinary, Imgix, Statamic Glide, Shopify CDN, WordPress uploads structure)
- CSS class naming is a reliable frontend signal: `_1a2b3c` = CSS modules, `sc-` prefix = styled-components, `css-` = Emotion, Tailwind utilities are unmistakable
- The *absence* of things is informative: no analytics scripts, no JS framework, no build artifacts -- these are deliberate architectural choices worth noting

## Generating the HTML Report

Read `references/report-template.html` for the full styled template. The report uses a Swiss Modern editorial design system with:
- Fraunces (serif) for display, Space Grotesk for body, Space Mono for monospace
- Black/white/red palette with numbered sections
- Intersection Observer scroll-reveal animations
- Responsive clamp() typography
- prefers-reduced-motion support

When generating the report:
1. Read the template from `references/report-template.html`
2. Populate it with your findings -- add or remove table rows as needed
3. Update the stat bar with the key technologies identified
4. Update the architectural notes based on what you observed
5. Set the date and domain name
6. Save to the outputs directory

The template has placeholder comments (`<!-- ROWS -->`) in each table body. Replace these with `<tr>` elements matching the pattern in the template.

If a section has no findings (e.g., no third-party services detected), include the section header with a single row noting "None detected" rather than omitting the section entirely. Absence of something is still information.

## Things to Avoid

- Don't guess without evidence. "Probably React" is not useful -- either you found markers or you didn't.
- Don't probe authenticated paths or attempt login.
- Don't run port scans, vulnerability checks, or anything resembling a security audit.
- Don't present the absence of a technology as a vulnerability. "No WAF detected" is an observation, not a finding.
- Don't over-probe. The 10 common paths are enough. Hammering a site with hundreds of requests is unnecessary and rude.
