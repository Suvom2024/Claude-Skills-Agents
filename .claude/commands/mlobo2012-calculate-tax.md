---
description: Calculate German business taxes — GewSt (Gewerbesteuer), GrESt (Grunderwerbsteuer), ESt (Einkommensteuer), KSt (Koerperschaftsteuer), and more
argument-hint: "<tax type and relevant figures>"
---

# /calculate-tax -- German Tax Calculator (Steuerrechner)

> If you see unfamiliar placeholders or need to check which tools are connected, see [CONNECTORS.md](../CONNECTORS.md).

Calculate German business and property taxes including Gewerbesteuer (GewSt), Grunderwerbsteuer (GrESt), Einkommensteuer (ESt), Koerperschaftsteuer (KSt), and Umsatzsteuer (USt).

**Haftungsausschluss:** Dieses Tool stellt keine Rechtsberatung im Sinne des § 2 Abs. 1 RDG dar. Dieses Tool ersetzt keine steuerliche Beratung durch einen Steuerberater.

## Invocation

```
/calculate-tax <tax type and figures>
```

Calculate: @$1

## What I Need From You

1. **Steuerart** (tax type): GewSt, GrESt, ESt, KSt, USt, KapErtrSt, ErbSt/SchenkSt
2. **Relevant figures**: income, purchase price, Hebesatz, etc.
3. **Rechtsform** (legal entity type): Einzelunternehmen, GmbH, UG, GmbH & Co. KG, etc.
4. **Standort** (location): Municipality for Hebesatz determination

## Tax Calculators

### 1. Gewerbesteuer (GewSt) -- Trade Tax

**Formula**: Gewerbeertrag x Steuermesszahl (3.5%) x Hebesatz

Steps:
1. Start with Gewinn aus Gewerbebetrieb
2. Apply Hinzurechnungen (§8 GewStG) and Kuerzungen (§9 GewStG)
3. Deduct Freibetrag: EUR 24,500 (only for Einzelunternehmen and Personengesellschaften, §11 Abs.1 Nr.1 GewStG)
4. Multiply by Steuermesszahl: 3.5% (§11 Abs.2 GewStG)
5. Multiply by municipal Hebesatz (minimum 200%, §16 Abs.4 GewStG)

Key Hebesaetze 2025:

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
| Monheim am Rhein | 250% |

**ESt-Anrechnung (§35 EStG)**: Einzelunternehmer can credit GewSt against ESt (factor 4.0 x Steuermessbetrag).

### 2. Grunderwerbsteuer (GrESt) -- Real Estate Transfer Tax

**Formula**: Kaufpreis x Landessteuersatz

| Bundesland | Steuersatz |
|-----------|-----------|
| Bayern | 3.5% |
| Sachsen | 3.5% |
| Baden-Wuerttemberg | 5.0% |
| Hamburg | 5.5% |
| Niedersachsen | 5.0% |
| Rheinland-Pfalz | 5.0% |
| Hessen | 6.0% |
| Berlin | 6.0% |
| Bremen | 5.0% |
| Mecklenburg-Vorpommern | 6.0% |
| Nordrhein-Westfalen | 6.5% |
| Saarland | 6.5% |
| Schleswig-Holstein | 6.5% |
| Brandenburg | 6.5% |
| Thueringen | 5.0% |
| Sachsen-Anhalt | 5.0% |

### 3. Einkommensteuer (ESt) -- Income Tax

**Grundfreibetrag 2025**: EUR 12,096 (§32a Abs.1 EStG)
**Tarif 2025** (§32a EStG):
- Bis EUR 12,096: 0%
- EUR 12,097 - EUR 17,443: 14% - 24% (progressiv)
- EUR 17,444 - EUR 66,760: 24% - 42% (progressiv)
- EUR 66,761 - EUR 277,825: 42%
- Ab EUR 277,826: 45% (Reichensteuer)

**Solidaritaetszuschlag**: 5.5% on ESt, but Freigrenze EUR 18,130 (Einzelveranlagung) / EUR 36,260 (Zusammenveranlagung)

### 4. Koerperschaftsteuer (KSt) -- Corporate Tax

**Steuersatz**: 15% flat (§23 Abs.1 KStG)
**Solidaritaetszuschlag**: 5.5% on KSt = effective 15.825%
**Effective total tax rate** (KSt + SolZ + GewSt): approximately 30% (varies by Hebesatz)

Example (Hebesatz 400%):
- KSt: 15.000%
- SolZ: 0.825%
- GewSt: 3.5% x 400% = 14.000%
- **Total: 29.825%**

### 5. Umsatzsteuer (USt) -- VAT

- Regelsteuersatz: 19% (§12 Abs.1 UStG)
- Ermaessigter Steuersatz: 7% (§12 Abs.2 UStG, Anlage 2)
- Kleinunternehmerregelung (§19 UStG): No USt if prior year revenue <EUR 22,000 AND current year expected <EUR 50,000

### 6. Kapitalertragsteuer (KapErtrSt)

- Steuersatz: 25% (§32d Abs.1 EStG)
- Solidaritaetszuschlag: 5.5% on KapErtrSt
- Kirchensteuer: 8% or 9% on KapErtrSt (depending on Bundesland)
- Sparerpauschbetrag: EUR 1,000 (single) / EUR 2,000 (joint, §20 Abs.9 EStG)
- Effective rate: 26.375% (without Kirchensteuer)

## Output Format

```markdown
## Steuerberechnung: [Steuerart]

**Rechtsform**: [GmbH / Einzelunternehmen / etc.]
**Standort**: [Stadt, Bundesland]
**Bemessungsgrundlage**: EUR [Betrag]

### Berechnung
| Position | Berechnung | Betrag (EUR) |
|----------|------------|-------------|
| [Schritt 1] | [Formel] | [x] |
| [Schritt 2] | [Formel] | [x] |
| **Steuer gesamt** | | **[x]** |

### Effektiver Steuersatz
[X]%

### Hinweise
- Aktualitaetswarnung: Rechtsstand März 2025
- Steuerliche Beratung durch Steuerberater empfohlen
- ELSTER-Fristen beachten
```
