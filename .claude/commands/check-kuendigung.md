---
description: Check dismissal protection (Kuendigungsschutz) under KSchG, calculate notice periods (§622 BGB), and assess special protections
argument-hint: "<dismissal details>"
---

# /check-kuendigung -- Kuendigungsschutzpruefung (Dismissal Protection Check)

> If you see unfamiliar placeholders or need to check which tools are connected, see [CONNECTORS.md](../CONNECTORS.md).

Check whether a dismissal (Kuendigung) complies with German employment law. Covers KSchG applicability, notice periods, special protections, Betriebsrat hearing requirement, and the critical 3-week Klagefrist.

**Haftungsausschluss:** Dieses Tool stellt keine Rechtsberatung im Sinne des § 2 Abs. 1 RDG dar. Bitte konsultieren Sie einen zugelassenen Rechtsanwalt.

## Invocation

```
/check-kuendigung <dismissal scenario description>
```

Check the dismissal: @$1

## What I Need From You

1. **Arbeitgeber oder Arbeitnehmer?** -- Are you the employer or the employee?
2. **Anzahl Arbeitnehmer im Betrieb** -- Total number of employees (for KSchG threshold)
3. **Betriebszugehoerigkeit** -- How long has the employee been with the company?
4. **Kuendigungsgrund** -- Reason for dismissal (personenbedingt, verhaltensbedingt, betriebsbedingt, or fristlos)
5. **Besonderer Kuendigungsschutz?** -- Is the employee pregnant, in Elternzeit, schwerbehindert, Betriebsrat member, or Datenschutzbeauftragter?
6. **Gibt es einen Betriebsrat?** -- Is there a works council?
7. **Datum der Kuendigung / geplantes Datum** -- Date of (planned) dismissal

## Workflow

### Step 1: KSchG Applicability Check (KSchG-Anwendbarkeitspruefung)

The Kuendigungsschutzgesetz applies if BOTH conditions are met:
- **Betriebsgrösse**: More than 10 employees in the Betrieb (§23 Abs.1 KSchG)
  - Part-time counting: ≤20h/week = 0.5, ≤30h/week = 0.75, >30h/week = 1.0
  - Azubis (trainees) do NOT count
- **Wartezeit**: Employee has been employed >6 months without interruption (§1 Abs.1 KSchG)

**Result**: KSchG applies / KSchG does NOT apply

### Step 2: Notice Period Calculation (Kuendigungsfristberechnung)

Calculate the applicable notice period under §622 BGB:

| Betriebszugehoerigkeit | Kuendigungsfrist (Arbeitgeber) |
|------------------------|-------------------------------|
| Probezeit (max 6 Mo.) | 2 Wochen, jederzeit (§622 Abs.3) |
| 0-2 Jahre | 4 Wochen zum 15. oder Monatsende |
| 2 Jahre | 1 Monat zum Monatsende |
| 5 Jahre | 2 Monate zum Monatsende |
| 8 Jahre | 3 Monate zum Monatsende |
| 10 Jahre | 4 Monate zum Monatsende |
| 12 Jahre | 5 Monate zum Monatsende |
| 15 Jahre | 6 Monate zum Monatsende |
| 20 Jahre | 7 Monate zum Monatsende |

Note: Arbeitnehmer-Kuendigungsfrist is always 4 Wochen zum 15. / Monatsende unless contractually matched.

Calculate the **fruehestmoeglicher Beendigungstermin** (earliest possible termination date).

### Step 3: Dismissal Grounds Check (Kuendigungsgrundpruefung)

If KSchG applies, the dismissal must be sozial gerechtfertigt (§1 Abs.2 KSchG):

**a) Personenbedingt (person-related)**
- Long-term illness: negative health prognosis required
- Loss of Arbeitserlaubnis, Fuehrerschein (where job-essential)
- Ultima-ratio-Prinzip: check leidensgerechter Arbeitsplatz, BEM (§167 Abs.2 SGB IX)

**b) Verhaltensbedingt (conduct-related)**
- Prior Abmahnung (warning) required (except for severe breaches)
- Prognoseprinzip: will the behavior recur?
- Verhaeltnismaessigkeit: could a milder measure suffice?

**c) Betriebsbedingt (operational)**
- Dringende betriebliche Erfordernisse (urgent operational needs)
- No alternative employment available (anderweitige Beschaeftigung)
- Sozialauswahl (§1 Abs.3 KSchG): Dauer der Betriebszugehoerigkeit, Lebensalter, Unterhaltspflichten, Schwerbehinderung
- Ausnahme: Leistungstraeger (§1 Abs.3 S.2 KSchG)

**d) Fristlose Kuendigung (§626 BGB)**
- Wichtiger Grund (important reason): behavior so severe that continuation until next ordinary termination date is unreasonable
- 2-Wochen-Frist (§626 Abs.2 BGB): must be declared within 2 weeks of learning the reason

### Step 4: Special Protection Check (Sonderkuendigungsschutz)

| Protected Group | Legal Basis | Protection |
|----------------|-------------|------------|
| Schwangere | §17 MuSchG | Kuendigungsverbot, Behoerdenzustimmung noetig |
| Elternzeit | §18 BEEG | Kuendigungsverbot ab Anmeldung (fruehestens 8 Wo. vor Beginn) |
| Schwerbehinderte | §168 SGB IX | Zustimmung Integrationsamt erforderlich |
| Betriebsrat | §15 KSchG | Nur ausserordentlich, Betriebsratszustimmung (§103 BetrVG) |
| Datenschutzbeauftragter | §6 Abs.4 BDSG | 1 Jahr Nachwirkung nach Abberufung |
| Wehrdienstleistende | §2 ArbPlSchG | Kuendigungsverbot |
| Auszubildende | §22 BBiG | Nach Probezeit nur ausserordentlich |

### Step 5: Betriebsrat Hearing Check (Betriebsratsanhoerung)

If a Betriebsrat exists:
- **§102 Abs.1 BetrVG**: Betriebsrat MUSS vor jeder Kuendigung angehoert werden
- **Failure = VOID**: Kuendigung ohne Anhoerung ist UNWIRKSAM
- Fristen: 1 Woche (ordentliche), 3 Tage (ausserordentliche Kuendigung)
- Betriebsrat can: zustimmen, Bedenken aeussern, or widersprechen (§102 Abs.3)

### Step 6: CRITICAL -- 3-Wochen-Klagefrist (§4 KSchG)

**FLAG THIS PROMINENTLY:**

The employee must file Kuendigungsschutzklage within **3 WEEKS** of receiving the dismissal notice. Missing this deadline means the dismissal is treated as effective even if it was legally flawed (§7 KSchG).

Calculate the exact Fristablauf date.

## Output Format

```markdown
## Kuendigungsschutzpruefung: Ergebnis

### 1. KSchG-Anwendbarkeit
**Ergebnis**: [Ja / Nein]
- Betriebsgroesse: [X] Arbeitnehmer (Schwellenwert: >10)
- Wartezeit: [X] Monate (Schwellenwert: >6)

### 2. Kuendigungsfrist
**Frist**: [X Monate zum Monatsende / X Wochen]
**Fruehestmoeglicher Beendigungstermin**: [Datum]

### 3. Kuendigungsgrund
**Typ**: [personenbedingt / verhaltensbedingt / betriebsbedingt / fristlos]
**Bewertung**: [Plausibel / Zweifelsfrei / Problematisch / Unzulaessig]
[Begruendung mit §-Verweisen]

### 4. Sonderkuendigungsschutz
**Ergebnis**: [Keiner / Vorhanden]
[Details falls vorhanden]

### 5. Betriebsratsanhoerung
**Erforderlich**: [Ja / Nein / Kein Betriebsrat]
**Status**: [Durchgefuehrt / Ausstehend / Nicht erfolgt = UNWIRKSAM]

### 6. KLAGEFRIST
**Zugang der Kuendigung**: [Datum]
**Fristablauf (3 Wochen, §4 KSchG)**: [Datum]
**ACHTUNG**: Versaeumnis der Frist fuehrt zur Wirksamkeitsfiktion (§7 KSchG)!

### 7. Gesamtbewertung
[Zusammenfassende Risikoeinschaetzung]

### 8. Handlungsempfehlung
[Konkrete naechste Schritte]
```
