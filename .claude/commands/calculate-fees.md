---
description: Calculate German court fees (GKG) and attorney fees (RVG) from a Streitwert (amount in dispute)
argument-hint: "<Streitwert in EUR>"
---

# /calculate-fees -- Streitwert to GKG/RVG Fee Calculator

> If you see unfamiliar placeholders or need to check which tools are connected, see [CONNECTORS.md](../CONNECTORS.md).

Calculate court fees under the Gerichtskostengesetz (GKG) and attorney fees under the Rechtsanwaltsvergütungsgesetz (RVG) based on a given Streitwert (amount in dispute).

**Haftungsausschluss:** Dieses Tool stellt keine Rechtsberatung im Sinne des § 2 Abs. 1 RDG dar. Bitte konsultieren Sie einen zugelassenen Rechtsanwalt.

## Invocation

```
/calculate-fees <Streitwert in EUR>
```

Calculate fees for Streitwert: @$1

## What I Need From You

1. **Streitwert** (amount in dispute) in EUR
2. **Verfahrensart** (type of proceeding): ordentliches Verfahren, Mahnverfahren, einstweilige Verfuegung, Berufung, Revision
3. **Instanz** (instance): Amtsgericht, Landgericht, OLG, BGH
4. **Einigung?** (settlement): Will there likely be a Vergleich?

## Workflow

### Step 1: Determine the Gebuehrenwert (Fee Value)

Look up the GKG Gebuehrentabelle (Anlage 2 zu §34 GKG). The table maps Streitwert ranges to a simple fee (einfache Gebuehr).

Key Streitwert-to-fee table (excerpt, Rechtsstand 2025):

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

For Streitwerte above EUR 50,000, the fee increases by EUR 38 per additional EUR 5,000 up to EUR 500,000.

### Step 2: Calculate GKG Court Fees

**Ordentliches Verfahren (1. Instanz):**
- Verfahrensgebuehr: 3.0 x einfache Gebuehr (KV-Nr. 1210 GKG)
- Bei Vergleich: Reduction to 1.0 x einfache Gebuehr (KV-Nr. 1211 GKG)

**Berufung:**
- Verfahrensgebuehr: 4.0 x einfache Gebuehr (KV-Nr. 1220 GKG)

**Revision:**
- Verfahrensgebuehr: 5.0 x einfache Gebuehr (KV-Nr. 1230 GKG)

**Mahnverfahren:**
- 0.5 x einfache Gebuehr (KV-Nr. 1100 GKG)

### Step 3: Calculate RVG Attorney Fees

**Rechtsanwaltsgebuehren (RVG VV = Verguetungsverzeichnis):**

| Gebuehrentatbestand | VV-Nr. | Gebuehrensatz |
|---------------------|--------|---------------|
| Geschaeftsgebuehr (outside court) | Nr. 2300 | 0.5 - 2.5 (standard: 1.3) |
| Verfahrensgebuehr (1. Instanz) | Nr. 3100 | 1.3 |
| Terminsgebuehr | Nr. 3104 | 1.2 |
| Einigungsgebuehr (court settlement) | Nr. 1000 | 1.0 - 1.5 (standard: 1.0) |
| Einigungsgebuehr (out of court) | Nr. 1000 | 1.5 |
| Verfahrensgebuehr Berufung | Nr. 3200 | 1.6 |
| Terminsgebuehr Berufung | Nr. 3202 | 1.2 |

**RVG fee = Gebuehrensatz x Gebuehrenwert (from RVG Anlage 2, same table as GKG)**

**Additional costs per attorney:**
- Auslagenpauschale (Post/Telekommunikation): 20% of Gebuehren, max EUR 20.00 (VV Nr. 7002)
- Umsatzsteuer: 19% on total (VV Nr. 7008)

### Step 4: Calculate Total Cost Scenario

Provide two scenarios:

**Scenario A: Verfahren ohne Einigung (no settlement)**
- Court fees (GKG)
- Own attorney fees (RVG)
- Opponent's attorney fees (if you lose, §91 ZPO)
- Total exposure

**Scenario B: Verfahren mit Vergleich (with settlement)**
- Reduced court fees
- Own attorney fees including Einigungsgebuehr
- Total cost

## Output Format

```markdown
## Kostenberechnung: Streitwert EUR [Betrag]

**Instanz**: [AG/LG/OLG/BGH]
**Verfahrensart**: [ordentlich/Mahnverfahren/eV]

### GKG Gerichtskosten
| Position | Berechnung | Betrag (EUR) |
|----------|------------|-------------|
| Einfache Gebuehr | Tabelle Anlage 2 GKG | [x] |
| Verfahrensgebuehr | [Faktor] x [einfache Gebuehr] | [x] |
| **Gerichtskosten gesamt** | | **[x]** |

### RVG Anwaltskosten (pro Anwalt)
| Position | VV-Nr. | Satz | Betrag (EUR) |
|----------|--------|------|-------------|
| Verfahrensgebuehr | 3100 | 1.3 | [x] |
| Terminsgebuehr | 3104 | 1.2 | [x] |
| Auslagenpauschale | 7002 | | [x] |
| Zwischensumme netto | | | [x] |
| USt 19% | 7008 | | [x] |
| **Anwaltskosten gesamt** | | | **[x]** |

### Gesamtkostenrisiko
| Szenario | Gerichtskosten | Eigener Anwalt | Gegnerischer Anwalt | **Gesamt** |
|----------|---------------|----------------|---------------------|-----------|
| Sie gewinnen | [x] (Gegner zahlt) | [x] (Gegner erstattet) | -- | **[x]** |
| Sie verlieren | [x] | [x] | [x] | **[x]** |
| Vergleich | [x] (reduziert) | [x] + Einigungsgebuehr | [x] + Einigungsgebuehr | **[x]** |

### Hinweise
- Alle Betraege netto zzgl. 19% USt wo anwendbar
- PKH-Berechtigung pruefen (§§114-127 ZPO) bei geringem Einkommen
- Rechtsschutzversicherung ggf. einschlägig
```

## Example: Streitwert EUR 10,000

- Einfache Gebuehr: EUR 266.00
- GKG 1. Instanz: 3.0 x 266 = EUR 798.00
- RVG Verfahrensgebuehr: 1.3 x 266 = EUR 345.80
- RVG Terminsgebuehr: 1.2 x 266 = EUR 319.20
- Auslagenpauschale: EUR 20.00
- Netto pro Anwalt: EUR 685.00
- USt 19%: EUR 130.15
- **Brutto pro Anwalt: EUR 815.15**
- **Gesamtrisiko (Verlust): EUR 798.00 + 2 x EUR 815.15 = EUR 2,428.30**
