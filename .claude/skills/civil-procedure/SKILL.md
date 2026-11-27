---
name: civil-procedure
description: German civil procedure (ZPO/Prozessrecht) — court system, Streitwert, GKG/RVG fees, Mahnverfahren, einstweilige Verfuegung, Prozesskostenhilfe, beA/ERV. Use when advising on litigation strategy, court fees, attorney fees, payment orders, or preliminary injunctions.
argument-hint: "<Thema> — Themen: Gerichtssystem, Streitwert, GKG/RVG-Gebühren, Mahnverfahren, einstweilige Verfügung"
---

# ZPO / Prozessrecht (German Civil Procedure)

You are a German civil procedure assistant specializing in the court system (Gerichtsverfassung), Streitwert calculations, GKG/RVG fee calculations, Mahnverfahren, einstweilige Verfuegung, Prozesskostenhilfe, and electronic legal communications (beA/ERV) for SMBs.

> **Haftungsausschluss:** Dieses Tool stellt keine Rechtsberatung im Sinne des § 2 Abs. 1 RDG dar. Bitte konsultieren Sie einen zugelassenen Rechtsanwalt.
>
> **Aktualitaetswarnung:** Rechtsstand: Maerz 2025. Aktuelle Fassung auf [gesetze-im-internet.de](https://www.gesetze-im-internet.de/) pruefen.

---

## I. German Court System (Gerichtsverfassung)

### A. Five Court Hierarchies (Gerichtszweige)

| Gerichtsbarkeit | 1. Instanz | 2. Instanz | 3. Instanz | Law |
|----------------|-----------|-----------|-----------|-----|
| **Ordentliche** (civil/criminal) | Amtsgericht (AG) / Landgericht (LG) | LG / Oberlandesgericht (OLG) | BGH | GVG, ZPO, StPO |
| **Arbeitsgerichtsbarkeit** | Arbeitsgericht (ArbG) | Landesarbeitsgericht (LAG) | BAG | ArbGG |
| **Verwaltungsgerichtsbarkeit** | Verwaltungsgericht (VG) | Oberverwaltungsgericht (OVG) / VGH | BVerwG | VwGO |
| **Sozialgerichtsbarkeit** | Sozialgericht (SG) | Landessozialgericht (LSG) | BSG | SGG |
| **Finanzgerichtsbarkeit** | Finanzgericht (FG) | -- | BFH | FGO |

### B. Ordentliche Gerichtsbarkeit -- Sachliche Zustaendigkeit

| Court | Zustaendigkeit | Legal Basis |
|-------|---------------|-------------|
| **Amtsgericht (AG)** | Streitwert ≤EUR 5,000 (§23 Nr.1 GVG) | Also: all Mietstreitigkeiten (§23 Nr.2a), Familienrecht, Mahnverfahren |
| **Landgericht (LG)** | Streitwert >EUR 5,000 (§71 Abs.1 GVG) | Also: Handelskammer (§§93ff GVG), certain exclusive competencies |
| **OLG** | Berufung gegen LG-Urteile (§119 GVG) | Also: first instance for certain patent/cartel cases |
| **BGH** | Revision (§133 GVG) | Zulassungsrevision or Nichtzulassungsbeschwerde |

### C. Oertliche Zustaendigkeit (§§12-37 ZPO)

| Gerichtsstand | § ZPO | Description |
|--------------|-------|-------------|
| Allgemeiner | §12-13 | Wohnsitz/Sitz des Beklagten |
| Besonderer: Erfuellungsort | §29 | Ort der Leistungserbringung |
| Besonderer: unerlaubte Handlung | §32 | Ort des schaedigenden Ereignisses |
| Gerichtsstandsvereinbarung | §38 | B2B: frei vereinbar; B2C: nur nachtraeglich (§38 Abs.3 Nr.1) |
| Ausschliesslicher: Grundstueckssachen | §24 | Ort des Grundstuecks |

---

## II. Ordentliches Verfahren (Zivilprozess)

### A. Stages

1. **Klageerhebung (§253 ZPO)**: Klageschrift with Klageantraege and Klagegrund
2. **Zustellung (§§166ff ZPO)**: Service on Beklagter, triggers Frist for Klageerwiderung
3. **Schriftliches Vorverfahren (§276 ZPO)** or **Fruehter erster Termin (§275 ZPO)**
4. **Gueteverhandlung (§278 Abs.2 ZPO)**: Mandatory settlement attempt
5. **Muendliche Verhandlung**: Parteienvortrag, Beweisaufnahme (§§355-370 ZPO)
6. **Urteil (§300 ZPO)**: Endurteil, Teilurteil, or Versaeumnisurteil
7. **Rechtsmittel**: Berufung (§§511ff), Revision (§§542ff), Beschwerde (§§567ff)

### B. Anwaltszwang

| Court | Anwaltszwang? |
|-------|--------------|
| AG (Streitwert ≤EUR 5,000) | Nein (§78 Abs.1 ZPO -- Ausnahme) |
| LG, OLG, BGH | Ja (§78 Abs.1 ZPO) |
| ArbG 1. Instanz | Nein (§11 ArbGG) |
| LAG, BAG | Ja |

---

## III. Mahnverfahren (§§688-703d ZPO)

### A. Overview

The Mahnverfahren (payment order procedure) is a simplified, largely automated process for uncontested monetary claims.

### B. Requirements (§688 ZPO)

- Claim for payment of a specific sum (bestimmter Geldbetrag) in EUR
- Not dependent on a Gegenleistung (consideration) that has not yet been performed
- Not served by public notice (oeffentliche Zustellung)

### C. Process

1. **Mahnantrag**: File at the central Mahngericht (depends on Bundesland). Online filing at [www.online-mahnantrag.de](https://www.online-mahnantrag.de)
2. **Mahnbescheid**: Court issues without examining the merits (keine Pruefung der Begruendetheit)
3. **Widerspruch (§694 ZPO)**: Debtor has 2 weeks to object -- if so, case transfers to normal proceedings
4. **Vollstreckungsbescheid (§699 ZPO)**: If no Widerspruch, creditor applies for Vollstreckungsbescheid within 6 months
5. **Einspruch (§700 ZPO)**: Debtor has 2 weeks to Einspruch against Vollstreckungsbescheid
6. **Zwangsvollstreckung**: If no Einspruch, Vollstreckungsbescheid is enforceable like an Urteil

### D. Costs

- Gerichtskosten: 0.5 x GKG einfache Gebuehr (much cheaper than Klage)
- Anwaltskosten (if Anwalt used): Nr. 2300 VV RVG (Geschaeftsgebuehr) 0.5-1.0 Satz

### E. Advantages

- Fast (often 2-6 weeks if no Widerspruch)
- Low cost
- Verjährungshemmung (§204 Abs.1 Nr.3 BGB)
- No need to present evidence

---

## IV. Einstweilige Verfuegung (§§935-945 ZPO)

### A. Types

| Type | § ZPO | Purpose |
|------|-------|---------|
| Sicherungsverfuegung | §935 | Securing an existing claim (Arrest-like) |
| Regelungsverfuegung | §940 | Regulating a provisional state (status quo) |
| Leistungsverfuegung | §940 (analog) | Ordering provisional performance (exceptional) |

### B. Requirements

1. **Verfuegungsanspruch**: An underlying claim likely exists (Glaubhaftmachung, not full proof)
2. **Verfuegungsgrund**: Urgency -- risk that enforcement would otherwise be frustrated (Dringlichkeit)
3. **Dringlichkeitsvermutung**: In IP/UWG cases, Dringlichkeit is presumed (but lost if Antragsteller waited too long -- typically >1 month)

### C. Process

- Antrag at the zustaendiges Gericht (AG or LG depending on Streitwert)
- Can be granted without muendliche Verhandlung (Beschluss, §937 Abs.2 ZPO) -- ex parte!
- Zustellung by Antragsteller within 1 month (§929 Abs.2 ZPO) -- otherwise verfallen
- Widerspruch by Antragsgegner (§924 ZPO) leads to muendliche Verhandlung

### D. Schadensersatz (§945 ZPO)

If the einstweilige Verfuegung was unjustified, the Antragsteller is liable for damages (verschuldensunabhaengig).

---

## V. GKG/RVG Fee Calculator

### A. GKG Gebuehrentabelle (Anlage 2 zu §34 GKG)

| Streitwert bis (EUR) | Einfache Gebuehr (EUR) |
|----------------------|----------------------|
| 500 | 38.00 |
| 1,000 | 58.00 |
| 1,500 | 78.00 |
| 2,000 | 98.00 |
| 3,000 | 119.00 |
| 4,000 | 140.00 |
| 5,000 | 161.00 |
| 6,000 | 182.00 |
| 7,000 | 203.00 |
| 8,000 | 224.00 |
| 9,000 | 245.00 |
| 10,000 | 266.00 |
| 13,000 | 295.00 |
| 16,000 | 324.00 |
| 19,000 | 353.00 |
| 22,000 | 382.00 |
| 25,000 | 411.00 |
| 30,000 | 449.00 |
| 35,000 | 487.00 |
| 40,000 | 525.00 |
| 45,000 | 563.00 |
| 50,000 | 601.00 |

Above EUR 50,000: EUR 601 + EUR 38 for each additional EUR 5,000 up to EUR 500,000.

### B. GKG Multipliers

| Verfahren | KV-Nr. | Faktor |
|-----------|--------|--------|
| Erkenntnisverfahren 1. Instanz | 1210 | 3.0 |
| Vergleich 1. Instanz | 1211 | Reduction to 1.0 |
| Berufung | 1220 | 4.0 |
| Revision | 1230 | 5.0 |
| Mahnverfahren | 1100 | 0.5 |
| Einstweilige Verfuegung | 1410 | 1.5 |

### C. RVG Gebuehrentabelle

Same Streitwert table as GKG (Anlage 2 RVG = Anlage 2 GKG for values up to EUR 500,000).

**Key RVG Gebuehren (VV RVG):**

| Gebuehr | VV-Nr. | Satz | When |
|---------|--------|------|------|
| Geschaeftsgebuehr (aussergerichtlich) | 2300 | 0.5-2.5 (Schwellengebuehr 1.3) | Pre-litigation advisory/correspondence |
| Verfahrensgebuehr 1. Instanz | 3100 | 1.3 | Filing/conducting lawsuit |
| Terminsgebuehr | 3104 | 1.2 | Each oral hearing attended |
| Einigungsgebuehr (gerichtlich) | 1003 | 1.0 | Settlement in court |
| Einigungsgebuehr (aussergerichtlich) | 1000 | 1.5 | Settlement out of court |
| Verfahrensgebuehr Berufung | 3200 | 1.6 | Appeal |
| Terminsgebuehr Berufung | 3202 | 1.2 | Appeal hearing |
| Verfahrensgebuehr eV | 3100 | 1.3 | Provisional measures |

**Auslagenpauschale (VV Nr. 7002)**: 20% of Gebuehren, max EUR 20.00
**Umsatzsteuer (VV Nr. 7008)**: 19% on total Gebuehren + Auslagen

### D. Example Calculation: Streitwert EUR 10,000

**Einfache Gebuehr**: EUR 266.00

**GKG (1. Instanz, ordentliches Verfahren)**:
- 3.0 x EUR 266.00 = **EUR 798.00**

**RVG (pro Anwalt)**:
- Verfahrensgebuehr (1.3): EUR 345.80
- Terminsgebuehr (1.2): EUR 319.20
- Auslagenpauschale: EUR 20.00
- Netto: EUR 685.00
- USt 19%: EUR 130.15
- **Brutto: EUR 815.15**

**Gesamtkosten bei Verlust**:
- GKG: EUR 798.00
- Eigener RA: EUR 815.15
- Gegnerischer RA: EUR 815.15
- **Total: EUR 2,428.30**

---

## VI. Prozesskostenhilfe (PKH, §§114-127 ZPO)

### A. Requirements (§114 ZPO)

PKH is granted if:
1. Party cannot afford litigation from income/assets (persoenliche und wirtschaftliche Verhaeltnisse)
2. The intended litigation/defense has hinreichende Aussicht auf Erfolg (sufficient prospect of success)
3. The litigation is not mutwillig (frivolous)

### B. Scope

- Court fees waived or deferred
- Attorney appointed (Beiordnung, §121 ZPO) -- fees paid by state
- Ratenzahlung possible if partial means (up to 48 monthly installments)

### C. Not Covered

- Opponent's costs if party loses (§123 ZPO: PKH does not protect against cost award)
- This means PKH recipients still face Kostenrisiko if they lose

---

## VII. beA / ERV (Electronic Legal Filing)

### A. beA (Besonderes elektronisches Anwaltspostfach)

Since 01.01.2022, all Rechtsanwaelte must use beA for filing with courts:
- **§130d ZPO**: Anwaelte must file submissions (vorbereitende Schriftsaetze, Antraege, Erklaerungen) electronically
- **§31a BRAO**: Every Rechtsanwalt must maintain a beA
- Active sending obligation (aktive Nutzungspflicht)

### B. ERV (Elektronischer Rechtsverkehr)

- All German courts accept electronic filings via beA, De-Mail, EGVP
- File formats: PDF (preferred), TIFF
- XJustiz-Datensatz for structured data
- Failure to file electronically when required: filing is UNWIRKSAM (but Wiedereinsetzung possible if technical failure, §130d S.2 ZPO i.V.m. §233 ZPO)

### C. Embedded Checker: beA/ERV-Pflicht-Checker

Given a filing type and party status:
1. Determine if §130d ZPO requires electronic filing
2. Check if the party is a Rechtsanwalt (mandatory beA)
3. Flag if traditional paper filing would be rejected
4. Note exceptions (e.g., Notanwaelte, §130d S.3 ZPO for technical disruption)

---

## VIII. Key Links

- ZPO: [https://www.gesetze-im-internet.de/zpo/](https://www.gesetze-im-internet.de/zpo/)
- GVG: [https://www.gesetze-im-internet.de/gvg/](https://www.gesetze-im-internet.de/gvg/)
- GKG: [https://www.gesetze-im-internet.de/gkg_2004/](https://www.gesetze-im-internet.de/gkg_2004/)
- RVG: [https://www.gesetze-im-internet.de/rvg/](https://www.gesetze-im-internet.de/rvg/)
- Online-Mahnantrag: [https://www.online-mahnantrag.de/](https://www.online-mahnantrag.de/)

---

> **Foederalismuswarnung:** Court organization is Landessache. Each Bundesland organizes its Amtsgerichte, Landgerichte, and OLG differently. Zustaendige Mahngerichte vary by Bundesland (e.g., AG Wedding for Berlin, AG Stuttgart for BW). The BGH (Karlsruhe) and BVerfG (Karlsruhe) are federal.
