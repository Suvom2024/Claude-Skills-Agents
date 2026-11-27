# Detection Signatures Reference

A library of known patterns for identifying web technologies. Organized by detection method.

## Table of Contents
1. [Cookie Signatures](#cookie-signatures)
2. [HTTP Header Signatures](#http-header-signatures)
3. [HTML/DOM Markers](#htmldom-markers)
4. [Image URL Patterns](#image-url-patterns)
5. [CSS Class Patterns](#css-class-patterns)
6. [JavaScript Globals & Script Patterns](#javascript-globals--script-patterns)
7. [Common Path Responses](#common-path-responses)
8. [Meta Tag Signatures](#meta-tag-signatures)

---

## Cookie Signatures

Cookies are among the most reliable signals because frameworks set them automatically and developers rarely change the defaults.

| Cookie Name / Pattern | Technology | Notes |
|---|---|---|
| `XSRF-TOKEN` with `{iv, value, mac, tag}` JSON payload | **Laravel** | AES-256-CBC encrypted. Statamic, October CMS, Bagisto all inherit this. |
| `laravel_session` or `[appname]_session` with same JSON format | **Laravel** | Session cookie. Name is configurable but format is distinctive. |
| `PHPSESSID` | **PHP** | Generic PHP session. Doesn't identify the framework. |
| `_gh_sess` | **GitHub** (Ruby/Rails) | |
| `connect.sid` | **Express.js** (Node) | Default express-session cookie name. |
| `csrftoken` + `sessionid` | **Django** | Python. Almost always both present together. |
| `rack.session` | **Ruby (Rack-based)** | Sinatra, Rails, Hanami. |
| `JSESSIONID` | **Java** (Servlet/Spring) | |
| `ASP.NET_SessionId` | **ASP.NET** | |
| `.AspNetCore.Session` or `.AspNetCore.Antiforgery.*` | **ASP.NET Core** | |
| `_shopify_s`, `_shopify_y` | **Shopify** | |
| `wp_*`, `wordpress_*` | **WordPress** | Only present when logged in, so usually not visible. |
| `craft_*` | **Craft CMS** | |
| `__stripe_mid`, `__stripe_sid` | **Stripe** (payment integration) | |
| `_ga`, `_gid`, `_gat` | **Google Analytics** | |
| `_fbp` | **Facebook Pixel** | |
| `hubspotutk` | **HubSpot** | |
| `__cf_bm`, `cf_clearance` | **Cloudflare** (bot management) | |
| `__vercel_live_token` | **Vercel** | Only in preview deployments. |

## HTTP Header Signatures

| Header | Value / Pattern | Technology |
|---|---|---|
| `server` | `cloudflare` | **Cloudflare** CDN |
| `server` | `Vercel` | **Vercel** hosting |
| `server` | `Netlify` | **Netlify** hosting |
| `server` | `GitHub.com` | **GitHub Pages** |
| `server` | `gws` or `GSE` | **Google** infrastructure |
| `server` | `AmazonS3` | **AWS S3** static hosting |
| `server` | `awselb/2.0` | **AWS ALB** |
| `x-powered-by` | `Express` | **Express.js** |
| `x-powered-by` | `Next.js` | **Next.js** |
| `x-powered-by` | `Nuxt` | **Nuxt.js** |
| `x-powered-by` | `PHP/X.X` | **PHP** (version disclosed) |
| `x-powered-by` | `ASP.NET` | **ASP.NET** |
| `x-powered-by` | `Phusion Passenger` | **Ruby/Node** via Passenger |
| `via` | `1.1 varnish` | **Varnish** cache / **Fastly** CDN |
| `x-served-by` | `cache-*` | **Fastly** CDN |
| `x-cache` | contains `cloudfront` | **AWS CloudFront** |
| `x-amz-cf-id` | (any value) | **AWS CloudFront** |
| `x-vercel-cache` | (any value) | **Vercel** edge |
| `x-nf-request-id` | (any value) | **Netlify** |
| `x-drupal-cache` | (any value) | **Drupal** |
| `x-generator` | `Drupal X` | **Drupal** (version) |
| `x-shopify-stage` | (any value) | **Shopify** |
| `x-wix-request-id` | (any value) | **Wix** |
| `x-squarespace-*` | (any value) | **Squarespace** |
| `fly-request-id` | (any value) | **Fly.io** hosting |
| `cf-ray` | (any value) | **Cloudflare** (confirms CF proxy) |
| `x-render-origin-server` | (any value) | **Render** hosting |
| `alt-svc` | `h3=":443"` | **HTTP/3** support |

## HTML/DOM Markers

| Marker | Technology |
|---|---|
| `<div id="__next">` | **Next.js** |
| `<div id="__nuxt">` | **Nuxt.js** |
| `<div id="app">` with Vue markers | **Vue.js** |
| `<div id="root">` or `data-reactroot` | **React** |
| `<div id="svelte">` or `class="svelte-*"` | **Svelte/SvelteKit** |
| `data-astro-*` attributes | **Astro** |
| `<script id="__NEXT_DATA__">` | **Next.js** (SSR/SSG) |
| `window.__NUXT__` in inline script | **Nuxt.js** |
| `window.__remixContext` | **Remix** |
| `<ember-*>` custom elements | **Ember.js** |
| `ng-version` attribute | **Angular** |
| `data-turbo-*` attributes | **Hotwire/Turbo** (Rails) |
| `data-controller` attributes | **Stimulus** (Rails/Hotwire) |
| `<!-- wp:* -->` HTML comments | **WordPress** (Gutenberg blocks) |
| `<link rel="dns-prefetch" href="//s.w.org">` | **WordPress** |
| `<meta name="generator" content="WordPress X.X">` | **WordPress** |
| `<meta name="generator" content="Drupal X">` | **Drupal** |
| `<meta name="generator" content="Hugo X.X">` | **Hugo** |
| `<meta name="generator" content="Jekyll X.X">` | **Jekyll** |
| `<meta name="generator" content="Gatsby X.X">` | **Gatsby** |
| `<meta name="generator" content="Docusaurus*">` | **Docusaurus** |
| `<meta name="generator" content="Webflow">` | **Webflow** |
| `<meta name="generator" content="Wix.com*">` | **Wix** |
| `<meta name="generator" content="Squarespace">` | **Squarespace** |

## Image URL Patterns

Image CDN and asset pipeline URLs are highly distinctive because each platform has its own transformation syntax.

| URL Pattern | Technology |
|---|---|
| `/img/asset/[path]?p=medium&fm=webp&s=[hash]` | **Statamic** (Glide pipeline) |
| `/wp-content/uploads/YYYY/MM/` | **WordPress** |
| `cdn.shopify.com/s/files/` | **Shopify** CDN |
| `images.squarespace-cdn.com/` | **Squarespace** |
| `images.ctfassets.net/` | **Contentful** |
| `cdn.sanity.io/images/` | **Sanity CMS** |
| `res.cloudinary.com/` | **Cloudinary** |
| `[domain].imgix.net/` or `?auto=format&fit=` (imgix params) | **imgix** |
| `_next/image?url=` | **Next.js** Image Optimization |
| `_next/static/media/` | **Next.js** static assets |
| `/_ipx/` | **Nuxt Image** (IPX) |
| `assets.vercel.com/` | **Vercel** assets |
| `firebasestorage.googleapis.com/` | **Firebase Storage** |
| `storage.googleapis.com/` | **Google Cloud Storage** |
| `[bucket].s3.amazonaws.com/` or `s3.[region].amazonaws.com/` | **AWS S3** |
| `image.mux.com/` | **Mux** (video thumbnails) |

## CSS Class Patterns

CSS class naming conventions are a reliable frontend signal because they're generated by build tools, not written by hand.

| Pattern | Technology |
|---|---|
| Utility classes: `flex`, `pt-4`, `text-sm`, `bg-blue-500` | **Tailwind CSS** |
| `sc-[hash]` prefix | **styled-components** |
| `css-[hash]` prefix | **Emotion** |
| `_[hash]` suffix on semantic names (e.g., `header_1a2b3`) | **CSS Modules** |
| `svelte-[hash]` | **Svelte** scoped styles |
| `astro-[hash]` | **Astro** scoped styles |
| `chakra-*` | **Chakra UI** |
| `mantine-*` | **Mantine** |
| `ant-*` | **Ant Design** |
| `MuiButton-root`, `Mui*` | **Material UI (MUI)** |
| `bp3-*` or `bp4-*` | **Blueprint** (Palantir) |
| BEM naming: `block__element--modifier` | **BEM methodology** (no specific framework) |
| `w-*` classes from Webflow | **Webflow** |

## JavaScript Globals & Script Patterns

| Pattern | Technology |
|---|---|
| `_next/static/chunks/` in script src | **Next.js** |
| `/_nuxt/` in script src | **Nuxt.js** |
| `gatsby-*` script names | **Gatsby** |
| `@remix-run` in module imports | **Remix** |
| `gtag()` or `www.googletagmanager.com/gtag/js` | **Google Analytics 4** |
| `www.google-analytics.com/analytics.js` | **Google Analytics (Universal)** |
| `connect.facebook.net/en_US/fbevents.js` | **Facebook Pixel** |
| `static.hotjar.com/` | **Hotjar** |
| `js.hs-scripts.com/` or `js.hs-analytics.net/` | **HubSpot** |
| `cdn.segment.com/analytics.js` | **Segment** |
| `cdn.amplitude.com/` | **Amplitude** |
| `plausible.io/js/` | **Plausible Analytics** |
| `cdn.usefathom.com/` | **Fathom Analytics** |
| `widget.intercom.io/` | **Intercom** |
| `js.stripe.com/` | **Stripe** |
| `js.chargebee.com/` | **Chargebee** |
| `embed.tawk.to/` | **Tawk.to** chat |
| `static.zdassets.com/` | **Zendesk** |
| `cdn.cookielaw.org/` | **OneTrust** (cookie consent) |
| `app.launchdarkly.com/` | **LaunchDarkly** (feature flags) |
| `sentry.io` or `browser.sentry-cdn.com` | **Sentry** (error tracking) |
| `cdn.datadog-rum.com/` | **Datadog RUM** |
| `rum.hlx.page` or `aem.live` | **Adobe AEM** (Edge Delivery) |

## Common Path Responses

These are the paths checked during light probing. Only non-404 responses are meaningful.

| Path | Non-404 Suggests |
|---|---|
| `/wp-admin` | **WordPress** (redirect to login) |
| `/wp-login.php` | **WordPress** |
| `/xmlrpc.php` | **WordPress** (may be disabled) |
| `/_next/data` | **Next.js** |
| `/api` | Generic API route (Next.js, Express, etc.) |
| `/graphql` | **GraphQL** endpoint |
| `/.env` | Misconfigured server (should always 404 or 403) |
| `/admin` | CMS admin panel (Craft, Django, custom) |
| `/user/login` | **Drupal** |
| `/craft` | **Craft CMS** |
| `/ghost` | **Ghost CMS** |
| `/strapi` | **Strapi** |
| `/umbraco` | **Umbraco** |
| `/_vercel/` | **Vercel** internal routes |
