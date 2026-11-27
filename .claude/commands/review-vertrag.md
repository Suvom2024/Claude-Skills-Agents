---
description: Review a contract (Vertrag) against German law — flag BGB/HGB deviations, AGB issues, and generate redline suggestions
argument-hint: "<contract file or text>"
---

# /review-vertrag -- Vertragspruefung (Contract Review Against German Law)

> If you see unfamiliar placeholders or need to check which tools are connected, see [CONNECTORS.md](../CONNECTORS.md).

Review a contract against German statutory law (BGB, HGB) and standard commercial practice. Analyze each clause, flag legal risks, check AGB compliance, and generate redline suggestions.

**Haftungsausschluss:** Dieses Tool stellt keine Rechtsberatung im Sinne des § 2 Abs. 1 RDG dar. Bitte konsultieren Sie einen zugelassenen Rechtsanwalt.

## Invocation

```
/review-vertrag <contract file, URL, or pasted text>
```

Review the contract: @$1

## Workflow

### Step 1: Accept the Contract (Vertrag entgegennehmen)

Accept the contract in any of these formats:
- **File upload**: PDF, DOCX, or other document format
- **URL**: Link to a contract in cloud storage or DMS
- **Pasted text**: Contract text pasted directly into the conversation

If no contract is provided, prompt the user to supply one.

### Step 2: Gather Context (Kontext erfassen)

Ask the user:

1. **Welche Rolle haben Sie?** (Which side are you on?) -- Auftraggeber (client), Auftragnehmer (contractor), Kaeufer (buyer), Verkaeufer (seller), Lizenznehmer (licensee), Lizenzgeber (licensor)
2. **Vertragstyp?** -- Kaufvertrag (§433 BGB), Werkvertrag (§631 BGB), Dienstvertrag (§611 BGB), Mietvertrag (§535 BGB), Lizenzvertrag, Rahmenvertrag, etc.
3. **B2B oder B2C?** -- Determines AGB-Kontrolle intensity (§§305-310 BGB)
4. **Frist?** -- When does this need to be finalized?
5. **Besondere Schwerpunkte?** -- Any specific concerns?

### Step 3: Statutory Framework Check (Gesetzlicher Rahmen)

Identify the applicable statutory framework:

| Contract Type | Primary Law | Key Provisions |
|--------------|-------------|----------------|
| Kaufvertrag | §§433-480 BGB | Sachmangel §434, Gewaehrleistung §437, Beweislastumkehr §477 |
| Werkvertrag | §§631-651 BGB | Abnahme §640, Maengelrechte §634, VOB/B |
| Dienstvertrag | §§611-630 BGB | Verguetung §612, Kuendigung §621 |
| Mietvertrag | §§535-580a BGB | Mietpreisbremse §556d, Kaution §551 |
| Handelsgeschaeft | HGB §§343ff | Handelskauf §§373-382, Ruegepflicht §377 |

### Step 4: AGB-Kontrolle (Standard Terms Check)

If the contract contains AGB (Allgemeine Geschaeftsbedingungen):

1. **Einbeziehungskontrolle (§305 BGB)**: Were terms properly incorporated?
2. **Ueberraschende Klauseln (§305c BGB)**: Any surprising or unusual clauses?
3. **Schwarze Liste (§309 BGB)**: Check against prohibited clauses (absolute ban)
4. **Graue Liste (§308 BGB)**: Check against presumptively invalid clauses
5. **Generalklausel (§307 BGB)**: Unangemessene Benachteiligung (unreasonable disadvantage)?
6. **B2B vs B2C**: Note that §§308-309 apply directly only to B2C but serve as Indizwirkung for B2B (§307 BGB)

### Step 5: Clause-by-Clause Analysis (Klauselweise Pruefung)

Analyze the contract systematically:

| Clause Category | German Term | Key Review Points |
|----------------|-------------|-------------------|
| Haftungsbeschraenkung | Limitation of Liability | §276 Abs.3 BGB: cannot exclude Vorsatz; §309 Nr.7 BGB: body/health |
| Gewaehrleistung | Warranty | §§434-442, Verjaehrung §438 BGB (2yr Kauf, 5yr Werk) |
| Schadensersatz | Damages | §§280-281 BGB, Kausalitaet, Schutzzweck der Norm |
| Vertragslaufzeit | Term | Kuendigung, automatische Verlaengerung |
| Leistungsstoerung | Performance defects | §275 Unmoeglichkeit, §286 Verzug, §313 Stoerung der Geschaeftsgrundlage |
| Gerichtsstand | Jurisdiction | §38 ZPO (B2B), §12 ZPO (allgemein) |
| Datenschutz | Data protection | DSGVO Art.28 AV-Vertrag requirement |
| Geistiges Eigentum | IP | UrhG, license scope |
| Geheimhaltung | Confidentiality | GeschGehG, trade secrets |
| Wettbewerbsverbot | Non-compete | §§74-75d HGB (employment), §1 GWB (antitrust) |
| Vertragsstrafe | Contractual penalty | §§339-345 BGB, §309 Nr.6 BGB (B2C cap) |
| Hohere Gewalt | Force majeure | §313 BGB, §275 BGB |

### Step 6: Flag Deviations (Abweichungen kennzeichnen)

#### GRUEN -- Akzeptabel
- Aligns with or exceeds statutory minimum protections
- Standard market practice in Germany
- No action needed

#### GELB -- Verhandeln
- Falls outside standard but within negotiable range
- Provide specific redline language (Formulierungsvorschlag)
- Provide fallback position (Rueckfallposition)
- Assess business impact (Wirtschaftliche Auswirkung)

#### ROT -- Eskalieren
- May be legally void under §§307-309 BGB
- Violates mandatory law (zwingendes Recht)
- Poses material risk
- Recommend escalation to Rechtsanwalt

### Step 7: Generate Redline Suggestions (Formulierungsvorschlaege)

For each GELB and ROT deviation:
- **Aktuelle Formulierung**: Quote the contract text
- **Vorgeschlagene Aenderung**: Specific alternative language in German
- **Begruendung**: Legal rationale with § citation
- **Prioritaet**: Muss-Haben / Soll-Haben / Kann-Haben

### Step 8: Summary (Zusammenfassung)

```
## Vertragspruefung: Zusammenfassung

**Dokument**: [Vertragsbezeichnung]
**Parteien**: [Parteinamen und Rollen]
**Vertragstyp**: [Kauf-/Werk-/Dienstvertrag etc.]
**Ihre Rolle**: [Auftraggeber/Auftragnehmer etc.]
**Pruefungsgrundlage**: [BGB/HGB/Branchenstandard]

## Wesentliche Feststellungen
[Top 3-5 Themen mit GRUEN/GELB/ROT Kennzeichnung]

## Klauselweise Analyse
### [Klausel] -- [GRUEN/GELB/ROT]
**Vertrag sagt**: [Zusammenfassung]
**Gesetzliche Vorgabe**: [§-Verweis]
**Abweichung**: [Beschreibung]
**Formulierungsvorschlag**: [Aenderungstext]

## Verhandlungsstrategie
[Empfohlenes Vorgehen, Prioritaeten]

## Naechste Schritte
[Konkrete Handlungsempfehlungen]
```

## Notes

- If the contract is in English, note this and ask if the user wants a review under German or English law
- For Handelsgeschaefte, always check §377 HGB Ruegepflicht
- Always remind that analysis should be reviewed by a zugelassener Rechtsanwalt
