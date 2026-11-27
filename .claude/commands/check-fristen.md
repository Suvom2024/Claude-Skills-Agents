---
description: Track legal deadlines (Fristen) and limitation periods (Verjaehrungsfristen) under German law
argument-hint: "<legal matter or deadline to check>"
---

# /check-fristen -- Fristen- und Verjaehrungsrechner (Deadline & Limitation Tracker)

> If you see unfamiliar placeholders or need to check which tools are connected, see [CONNECTORS.md](../CONNECTORS.md).

Track and calculate legal deadlines (Fristen) and limitation periods (Verjaehrungsfristen) under German law. Covers BGB limitation periods, procedural deadlines, tax filing deadlines, and more.

**Haftungsausschluss:** Dieses Tool stellt keine Rechtsberatung im Sinne des § 2 Abs. 1 RDG dar. Bitte konsultieren Sie einen zugelassenen Rechtsanwalt.

## Invocation

```
/check-fristen <legal matter or deadline description>
```

Check deadlines for: @$1

## What I Need From You

1. **Art der Frist** (type): Verjaehrungsfrist, Klagefrist, Einspruchsfrist, Widerrufsfrist, Steuerfrist, vertragliche Frist
2. **Rechtsgebiet** (area of law): Kaufrecht, Werkvertrag, Arbeitsrecht, Steuerrecht, etc.
3. **Relevantes Datum** (start date): When did the triggering event occur?
4. **Umstaende** (circumstances): Any special facts that might affect the deadline

## Verjaehrungsfristen (Limitation Periods)

### BGB General Limitation Periods

| Frist | Rechtsgrundlage | Anwendung |
|-------|----------------|-----------|
| **3 Jahre** (Regelverjaehrung) | §195 BGB | Default for most claims; begins at year-end (§199 BGB) |
| **10 Jahre** | §196 BGB | Rights in rem to land, claims to transfer of land ownership |
| **30 Jahre** | §197 BGB | Herausgabeansprueche from Eigentum, familien-/erbrechtliche Ansprueche, titulierte Ansprueche, Ansprueche aus vollstreckbaren Vergleichen |

### Special Limitation Periods

| Frist | Rechtsgrundlage | Anwendung |
|-------|----------------|-----------|
| **2 Jahre** | §438 Abs.1 Nr.3 BGB | Kaufrechtliche Maengelansprueche (Sachmangel) |
| **5 Jahre** | §438 Abs.1 Nr.2 BGB | Bauwerke und Sachen fuer Bauwerke |
| **30 Jahre** | §438 Abs.1 Nr.1 BGB | Dingliche Rechte Dritter (Sachmangel) |
| **2 Jahre** | §634a Abs.1 Nr.1 BGB | Werkvertrag (bewegliche Sachen) |
| **5 Jahre** | §634a Abs.1 Nr.2 BGB | Werkvertrag (Bauwerke) |
| **3 Jahre** | §634a Abs.1 Nr.3 BGB | Werkvertrag (sonstige) |
| **1 Jahr** | §§558-561 BGB | Mietrechtliche Ersatzansprueche (from Rueckgabe) |
| **6 Monate** | §626 Abs.2 BGB | Fristlose Kuendigung Arbeitsvertrag (Kenntniserlangung, but 2-Wochen-Frist for declaration) |

### Verjaehrungsbeginn (§199 BGB)

The standard 3-year limitation period begins at the **end of the year** in which:
1. The claim arose (Entstehung des Anspruchs), AND
2. The creditor knew or should have known about the claim and the debtor (Kenntnis/grob fahrlaessige Unkenntnis)

**Absolute maximum** (without knowledge): 10 years from Entstehung (§199 Abs.4 BGB)

### Critical Procedural Deadlines

| Frist | Rechtsgrundlage | ACHTUNG |
|-------|----------------|---------|
| **3 Wochen** | §4 KSchG | Kuendigungsschutzklage -- AUSSCHLUSSFRIST! |
| **2 Wochen** | §626 Abs.2 BGB | Fristlose Kuendigung (Erklaerungsfrist) |
| **14 Tage** | §355 BGB | Widerrufsrecht Verbraucher |
| **1 Monat** | §70 VwGO | Anfechtungsklage (Verwaltungsrecht) |
| **1 Monat** | §74 VwGO | Verpflichtungsklage |
| **1 Monat** | §339 StPO | Berufung Strafrecht |
| **1 Monat** | §517 ZPO | Berufung Zivilrecht |
| **1 Monat** | §548 ZPO | Revision Zivilrecht |
| **2 Wochen** | §569 ZPO | Sofortige Beschwerde |
| **72 Stunden** | Art. 33 DSGVO | Datenpanne-Meldepflicht |
| **3 Wochen** | §15a InsO | Insolvenzantrag (Zahlungsunfaehigkeit) |
| **6 Wochen** | §15a InsO | Insolvenzantrag (Ueberschuldung) |

### Hemmung und Neubeginn (§§203-213 BGB)

**Hemmung** (suspension -- clock stops):
- §203: Verhandlungen between parties
- §204: Rechtsverfolgung (filing suit, Mahnbescheid, etc.)
- §206: Hoehere Gewalt
- §207-208: Familienrechtliche Gruende

**Neubeginn** (restart -- clock resets to zero):
- §212 Abs.1 Nr.1: Anerkenntnis (acknowledgment by debtor)
- §212 Abs.1 Nr.2: Zwangsvollstreckung (enforcement action)

## Workflow

### Step 1: Identify the Applicable Frist
Based on the legal matter, determine which limitation period or deadline applies.

### Step 2: Calculate the Frist
- Determine the start date (Fristbeginn)
- Apply §§186-193 BGB for computation of time
- Note: §193 BGB -- if deadline falls on a Sunday, Samstag, or Feiertag, it extends to the next Werktag

### Step 3: Check for Hemmung/Neubeginn
- Were there negotiations (§203)?
- Was a Mahnbescheid or Klage filed (§204)?
- Any other Hemmungsgruende?

### Step 4: Calculate and Flag

## Output Format

```markdown
## Fristberechnung: [Angelegenheit]

### Anwendbare Frist
**Frist**: [Dauer]
**Rechtsgrundlage**: [§ BGB / Gesetz]
**Art**: [Verjaehrungsfrist / Ausschlussfrist / Prozessfrist]

### Berechnung
| Schritt | Datum / Detail |
|---------|---------------|
| Ausloesender Sachverhalt | [Datum] |
| Fristbeginn | [Datum] (ggf. Jahresende gemaess §199 BGB) |
| Hemmung/Neubeginn | [Falls zutreffend] |
| **Fristablauf** | **[DATUM]** |

### Verbleibende Zeit
[X Tage / Monate / Jahre]

### WARNUNG (falls zutreffend)
[Besondere Hinweise, insb. bei Ausschlussfristen]

### Handlungsempfehlung
[Was bis wann zu tun ist]
```
