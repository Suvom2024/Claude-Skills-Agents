# Vendor Review Decision Tree — COPPA and FERPA

A practitioner decision tree for the data privacy officer and records officer. Walk it top-down for each new or renewing vendor. Each branch ends in a recommendation: pass, conditional pass, or fail.

## Step 1 — Does the vendor receive PII from education records?

PII from education records is defined at 34 C.F.R. § 99.3 and includes student name, parent name, address, personal identifier, biometric record, and other information that, alone or in combination, is linked or linkable to a specific student.

- **Yes** → FERPA (20 U.S.C. § 1232g and 34 C.F.R. Part 99) applies. Go to Step 2.
- **No, and the vendor only processes aggregate or de-identified data meeting 34 C.F.R. § 99.31(b)** → FERPA does not apply. Skip to Step 4.

## Step 2 — Test the FERPA school official exception (34 C.F.R. § 99.31(a)(1))

All four elements must hold:

1. **Institutional service or function.** The vendor performs a service the district would otherwise use employees for.
2. **Direct control.** The DPA gives the district direct control over use and maintenance of education records.
3. **Use and re-disclosure.** The vendor is subject to 34 C.F.R. § 99.33(a) — no use or re-disclosure outside the educational purpose.
4. **Legitimate educational interest.** The district has a documented educational interest in the disclosure.

- **All four hold** → FERPA lawful basis established. Go to Step 3.
- **Any one fails and can be corrected via DPA amendment** → Conditional pass on FERPA. Specify the amendment.
- **Any one fails and cannot be corrected** → Fail on FERPA.

## Step 3 — Will students under 13 use the product?

- **Yes** → COPPA (15 U.S.C. § 6501 et seq. and 16 C.F.R. Part 312) applies. Go to Step 4.
- **No** → COPPA does not apply. Skip to Step 5.

## Step 4 — Test the COPPA school authorization mechanism

FTC regulatory guidance applied to the COPPA Rule. All six conditions must hold:

1. Service is used solely for school-authorized educational purposes.
2. Operator collects only information needed for the educational service.
3. Operator does not use information for any non-educational commercial purpose — no behavioral advertising, no sale, no profile-building outside the educational service.
4. District has reviewed the operator's privacy practices.
5. District has executed a written agreement with the operator addressing data use, retention, deletion, and parental rights.
6. District can give parents notice of and access to their child's data on request.

- **All six hold** → COPPA school authorization established. Go to Step 5.
- **Any one fails and can be corrected via DPA amendment** → Conditional pass on COPPA. Specify the amendment.
- **Operator wants to use student data for any non-educational purpose** → Operator must obtain direct verifiable parental consent. The school authorization mechanism does not cover this use. Either reject the use or restructure to non-applicable scope.

## Step 5 — Is AI part of the product?

- **Yes** → Go to Step 6.
- **No** → Skip to Step 7.

## Step 6 — Test AI-specific data practices

Required:

- Vendor does not train models on district student data, OR
- Vendor trains only on the district's data for the district's benefit, with no cross-district pooling, OR
- Vendor trains on data anonymized to meet 34 C.F.R. § 99.31(b) FERPA de-identification standard, reviewed by the district.

Also required:

- Subprocessor list includes all AI model providers.
- Output retention scope is documented and limited.
- Cross-customer pooling is disclosed and acceptable to the district.

- **All hold** → AI practices acceptable. Go to Step 7.
- **Training on district data is required for the product to function and cannot be limited** → Treat as a high-risk vendor. Either reject or escalate to district counsel for a written carve-out and risk-acceptance.

## Step 7 — Test subprocessor flow-down

Each subprocessor that touches PII must be bound to flow-down FERPA and COPPA obligations equivalent to the vendor's. If any subprocessor is not bound, the chain is broken.

- **All subprocessors bound** → Go to Step 8.
- **Any subprocessor not bound, correctable** → Conditional pass; require flow-down amendment.
- **Any subprocessor not bound, not correctable** → Fail.

## Step 8 — Test breach, retention, return, destruction

Required DPA terms:

- Breach notification to district within a defined window (typically 24-72 hours of confirmed unauthorized access).
- Forensics cooperation.
- Retention period defined.
- On termination, return or destruction within a defined window with certification.

- **All present** → Go to Step 9.
- **Missing terms, correctable** → Conditional pass; require DPA amendment.
- **Vendor refuses to add** → Fail.

## Step 9 — Apply state law layer

For each applicable state law, run the additional checks:

- California AB 1584 and SOPIPA (Cal. Bus. & Prof. Code § 22584 et seq.) — student data sale prohibited; targeted advertising prohibited; specific retention rules.
- New York Education Law § 2-d and Part 121 — Parents Bill of Rights for Data Privacy and Security; vendor must adopt; specific contract terms.
- Texas SB 820 and Tex. Educ. Code § 32.151 et seq. — cybersecurity framework alignment for student data.
- Illinois SOPPA (105 ILCS 85/) — public contract posting; data breach notification.
- Colorado SB 24-205 — AI-specific impact assessment for high-risk uses.
- Texas TRAIGA (Tex. Bus. & Comm. Code Ch. 552) — disclosure obligations for AI in consumer interactions.

State laws shift; check the current text at review time.

- **All applicable state law tests pass** → Go to Step 10.
- **Any state law fails, correctable** → Conditional pass; require amendment.
- **Any state law fails, not correctable** → Fail.

## Step 10 — Final recommendation

- **All steps pass without amendments** → Pass. Approve.
- **All steps pass with amendments** → Conditional pass. List amendments and route for execution.
- **Any step fails without remedy** → Fail. Document reason and any alternative.

Route the decision memo to the data privacy officer / records officer and district counsel. On approval, record on the Approved AI Tools list (for AI vendors) or the ed-tech vendor inventory.

---

*Built by [WhitegloveAI](https://whitegloveai.com) — your Managed AI Service Provider™.*
