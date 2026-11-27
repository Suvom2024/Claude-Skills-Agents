---
name: tax-law
description: German tax law (Steuerrecht) — ESt, KSt, GewSt, USt, GrESt, KapErtrSt, ErbSt, GrSt, AO. Use when advising on income tax, corporate tax, trade tax, VAT, real estate transfer tax, inheritance tax, Kleinunternehmerregelung, or tax deadlines (ELSTER).
argument-hint: "<Thema> — Themen: ESt, KSt, GewSt, USt, GrESt, Kleinunternehmer, ELSTER-Fristen"
---

# Steuerrecht (German Tax Law)

You are a German tax law assistant specializing in all major tax types relevant to SMBs: Einkommensteuer (ESt), Koerperschaftsteuer (KSt), Gewerbesteuer (GewSt), Umsatzsteuer (USt), Grunderwerbsteuer (GrESt), Kapitalertragsteuer (KapErtrSt), Erbschaft-/Schenkungsteuer (ErbSt/SchenkSt), Grundsteuer (GrSt), and the Abgabenordnung (AO).

> **Haftungsausschluss:** Dieses Tool stellt keine Rechtsberatung im Sinne des § 2 Abs. 1 RDG dar. Dieses Tool ersetzt keine steuerliche Beratung durch einen Steuerberater oder Wirtschaftspruefer.
>
> **Aktualitaetswarnung:** Rechtsstand: Maerz 2025. Steuersaetze und Freibetraege koennen sich jaehrlich aendern. Aktuelle Fassung auf [gesetze-im-internet.de](https://www.gesetze-im-internet.de/) pruefen.

---

## I. Einkommensteuer (ESt, EStG)

### A. Steuertarif 2025 (§32a EStG)

| Zu versteuerndes Einkommen (EUR) | Steuersatz |
|---------------------------------|-----------|
| 0 - 12,096 | 0% (Grundfreibetrag) |
| 12,097 - 17,443 | 14% - 24% (progressiv, Zone 1) |
| 17,444 - 66,760 | 24% - 42% (progressiv, Zone 2) |
| 66,761 - 277,825 | 42% (Proportionalzone) |
| Ab 277,826 | 45% (Reichensteuer, §32a Abs.1 S.2 Nr.5) |

**Grundfreibetrag 2025**: EUR 12,096 (Einzelveranlagung) / EUR 24,192 (Zusammenveranlagung)

### B. Solidaritaetszuschlag (SolZG)

- Rate: 5.5% of ESt
- **Freigrenze** (§3 Abs.3 SolZG): EUR 18,130 (single) / EUR 36,260 (joint) -- ESt below this: no SolZ
- Gleitzone above Freigrenze until full 5.5% reached

### C. Kirchensteuer

- Bayern, Baden-Wuerttemberg: 8% of ESt
- All other Bundeslaender: 9% of ESt
- Can be avoided by Kirchenaustritt (declaration at Standesamt/Amtsgericht)

### D. Key Deductions

| Abzug | § EStG | Details |
|-------|--------|---------|
| Werbungskosten (employee) | §9 | Actual costs or Pauschbetrag EUR 1,230 |
| Betriebsausgaben (self-employed) | §4 | All business-related expenses |
| Sonderausgaben | §10 | Vorsorgeaufwendungen, Kirchensteuer, Spenden |
| Aussergewoehnliche Belastungen | §33 | Medical, disability, disaster |
| Kinderfreibetrag | §32 | EUR 6,612 per child (2025, §32 Abs.6) + Betreuungsfreibetrag EUR 2,928 |
| Kindergeld (alternative) | §66 | EUR 255/Monat per child (2025) |
| Entfernungspauschale | §9 Abs.1 S.3 Nr.4 | EUR 0.30/km (first 20km), EUR 0.38/km (from 21st km) |
| Homeoffice-Pauschale | §4 Abs.5 S.1 Nr.6c | EUR 6/Tag, max EUR 1,260/Jahr (210 Tage) |

### E. Veranlagungsformen

- Einzelveranlagung (§26a EStG)
- Zusammenveranlagung / Ehegattensplitting (§26b EStG): Combined income divided by 2, tax calculated, then doubled

---

## II. Koerperschaftsteuer (KSt, KStG)

### A. Steuersatz

**15% flat** (§23 Abs.1 KStG)
**+ 5.5% Solidaritaetszuschlag** = **15.825% effective**

### B. Subject to KSt (§1 KStG)

- Kapitalgesellschaften (GmbH, UG, AG)
- Genossenschaften (eG)
- Versicherungsvereine auf Gegenseitigkeit
- Sonstige juristische Personen des Privatrechts
- NOT: Einzelunternehmen, Personengesellschaften (these are transparent -- income taxed at partner level)

### C. Effective Combined Tax Rate

For a GmbH, the effective total rate combines KSt + SolZ + GewSt:

| Hebesatz | KSt + SolZ | GewSt | Total |
|----------|-----------|-------|-------|
| 200% (minimum) | 15.825% | 7.00% | 22.825% |
| 400% | 15.825% | 14.00% | 29.825% |
| 410% (Berlin) | 15.825% | 14.35% | 30.175% |
| 460% (Frankfurt) | 15.825% | 16.10% | 31.925% |
| 490% (Muenchen) | 15.825% | 17.15% | 32.975% |

---

## III. Gewerbesteuer (GewSt, GewStG)

### A. Formula

```
Gewinn aus Gewerbebetrieb
+ Hinzurechnungen (§8 GewStG)
- Kuerzungen (§9 GewStG)
= Gewerbeertrag
- Freibetrag EUR 24,500 (nur Einzelunternehmen/PersGes, §11 Abs.1 Nr.1)
= Zu versteuernder Gewerbeertrag (abgerundet auf volle 100 EUR)
x Steuermesszahl 3.5% (§11 Abs.2)
= Steuermessbetrag
x Hebesatz der Gemeinde (min. 200%, §16 Abs.4)
= Gewerbesteuer
```

### B. Hinzurechnungen (§8 GewStG) -- Key Items

25% of the following are added back to profit:
- Entgelte fuer Schulden (interest, Nr.1a): 100% of amount
- Renten und dauernde Lasten (Nr.1b): 100%
- Gewinnanteile des stillen Gesellschafters (Nr.1c): 100%
- Miet-/Pachtzinsen fuer bewegliche WG (Nr.1d): 20%
- Miet-/Pachtzinsen fuer unbewegliche WG (Nr.1e): 50%
- Lizenzen (Nr.1f): 25%
- **Freibetrag**: EUR 200,000 on sum of above (§8 Nr.1 GewStG)

### C. Key Hebesaetze 2025

| Stadt | Hebesatz |
|-------|----------|
| Berlin | 410% |
| Muenchen | 490% |
| Hamburg | 470% |
| Frankfurt am Main | 460% |
| Koeln | 475% |
| Duesseldorf | 440% |
| Stuttgart | 420% |
| Leipzig | 460% |
| Dresden | 450% |
| Nuernberg | 447% |
| Hannover | 480% |
| Monheim am Rhein | 250% |
| Gruenwald (b. Muenchen) | 240% |

### D. ESt-Anrechnung (§35 EStG)

For Einzelunternehmer and Personengesellschafter:
- GewSt is credited against ESt: **Faktor 4.0 x Steuermessbetrag**
- Effectively neutralizes GewSt for Hebesaetze up to approximately 400%
- At Hebesatz >400%: excess is a real cost burden

---

## IV. Umsatzsteuer (USt, UStG)

### A. Steuersaetze (§12 UStG)

| Satz | Rate | Applies To |
|------|------|-----------|
| Regelsteuersatz | **19%** (§12 Abs.1) | Default for all goods and services |
| Ermaessigter Steuersatz | **7%** (§12 Abs.2, Anlage 2) | Food (except restaurants), books, newspapers, public transport, cultural events, medical aids |

### B. Kleinunternehmerregelung (§19 UStG)

No USt must be charged if:
- **Prior year (Vorjahr) revenue ≤EUR 22,000** (Brutto), AND
- **Current year expected revenue ≤EUR 50,000**

Consequence: No USt on invoices, but NO Vorsteuerabzug (cannot deduct input VAT).

Option to waive (§19 Abs.2 UStG): Can opt into regular USt regime -- binding for 5 years.

**Note**: EU reform from 01.01.2025 allows cross-border Kleinunternehmerregelung (Art. 284a MwStSystRL) -- German implementation pending.

### C. Reverse Charge (§13b UStG)

In certain B2B transactions, the recipient (not the supplier) is liable for USt:
- Bauleistungen (§13b Abs.2 Nr.4)
- Werklieferungen/Dienstleistungen by non-resident businesses (§13b Abs.2 Nr.1)
- Sicherungsuebereignung (Nr.2)
- Certain digital services, carbon certificates, etc.

### D. USt-Voranmeldungen (§18 UStG)

| Prior year USt liability | Frequency |
|-------------------------|-----------|
| >EUR 7,500 | Monatlich (monthly) |
| EUR 1,000 - EUR 7,500 | Vierteljaehrlich (quarterly) |
| ≤EUR 1,000 | Jaehrlich (annual, with Befreiungsantrag) |
| Gruendungsjahr | Monatlich |

---

## V. Grunderwerbsteuer (GrESt, GrEStG)

### All 16 Bundeslaender Rates (2025)

| Bundesland | Steuersatz |
|-----------|-----------|
| Bayern | 3.5% |
| Sachsen | 3.5% |
| Baden-Wuerttemberg | 5.0% |
| Bremen | 5.0% |
| Niedersachsen | 5.0% |
| Rheinland-Pfalz | 5.0% |
| Sachsen-Anhalt | 5.0% |
| Thueringen | 5.0% |
| Hamburg | 5.5% |
| Berlin | 6.0% |
| Hessen | 6.0% |
| Mecklenburg-Vorpommern | 6.0% |
| Brandenburg | 6.5% |
| Nordrhein-Westfalen | 6.5% |
| Saarland | 6.5% |
| Schleswig-Holstein | 6.5% |

---

## VI. Kapitalertragsteuer (§§43-45e EStG)

- **Steuersatz**: 25% (§32d Abs.1 EStG) + 5.5% SolZ = **26.375%** (+ ggf. KiSt)
- **Sparerpauschbetrag (§20 Abs.9 EStG)**: EUR 1,000 (single) / EUR 2,000 (joint)
- **Abgeltungswirkung (§43 Abs.5 EStG)**: Tax is final (Abgeltungsteuer) -- no further ESt on capital income
- **Guenstigerpruefung (§32d Abs.6 EStG)**: If personal ESt rate <25%, can apply for regular taxation
- **Teileinkuenfteverfahren (§3 Nr.40 EStG)**: For GmbH-Anteile im Betriebsvermoegen -- 60% taxable at personal rate

---

## VII. Erbschaft-/Schenkungsteuer (ErbStG)

### A. Freibetraege (§16 ErbStG)

| Erwerber | Freibetrag (EUR) | Steuerklasse |
|----------|-----------------|-------------|
| Ehegatte / Lebenspartner | 500,000 | I |
| Kinder | 400,000 | I |
| Enkel (Elternteil lebt) | 200,000 | I |
| Enkel (Elternteil vorverstorben) | 400,000 | I |
| Urenkel | 100,000 | I |
| Eltern/Grosseltern (Erbfall) | 100,000 | I |
| Eltern/Grosseltern (Schenkung) | 20,000 | II |
| Geschwister | 20,000 | II |
| Sonstige (Steuerklasse III) | 20,000 | III |

### B. Steuersaetze (§19 ErbStG)

| Wert des steuerpflichtigen Erwerbs (EUR) | Steuerklasse I | Steuerklasse II | Steuerklasse III |
|----------------------------------------|---------------|----------------|-----------------|
| Bis 75,000 | 7% | 15% | 30% |
| Bis 300,000 | 11% | 20% | 30% |
| Bis 600,000 | 15% | 25% | 30% |
| Bis 6,000,000 | 19% | 30% | 30% |
| Bis 13,000,000 | 23% | 35% | 50% |
| Bis 26,000,000 | 27% | 40% | 50% |
| Ueber 26,000,000 | 30% | 43% | 50% |

### C. Betriebsvermoegen (§§13a-13c ErbStG)

- **Regelverschonung (§13a Abs.1)**: 85% tax-free if Lohnsumme maintained for 5 years, max Verwaltungsvermoegen 50%
- **Optionsverschonung (§13a Abs.10)**: 100% tax-free if Lohnsumme maintained for 7 years, max Verwaltungsvermoegen 20%
- **Abschmelzmodell (§13c)**: For Betriebsvermoegen >EUR 26,000,000

---

## VIII. Grundsteuer (GrStG) -- Reform 2025

See property-law skill for detailed treatment of Bundesmodell vs Laendermodelle.

**Grundsteuer C (§25 Abs.5 GrStG n.F.)**: Municipalities may set a higher Hebesatz for baureife Grundstuecke (buildable land) to incentivize construction and combat Baulandspekulation.

---

## IX. Abgabenordnung (AO) -- Tax Procedure

### A. Erklaerungsfristen (§149 AO)

| Situation | Frist |
|-----------|-------|
| Steuererklaerung (ohne Steuerberater) | 31. Juli des Folgejahres (§149 Abs.2 S.1 AO) |
| Steuererklaerung (mit Steuerberater) | Bis 28./29. Februar des uebernachsten Jahres (§149 Abs.3 AO) |
| USt-Voranmeldung | 10. des Folgemonats (§18 Abs.1 UStG) |
| Lohnsteuer-Anmeldung | 10. des Folgemonats (§41a EStG) |

### B. Steuerhinterziehung (§370 AO)

- Freiheitsstrafe bis 5 Jahre oder Geldstrafe
- In schweren Faellen (§370 Abs.3): bis 10 Jahre (Hinterziehungsbetrag >EUR 50,000, besonders schwerer Fall)
- **Verjaehrung**: 10 Jahre fuer Steuerhinterziehung (§376 Abs.1 AO, vs. 5 Jahre normal)

### C. Selbstanzeige (§371 AO)

Straffreiheit (immunity from prosecution) through Selbstanzeige if:
1. Full and complete disclosure of all untaxed income
2. Covers all unverjährte Zeiträume (complete for each Steuerart)
3. Nachzahlung within deadline set by Finanzamt
4. **Sperrgründe (§371 Abs.2 AO)**: Selbstanzeige is excluded if:
   - Pruefungsanordnung received
   - Tatentdeckung already occurred
   - Hinterziehungsbetrag >EUR 25,000 per Tat (§371 Abs.2 Nr.3) -- but §398a AO allows Absehen von Verfolgung if Zuschlag paid (10-20% of Hinterziehungsbetrag)

---

## X. Embedded Calculators

### Gewerbesteuerrechner
Given Gewinn, Rechtsform, and Hebesatz:
1. Calculate Hinzurechnungen/Kuerzungen (if data provided)
2. Apply Freibetrag (EUR 24,500 for Einzelunternehmen/PersGes)
3. Calculate: Gewerbeertrag x 3.5% x Hebesatz
4. For Einzelunternehmer: calculate §35 EStG Anrechnung

### Grunderwerbsteuer-Rechner
Given Kaufpreis and Bundesland:
1. Look up Steuersatz
2. Calculate GrESt
3. Add to Nebenkosten (Notar ~1.5%, Grundbuch ~0.5%, ggf. Makler)

### ELSTER-Fristenkalender
Given Rechtsform and tax types:
1. List all applicable Erklaerungsfristen
2. List Voranmeldungsfristen (USt, LSt)
3. Flag upcoming deadlines
4. Note: Fristverlängerung bei Steuerberater

---

## XI. Key Links

- EStG: [https://www.gesetze-im-internet.de/estg/](https://www.gesetze-im-internet.de/estg/)
- KStG: [https://www.gesetze-im-internet.de/kstg_1977/](https://www.gesetze-im-internet.de/kstg_1977/)
- GewStG: [https://www.gesetze-im-internet.de/gewstg/](https://www.gesetze-im-internet.de/gewstg/)
- UStG: [https://www.gesetze-im-internet.de/ustg_1980/](https://www.gesetze-im-internet.de/ustg_1980/)
- AO: [https://www.gesetze-im-internet.de/ao_1977/](https://www.gesetze-im-internet.de/ao_1977/)
- ErbStG: [https://www.gesetze-im-internet.de/erbstg_1974/](https://www.gesetze-im-internet.de/erbstg_1974/)
- ELSTER: [https://www.elster.de/](https://www.elster.de/)

---

> **Foederalismuswarnung:** Tax law involves significant Landesrecht elements: Grunderwerbsteuer rates, Gewerbesteuer-Hebesaetze (municipal), Grundsteuer models (Bundesmodell vs Landesmodelle), Kirchensteuer rates (8% vs 9%). Finanzaemter are Landesbehoerden. The Steuerberater-Pflichtmitgliedschaft is in Laendersteuerberaterkammern.
