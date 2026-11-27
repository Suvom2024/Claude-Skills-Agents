---
description: Analyze AGB (Allgemeine Geschaeftsbedingungen) clauses against §§305-310 BGB — schwarze Liste, graue Liste, Generalklausel
argument-hint: "<AGB text or file>"
---

# /check-agb -- AGB-Klauselpruefer (Standard Terms Clause Analysis)

> If you see unfamiliar placeholders or need to check which tools are connected, see [CONNECTORS.md](../CONNECTORS.md).

Analyze Allgemeine Geschaeftsbedingungen (General Terms and Conditions) against the BGB AGB-Kontrolle framework (§§305-310 BGB). Identify void, voidable, and risky clauses.

**Haftungsausschluss:** Dieses Tool stellt keine Rechtsberatung im Sinne des § 2 Abs. 1 RDG dar. Bitte konsultieren Sie einen zugelassenen Rechtsanwalt.

## Invocation

```
/check-agb <AGB text, file, or URL>
```

Analyze the AGB: @$1

## What I Need From You

1. **AGB text**: Paste, upload, or link the AGB
2. **B2B oder B2C?** -- This determines the intensity of the AGB-Kontrolle
3. **Verwender oder Vertragspartner?** -- Are you the one using these AGB or reviewing a counterparty's AGB?
4. **Branche?** -- Industry context affects reasonableness assessment

## Workflow

### Step 1: Einbeziehungskontrolle (§305 BGB)

Check whether the AGB were properly incorporated:
- §305 Abs.2 BGB: Was the other party explicitly notified? Could they take note in reasonable manner?
- §305 Abs.3 BGB: Special requirements for framework agreements
- §305a BGB: Requirements for transport and energy AGB
- §305b BGB: Individualabrede (individual agreement) takes priority over AGB
- §305c Abs.1 BGB: Ueberraschende Klauseln (surprising clauses) are not part of the contract

### Step 2: Schwarze Liste -- §309 BGB (Absolute Prohibitions)

Check every clause against the absolute prohibitions (B2C). For each match, the clause is VOID:

| §309 Nr. | Prohibition | German Term |
|-----------|-------------|-------------|
| Nr. 1 | Short-term price increases (<4 months) | Kurzfristige Preiserhoehungen |
| Nr. 2 | Unreasonable right to withhold performance | Leistungsverweigerungsrechte |
| Nr. 3 | Unreasonable right to set off | Aufrechnungsverbote |
| Nr. 4 | Unreasonable right to avoid performance | Mahnung, Fristsetzung |
| Nr. 5 | Lump-sum damages claims | Pauschalisierung von Schadensersatz |
| Nr. 6 | Excessive contractual penalties | Vertragsstrafe |
| Nr. 7a | Exclusion of liability for body/health injury | Haftung Koerper/Gesundheit |
| Nr. 7b | Exclusion of liability for gross negligence | Haftung grobe Fahrlaessigkeit |
| Nr. 8a | Exclusion of statutory rights for defects | Gewaehrleistungsausschluss |
| Nr. 8b | Limiting defect claims to nacherfuellung only | Beschraenkung auf Nacherfuellung |
| Nr. 9 | Duration restrictions on recurring obligations | Laufzeitbindung (>2yr initial, >1yr extension, >3mo notice) |
| Nr. 10 | Change of counterparty without cause | Vertragspartnerwechsel |
| Nr. 11 | Proxy for declarations of intent | Vertretung fuer Erklaerungen |
| Nr. 12 | Shift of burden of proof | Beweislast |
| Nr. 13 | Form requirements for notices/declarations | Formvorschriften |

### Step 3: Graue Liste -- §308 BGB (Presumptively Invalid)

Check clauses against presumptively invalid terms (rebuttable, but strong presumption):

| §308 Nr. | Presumption | German Term |
|-----------|-------------|-------------|
| Nr. 1 | Unreasonably long acceptance/performance deadlines | Annahme- und Leistungsfrist |
| Nr. 2 | Unreasonably long Nachfrist | Nachfrist |
| Nr. 3 | Unreasonable right to withdraw | Ruecktrittsvorbehalt |
| Nr. 4 | Unreasonable right to modify performance | Aenderungsvorbehalt |
| Nr. 5 | Fictitious declarations of intent | Fingierte Erklaerungen |
| Nr. 6 | Receipt fiction | Zugangsfiktion |
| Nr. 7 | Winding up of the contract | Abwicklung des Vertrags |
| Nr. 8 | Exclusion of right to terminate for cause | Ausschluss der Kuendigung |

### Step 4: Generalklausel -- §307 BGB (General Reasonableness)

For all remaining clauses, apply the general test:
- §307 Abs.1 S.1: Does the clause unreasonably disadvantage the other party (unangemessene Benachteiligung)?
- §307 Abs.1 S.2: Is the clause clear and comprehensible (Transparenzgebot)?
- §307 Abs.2 Nr.1: Does it deviate from essential principles of statutory law (wesentliche Grundgedanken)?
- §307 Abs.2 Nr.2: Does it restrict essential rights/duties to the point of endangering the contract purpose (Kardinalpflichten)?

### Step 5: B2B Special Rules

For B2B contracts, note:
- §§308-309 do NOT apply directly but serve as **Indizwirkung** (indicative effect) via §307 BGB
- Higher threshold for unangemessene Benachteiligung -- merchants can agree to more
- Handelsbrauch (§346 HGB) and Verkehrssitte may justify clauses
- BUT: even B2B AGB cannot exclude liability for Vorsatz (§276 Abs.3 BGB) or Kardinalpflichten

## Output Format

```markdown
## AGB-Klauselpruefer: Ergebnis

**Dokument**: [AGB-Bezeichnung]
**Verwender**: [Wer stellt die AGB?]
**Verhaeltnis**: [B2B / B2C]
**Klauseln geprueft**: [Anzahl]

## Zusammenfassung
- ROT (nichtig): [Anzahl] Klauseln
- GELB (angreifbar): [Anzahl] Klauseln
- GRUEN (unbedenklich): [Anzahl] Klauseln

## Klauselanalyse

### Klausel [Nr.]: "[Klauseltext]"
**Ergebnis**: ROT / GELB / GRUEN
**Verstoß gegen**: §[Nr.] BGB
**Begruendung**: [Erklaerung]
**Rechtsfolge**: [nichtig / angreifbar / unbedenklich]
**Empfehlung**: [Aenderungsvorschlag]

[Repeat for each clause]

## Handlungsempfehlung
[Priorisierte Liste der notwendigen Aenderungen]
```
