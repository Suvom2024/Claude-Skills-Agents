#!/usr/bin/env node
/**
 * html2pptx — Convert a reveal.js HTML presentation to PowerPoint (.pptx)
 *
 * Usage:
 *   npx --yes -p pptxgenjs node html2pptx.js input.html [output.pptx]
 *
 * Parses reveal.js <section> slides, extracts content (headings, bullets,
 * images, blockquotes, stats, etc.), and generates a styled pptx using
 * pptxgenjs. Preserves the palette from CSS custom properties.
 */

const fs = require("fs");
const path = require("path");

// ---------------------------------------------------------------------------
// Argument parsing
// ---------------------------------------------------------------------------
const args = process.argv.slice(2);
if (args.length < 1) {
  console.error("Usage: node html2pptx.js <input.html> [output.pptx]");
  process.exit(1);
}
const inputFile = path.resolve(args[0]);
const outputFile = args[1]
  ? path.resolve(args[1])
  : inputFile.replace(/\.html?$/i, ".pptx");

if (!fs.existsSync(inputFile)) {
  console.error(`File not found: ${inputFile}`);
  process.exit(1);
}

const html = fs.readFileSync(inputFile, "utf-8");
const inputDir = path.dirname(inputFile);

// ---------------------------------------------------------------------------
// Extract palette from CSS custom properties
// ---------------------------------------------------------------------------
function extractPalette(src) {
  const defaults = {
    primary: "1E2761",
    secondary: "CADCFC",
    accent: "F96167",
    bgLight: "F8F9FA",
    bgDark: "0A0A1A",
    textDark: "1A1A2E",
    textLight: "F0F0F5",
    textMuted: "6C757D",
  };
  const map = {
    "--color-primary": "primary",
    "--color-secondary": "secondary",
    "--color-accent": "accent",
    "--color-bg-light": "bgLight",
    "--color-bg-dark": "bgDark",
    "--color-text-dark": "textDark",
    "--color-text-light": "textLight",
    "--color-text-muted": "textMuted",
  };
  for (const [cssVar, key] of Object.entries(map)) {
    const re = new RegExp(`${cssVar.replace(/[-]/g, "\\-")}\\s*:\\s*#?([0-9a-fA-F]{6})`);
    const m = src.match(re);
    if (m) defaults[key] = m[1].toUpperCase();
  }
  return defaults;
}

const palette = extractPalette(html);

// ---------------------------------------------------------------------------
// Extract font family from CSS
// ---------------------------------------------------------------------------
function extractFont(src, varName) {
  const re = new RegExp(`${varName.replace(/[-]/g, "\\-")}\\s*:\\s*'([^']+)'`);
  const m = src.match(re);
  return m ? m[1] : "Calibri";
}

const fontHeading = extractFont(html, "--font-heading");
const fontBody = extractFont(html, "--font-body");

// ---------------------------------------------------------------------------
// Minimal HTML parser — extract <section> slides
// ---------------------------------------------------------------------------
function extractSections(src) {
  const sections = [];

  // Find the slides container
  const slidesStart = src.indexOf('<div class="slides">');
  if (slidesStart === -1) return sections;

  // Extract top-level <section> elements by tracking nesting depth
  const searchArea = src.slice(slidesStart);
  let pos = 0;

  while (pos < searchArea.length) {
    const sectionOpen = searchArea.indexOf("<section", pos);
    if (sectionOpen === -1) break;

    // Find the end of the opening tag
    const tagEnd = searchArea.indexOf(">", sectionOpen);
    if (tagEnd === -1) break;

    const attrs = searchArea.slice(sectionOpen + 8, tagEnd); // 8 = "<section".length

    // Find matching </section> by tracking depth
    let depth = 1;
    let cursor = tagEnd + 1;
    while (depth > 0 && cursor < searchArea.length) {
      const nextOpen = searchArea.indexOf("<section", cursor);
      const nextClose = searchArea.indexOf("</section>", cursor);

      if (nextClose === -1) break; // malformed HTML

      if (nextOpen !== -1 && nextOpen < nextClose) {
        depth++;
        cursor = searchArea.indexOf(">", nextOpen) + 1;
      } else {
        depth--;
        if (depth === 0) {
          const body = searchArea.slice(tagEnd + 1, nextClose);
          // If body contains nested sections (vertical slides), flatten them
          if (body.includes("<section")) {
            const nested = extractSections("<div class=\"slides\">" + body + "</div></div>");
            sections.push(...nested);
          } else {
            sections.push({ attrs: attrs.trim(), body });
          }
          cursor = nextClose + 10; // 10 = "</section>".length
        } else {
          cursor = nextClose + 10;
        }
      }
    }
    pos = cursor || (tagEnd + 1);
  }
  return sections;
}

// ---------------------------------------------------------------------------
// Content extraction helpers
// ---------------------------------------------------------------------------
function stripTags(s) {
  return s.replace(/<[^>]+>/g, "").replace(/&amp;/g, "&").replace(/&lt;/g, "<")
    .replace(/&gt;/g, ">").replace(/&quot;/g, '"').replace(/&#39;/g, "'")
    .replace(/&nbsp;/g, " ").trim();
}

function extractHeadings(body) {
  const result = {};
  const h1 = body.match(/<h1[^>]*>([\s\S]*?)<\/h1>/);
  const h2 = body.match(/<h2[^>]*>([\s\S]*?)<\/h2>/);
  const h3 = body.match(/<h3[^>]*>([\s\S]*?)<\/h3>/);
  if (h1) result.h1 = stripTags(h1[1]);
  if (h2) result.h2 = stripTags(h2[1]);
  if (h3) result.h3 = stripTags(h3[1]);
  return result;
}

function extractListItems(body) {
  const items = [];
  const liRe = /<li[^>]*>([\s\S]*?)<\/li>/g;
  let m;
  while ((m = liRe.exec(body)) !== null) {
    const text = stripTags(m[1]);
    if (text) items.push(text);
  }
  return items;
}

function extractImages(body) {
  const images = [];
  const imgRe = /<img[^>]+src="([^"]+)"[^>]*>/g;
  let m;
  while ((m = imgRe.exec(body)) !== null) {
    const src = m[1];
    const altMatch = m[0].match(/alt="([^"]*)"/);
    images.push({ src, alt: altMatch ? altMatch[1] : "" });
  }
  // Also check for background-image in style
  const bgRe = /background-image:\s*url\(['"]?([^'")\s]+)['"]?\)/g;
  while ((m = bgRe.exec(body)) !== null) {
    images.push({ src: m[1], alt: "" });
  }
  return images;
}

function extractBlockquote(body) {
  const bq = body.match(/<blockquote[^>]*>([\s\S]*?)<\/blockquote>/);
  return bq ? stripTags(bq[1]) : null;
}

function extractStatCallout(body) {
  const numMatch = body.match(/class="number[^"]*"[^>]*>([\s\S]*?)<\//);
  const labelMatch = body.match(/class="label[^"]*"[^>]*>([\s\S]*?)<\//);
  if (numMatch) {
    return {
      number: stripTags(numMatch[1]),
      label: labelMatch ? stripTags(labelMatch[1]) : "",
    };
  }
  return null;
}

function extractTimeline(body) {
  const entries = [];
  const yearRe = /class="year"[^>]*>([\s\S]*?)<\//g;
  const eventRe = /class="event"[^>]*>([\s\S]*?)<\//g;
  const years = [];
  const events = [];
  let m;
  while ((m = yearRe.exec(body)) !== null) years.push(stripTags(m[1]));
  while ((m = eventRe.exec(body)) !== null) events.push(stripTags(m[1]));
  for (let i = 0; i < years.length; i++) {
    entries.push({ year: years[i], event: events[i] || "" });
  }
  return entries;
}

function extractIconGrid(body) {
  const items = [];
  const itemRe = /class="item"[^>]*>([\s\S]*?)<\/div>/g;
  let m;
  while ((m = itemRe.exec(body)) !== null) {
    const iconMatch = m[1].match(/class="icon"[^>]*>([\s\S]*?)<\//);
    const h4Match = m[1].match(/<h4[^>]*>([\s\S]*?)<\/h4>/);
    const pMatch = m[1].match(/<p[^>]*>([\s\S]*?)<\/p>/);
    items.push({
      icon: iconMatch ? stripTags(iconMatch[1]) : "",
      title: h4Match ? stripTags(h4Match[1]) : "",
      desc: pMatch ? stripTags(pMatch[1]) : "",
    });
  }
  return items;
}

function extractChapterLabel(body) {
  const m = body.match(/class="chapter-label"[^>]*>([\s\S]*?)<\//);
  return m ? stripTags(m[1]) : null;
}

function extractStatement(body) {
  if (!body.includes('class="statement"')) return null;
  const pMatch = body.match(/<p[^>]*>([\s\S]*?)<\/p>/);
  return pMatch ? stripTags(pMatch[1]) : null;
}

function extractSpeakerNotes(body) {
  const m = body.match(/<aside class="notes">([\s\S]*?)<\/aside>/);
  return m ? stripTags(m[1]) : "";
}

function isDarkSlide(attrs) {
  return attrs.includes("data-background-color") || attrs.includes("mesh-bg");
}

function resolveImagePath(src) {
  if (src.startsWith("http://") || src.startsWith("https://")) return src;
  return path.resolve(inputDir, src);
}

// ---------------------------------------------------------------------------
// Detect slide type
// ---------------------------------------------------------------------------
function detectSlideType(section) {
  const { body } = section;
  if (extractStatement(body)) return "statement";
  if (extractChapterLabel(body)) return "chapter";
  if (extractStatCallout(body)) return "stat";
  if (body.includes('class="timeline"')) return "timeline";
  if (body.includes('class="icon-grid"')) return "icon-grid";
  if (body.includes('class="comparison"')) return "comparison";
  if (body.includes('class="glass-card"')) return "glass-card";
  if (body.includes('class="half-image"')) return "half-image";
  if (extractBlockquote(body)) return "quote";
  if (body.match(/<h1/)) return "title";
  return "content"; // default: heading + bullets/text
}

// ---------------------------------------------------------------------------
// Build PPTX
// ---------------------------------------------------------------------------
const pptxgen = require("pptxgenjs");

const pres = new pptxgen();
pres.layout = "LAYOUT_16x9";
pres.author = "slide-maker";

// Extract title from <title> tag
const titleMatch = html.match(/<title>([^<]+)<\/title>/);
if (titleMatch) pres.title = titleMatch[1];

const sections = extractSections(html);
console.log(`Found ${sections.length} slides`);

for (const section of sections) {
  const slide = pres.addSlide();
  const type = detectSlideType(section);
  const dark = isDarkSlide(section.attrs);
  const headings = extractHeadings(section.body);
  const notes = extractSpeakerNotes(section.body);

  if (notes) slide.addNotes(notes);

  // Background
  if (dark) {
    slide.background = { color: palette.bgDark };
  }

  const textColor = dark ? palette.textLight : palette.textDark;
  const mutedColor = dark ? "888899" : palette.textMuted;

  switch (type) {
    case "title": {
      slide.background = { color: palette.primary };
      slide.addText(headings.h1 || "Untitled", {
        x: 0.8, y: 1.2, w: 8.4, h: 2,
        fontSize: 40, fontFace: fontHeading, color: palette.textLight,
        bold: true, align: "left", valign: "middle",
      });
      if (headings.h3) {
        slide.addText(headings.h3, {
          x: 0.8, y: 3.3, w: 8.4, h: 0.8,
          fontSize: 18, fontFace: fontBody, color: palette.secondary,
          align: "left",
        });
      }
      break;
    }

    case "chapter": {
      slide.background = { color: palette.bgDark };
      const label = extractChapterLabel(section.body);
      if (label) {
        slide.addText(label.toUpperCase(), {
          x: 0.8, y: 1.8, w: 8.4, h: 0.5,
          fontSize: 12, fontFace: fontBody, color: mutedColor,
          charSpacing: 6, align: "left",
        });
      }
      slide.addText(headings.h2 || "", {
        x: 0.8, y: 2.3, w: 8.4, h: 1.5,
        fontSize: 36, fontFace: fontHeading, color: palette.textLight,
        bold: true, align: "left",
      });
      break;
    }

    case "statement": {
      if (dark) slide.background = { color: palette.bgDark };
      const text = extractStatement(section.body);
      slide.addText(text || "", {
        x: 1, y: 1, w: 8, h: 3.6,
        fontSize: 36, fontFace: fontHeading, color: textColor,
        bold: true, align: "center", valign: "middle",
      });
      break;
    }

    case "stat": {
      const stat = extractStatCallout(section.body);
      if (headings.h2) {
        slide.addText(headings.h2, {
          x: 0.8, y: 0.5, w: 8.4, h: 0.8,
          fontSize: 24, fontFace: fontHeading, color: textColor, bold: true,
        });
      }
      slide.addText(stat.number, {
        x: 1, y: 1.5, w: 8, h: 2,
        fontSize: 72, fontFace: fontHeading, color: palette.accent,
        bold: true, align: "center", valign: "middle",
      });
      if (stat.label) {
        slide.addText(stat.label, {
          x: 1, y: 3.5, w: 8, h: 0.6,
          fontSize: 16, fontFace: fontBody, color: mutedColor,
          align: "center",
        });
      }
      break;
    }

    case "quote": {
      const quote = extractBlockquote(section.body);
      // Accent bar
      slide.addShape(pres.shapes.RECTANGLE, {
        x: 1.5, y: 1.5, w: 0.08, h: 2,
        fill: { color: palette.accent },
      });
      slide.addText(quote, {
        x: 1.9, y: 1.5, w: 6.5, h: 2,
        fontSize: 22, fontFace: fontHeading, color: textColor,
        italic: true, align: "left", valign: "middle",
      });
      // Source line
      const sourceMatch = section.body.match(/class="source"[^>]*>([\s\S]*?)<\//);
      if (sourceMatch) {
        slide.addText(stripTags(sourceMatch[1]), {
          x: 1.9, y: 3.6, w: 6.5, h: 0.4,
          fontSize: 12, fontFace: fontBody, color: mutedColor,
          italic: true,
        });
      }
      break;
    }

    case "timeline": {
      const entries = extractTimeline(section.body);
      if (headings.h2) {
        slide.addText(headings.h2, {
          x: 0.8, y: 0.4, w: 8.4, h: 0.8,
          fontSize: 24, fontFace: fontHeading, color: textColor, bold: true,
        });
      }
      const startY = 1.5;
      const rowH = 0.7;
      entries.forEach((entry, i) => {
        const y = startY + i * rowH;
        slide.addText(entry.year, {
          x: 0.8, y, w: 1.5, h: rowH,
          fontSize: 16, fontFace: fontHeading, color: palette.accent,
          bold: true, valign: "top",
        });
        slide.addText(entry.event, {
          x: 2.5, y, w: 6.5, h: rowH,
          fontSize: 14, fontFace: fontBody, color: textColor,
          valign: "top",
        });
      });
      break;
    }

    case "icon-grid": {
      const items = extractIconGrid(section.body);
      if (headings.h2) {
        slide.addText(headings.h2, {
          x: 0.8, y: 0.4, w: 8.4, h: 0.8,
          fontSize: 24, fontFace: fontHeading, color: textColor, bold: true,
        });
      }
      const cols = Math.min(items.length, 4);
      const cardW = 8 / cols;
      const startX = (10 - cardW * cols) / 2;
      items.forEach((item, i) => {
        const x = startX + (i % cols) * cardW;
        const y = 1.6;
        slide.addText(item.icon, {
          x, y, w: cardW, h: 0.8,
          fontSize: 32, align: "center",
        });
        slide.addText(item.title, {
          x, y: y + 0.8, w: cardW, h: 0.5,
          fontSize: 14, fontFace: fontBody, color: textColor,
          bold: true, align: "center",
        });
        if (item.desc) {
          slide.addText(item.desc, {
            x: x + 0.2, y: y + 1.3, w: cardW - 0.4, h: 0.8,
            fontSize: 11, fontFace: fontBody, color: mutedColor,
            align: "center",
          });
        }
      });
      break;
    }

    case "comparison": {
      if (headings.h2) {
        slide.addText(headings.h2, {
          x: 0.8, y: 0.4, w: 8.4, h: 0.8,
          fontSize: 24, fontFace: fontHeading, color: textColor, bold: true,
        });
      }
      // Extract the two sides
      const sideRe = /class="side[^"]*"[^>]*>([\s\S]*?)<\/div>/g;
      const sides = [];
      let sm;
      while ((sm = sideRe.exec(section.body)) !== null) {
        const sideH3 = sm[1].match(/<h3[^>]*>([\s\S]*?)<\/h3>/);
        const sideItems = extractListItems(sm[1]);
        sides.push({ title: sideH3 ? stripTags(sideH3[1]) : "", items: sideItems });
      }
      sides.forEach((side, i) => {
        const x = i === 0 ? 0.5 : 5.2;
        // Card background
        slide.addShape(pres.shapes.ROUNDED_RECTANGLE, {
          x, y: 1.4, w: 4.3, h: 3.2,
          fill: { color: palette.bgLight }, rectRadius: 0.15,
        });
        slide.addText(side.title, {
          x: x + 0.3, y: 1.6, w: 3.7, h: 0.5,
          fontSize: 16, fontFace: fontHeading, color: palette.primary, bold: true,
        });
        const bullets = side.items.map((item, idx) => ({
          text: item,
          options: { bullet: true, breakLine: idx < side.items.length - 1 },
        }));
        if (bullets.length) {
          slide.addText(bullets, {
            x: x + 0.3, y: 2.3, w: 3.7, h: 2,
            fontSize: 13, fontFace: fontBody, color: textColor,
          });
        }
      });
      break;
    }

    case "glass-card":
    case "content":
    default: {
      // Heading
      if (headings.h2) {
        slide.addText(headings.h2, {
          x: 0.8, y: 0.4, w: 8.4, h: 0.8,
          fontSize: 24, fontFace: fontHeading, color: textColor,
          bold: true, align: "left",
        });
      }

      const images = extractImages(section.body);
      const items = extractListItems(section.body);
      const hasImage = images.length > 0;

      if (hasImage && items.length > 0) {
        // Two-column: bullets left, image right
        const bullets = items.map((item, idx) => ({
          text: item,
          options: { bullet: true, breakLine: idx < items.length - 1 },
        }));
        slide.addText(bullets, {
          x: 0.8, y: 1.5, w: 4.2, h: 3.2,
          fontSize: 14, fontFace: fontBody, color: textColor,
          valign: "top",
        });
        const imgPath = resolveImagePath(images[0].src);
        try {
          if (fs.existsSync(imgPath)) {
            slide.addImage({
              path: imgPath, x: 5.5, y: 1.2, w: 4, h: 3.5,
              sizing: { type: "contain", w: 4, h: 3.5 },
            });
          }
        } catch (e) {
          console.warn(`  Warning: could not add image ${imgPath}`);
        }
      } else if (items.length > 0) {
        // Bullets only
        const bullets = items.map((item, idx) => ({
          text: item,
          options: { bullet: true, breakLine: idx < items.length - 1 },
        }));
        slide.addText(bullets, {
          x: 0.8, y: 1.5, w: 8.4, h: 3.5,
          fontSize: 14, fontFace: fontBody, color: textColor,
          valign: "top",
        });
      } else if (hasImage) {
        // Image only
        const imgPath = resolveImagePath(images[0].src);
        try {
          if (fs.existsSync(imgPath)) {
            slide.addImage({
              path: imgPath, x: 1.5, y: 1.2, w: 7, h: 3.8,
              sizing: { type: "contain", w: 7, h: 3.8 },
            });
          }
        } catch (e) {
          console.warn(`  Warning: could not add image ${imgPath}`);
        }
      }

      // Subtitle / h3
      if (headings.h3 && type !== "title") {
        slide.addText(headings.h3, {
          x: 0.8, y: 4.8, w: 8.4, h: 0.4,
          fontSize: 12, fontFace: fontBody, color: mutedColor,
        });
      }
      break;
    }
  }
}

// ---------------------------------------------------------------------------
// Write output
// ---------------------------------------------------------------------------
pres.writeFile({ fileName: outputFile }).then(() => {
  console.log(`Created: ${outputFile}`);
}).catch((err) => {
  console.error("Error writing pptx:", err);
  process.exit(1);
});
