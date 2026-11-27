---
description: Run a DSGVO/BDSG compliance check on a data processing activity, product feature, or business initiative
argument-hint: "<data processing activity to check>"
---

# /check-dsgvo -- DSGVO/BDSG-Compliance-Check (Data Protection Compliance)

> If you see unfamiliar placeholders or need to check which tools are connected, see [CONNECTORS.md](../CONNECTORS.md).

Run a comprehensive compliance check against the Datenschutz-Grundverordnung (DSGVO/GDPR) and Bundesdatenschutzgesetz (BDSG 2018) for a proposed data processing activity, product feature, or business initiative.

**Haftungsausschluss:** Dieses Tool stellt keine Rechtsberatung im Sinne des § 2 Abs. 1 RDG dar. Bitte konsultieren Sie einen zugelassenen Rechtsanwalt oder Datenschutzbeauftragten.

## Invocation

```
/check-dsgvo <description of data processing activity>
```

Check compliance for: @$1

## What I Need From You

Describe the data processing activity. Examples:
- "We want to use Google Analytics to track user behavior on our website"
- "We are transferring employee data to our US parent company"
- "We plan to implement video surveillance in our warehouse"
- "We want to send marketing emails to existing customers"
- "We need to run background checks on job applicants"

## Workflow

### Step 1: Identify Processing Activity

- What personal data (personenbezogene Daten) is involved?
- Who are the data subjects (betroffene Personen)?
- What is the purpose (Zweck) of the processing?
- Are special categories of data involved (Art. 9 DSGVO: Gesundheitsdaten, biometrische Daten, etc.)?
- Who is the Verantwortlicher (controller) and who is the Auftragsverarbeiter (processor)?

### Step 2: Legal Basis Check (Rechtsgrundlagenpruefung)

Check which legal basis under Art. 6 Abs.1 DSGVO applies:

| Legal Basis | Article | When to Use |
|-------------|---------|-------------|
| Einwilligung (consent) | Art. 6 Abs.1 lit.a | Freely given, specific, informed, unambiguous |
| Vertragserfuellung (contract performance) | Art. 6 Abs.1 lit.b | Necessary for contract with data subject |
| Rechtliche Verpflichtung (legal obligation) | Art. 6 Abs.1 lit.c | Required by EU/member state law |
| Lebenswichtige Interessen (vital interests) | Art. 6 Abs.1 lit.d | Life or death situations |
| Oeffentliches Interesse (public interest) | Art. 6 Abs.1 lit.e | Public authority tasks |
| Berechtigtes Interesse (legitimate interest) | Art. 6 Abs.1 lit.f | Balancing test required (LIA) |

**For employee data**: §26 BDSG is the primary legal basis (Beschaeftigtendatenschutz).

### Step 3: Compliance Requirements Checklist

| Requirement | Article | Status |
|-------------|---------|--------|
| Rechtsgrundlage identified | Art. 6 DSGVO | [Check] |
| Datenschutzhinweise (privacy notice) | Art. 13/14 DSGVO | [Check] |
| Verzeichnis von Verarbeitungstaetigkeiten (VVT) | Art. 30 DSGVO | [Check] |
| Datenschutzbeauftragter (DSB) appointed | §38 BDSG (≥20 persons regularly processing) | [Check] |
| Auftragsverarbeitungsvertrag (AV-Vertrag) | Art. 28 DSGVO | [Check if processor involved] |
| Datenschutz-Folgenabschaetzung (DSFA) | Art. 35 DSGVO | [Check if high risk] |
| Technische und organisatorische Massnahmen (TOM) | Art. 32 DSGVO | [Check] |
| Datenpanne-Meldeprozess | Art. 33-34 DSGVO (72h Meldepflicht) | [Check] |
| Drittlandtransfer-Absicherung | Art. 44-49 DSGVO | [Check if non-EU transfer] |
| Cookie-/Einwilligungsbanner | §25 TTDSG | [Check if website/app tracking] |
| Betroffenenrechte-Prozess | Art. 15-22 DSGVO | [Check] |

### Step 4: DSFA Trigger Check (Art. 35 DSGVO)

A Datenschutz-Folgenabschaetzung is required if:
- Systematic monitoring of public areas (Videoueberwachung)
- Large-scale processing of special categories (Art. 9)
- Automated decision-making with legal effects (Art. 22)
- DSK Positivliste / Negativliste of the relevant Landesdatenschutzbehoerde
- Two or more criteria from WP 248 met

### Step 5: Drittlandtransfer Check (Art. 44-49 DSGVO)

If data is transferred outside the EU/EEA:
- Angemessenheitsbeschluss (adequacy decision): UK, Switzerland, Japan, South Korea, etc.
- EU-US Data Privacy Framework (since 10.07.2023): US companies on DPF list
- Standardvertragsklauseln (SCCs): EU 2021 version, correct module
- Binding Corporate Rules (BCRs)
- Transfer Impact Assessment (TIA) required for non-adequate countries

### Step 6: Identify Competent Authority (Zustaendige Aufsichtsbehoerde)

Identify the relevant Landesdatenschutzbehoerde based on company location:

| Bundesland | Behoerde |
|-----------|----------|
| Baden-Wuerttemberg | LfDI BW |
| Bayern (oeffentlich) | BayLfD |
| Bayern (privat) | BayLDA |
| Berlin | BlnBDI |
| Brandenburg | LDA Brandenburg |
| Bremen | LfDI Bremen |
| Hamburg | HmbBfDI |
| Hessen | HBDI |
| Mecklenburg-Vorpommern | LfDI M-V |
| Niedersachsen | LfD Niedersachsen |
| Nordrhein-Westfalen | LDI NRW |
| Rheinland-Pfalz | LfDI RLP |
| Saarland | UDZ Saarland |
| Sachsen | SaechsDSB |
| Sachsen-Anhalt | LfD LSA |
| Schleswig-Holstein | ULD SH |
| Thueringen | TLfDI |
| Bund | BfDI |

## Output Format

```markdown
## DSGVO-Compliance-Check: [Verarbeitungstätigkeit]

### Zusammenfassung
**Status**: [Compliant / Bedingt Compliant / Non-Compliant]
**Risikostufe**: [Niedrig / Mittel / Hoch / Sehr hoch]

### Rechtsgrundlage
**Empfohlen**: Art. 6 Abs.1 lit.[x] DSGVO [ggf. §26 BDSG]
**Begruendung**: [Warum diese Rechtsgrundlage]

### Compliance-Anforderungen
| Anforderung | Status | Handlungsbedarf |
|-------------|--------|-----------------|
| [Anforderung] | [Erfuellt / Nicht erfuellt / Unklar] | [Was zu tun ist] |

### Risikobereiche
| Risiko | Schweregrad | Massnahme |
|--------|------------|-----------|
| [Risiko] | [Hoch/Mittel/Niedrig] | [Gegenmassnahme] |

### Bussgelder und Sanktionen
**Potenzielle Geldbusse**: Bis zu EUR 20 Mio. oder 4% des weltweiten Jahresumsatzes (Art. 83 DSGVO)
**Relevante Praezedenzfaelle**: [z.B. H&M EUR 35.3 Mio., 1&1 EUR 9.55 Mio.]

### Handlungsempfehlungen (priorisiert)
1. [Wichtigste Massnahme]
2. [Zweite Prioritaet]
3. [Dritte Prioritaet]

### Zustaendige Aufsichtsbehoerde
[Behoerdenname und Kontakt]
```
