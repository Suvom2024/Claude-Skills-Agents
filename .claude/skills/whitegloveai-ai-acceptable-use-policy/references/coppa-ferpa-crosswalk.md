# COPPA / FERPA Crosswalk for K-12 AI and Ed-Tech Vendors

A practitioner crosswalk for chief technology officers, data privacy officers, and the records officer. Both laws govern student data use with ed-tech vendors but cover different scope, different parties, and different consent mechanisms. The two together — not either alone — form the lawful-basis question for any AI tool that receives student data.

## Side-by-side overview

| Dimension | FERPA | COPPA |
|---|---|---|
| Citation | 20 U.S.C. § 1232g and 34 C.F.R. Part 99 | 15 U.S.C. § 6501 et seq. and 16 C.F.R. Part 312 |
| Enforcing agency | U.S. Department of Education (FPCO / SPPO) | Federal Trade Commission |
| Who is regulated | Educational agencies and institutions receiving federal funds | Commercial website / online service operators that collect personal information from children under 13 |
| What data is covered | "Education records" — records, files, documents, and other materials containing PII maintained by an educational agency | "Personal information" from children under 13, including name, contact, persistent identifiers, geolocation, photo/video/audio |
| Whose consent is normally required | Parent (or student 18+) for disclosure of education records | Parent of the under-13 child for collection, use, and disclosure |
| The K-12 lawful-basis mechanism | School official exception, 34 C.F.R. § 99.31(a)(1) | School authorization mechanism (COPPA regulatory guidance — the school consents on behalf of parents for educational purposes) |
| Age scope | All ages of students (PreK through age 21) | Under 13 only |
| Trigger | District shares education-record PII with vendor | Vendor collects personal information from under-13 student |

## When does each apply to an AI vendor?

- **FERPA applies whenever** the district shares PII from education records with the vendor — regardless of student age, regardless of whether the vendor is "child-directed."
- **COPPA applies whenever** the vendor collects personal information directly from a student under 13 — regardless of whether the data originates from district records.
- **Both apply to most under-13 ed-tech**, including AI tools used in classrooms below 7th grade.

## The school official exception — FERPA, 34 C.F.R. § 99.31(a)(1)

The district may disclose education-record PII to a vendor without parent consent if all four elements hold:

1. The vendor performs an institutional service or function for which the district would otherwise use employees.
2. The vendor is under the direct control of the district with respect to the use and maintenance of education records.
3. The vendor is subject to the FERPA use and re-disclosure requirements of 34 C.F.R. § 99.33(a).
4. The district has a "legitimate educational interest" in the disclosure.

Practitioner translation:

- Direct control is established via the data processing agreement (DPA).
- The vendor cannot re-disclose, repurpose, or sell the data.
- The vendor cannot use the data to train models that operate outside the district's instructional purpose, unless contractually authorized in a way that preserves direct control.
- The district must specify the educational purpose in the DPA.

## The COPPA school authorization mechanism

For operators of online services used by students under 13 for school-authorized educational purposes, the school may provide consent on behalf of parents. Under FTC guidance interpreting the COPPA Rule, this requires:

1. The service is used solely for school-authorized educational purposes.
2. The operator collects only information needed for the educational service.
3. The operator does not use information for any commercial purpose unrelated to the school-authorized educational purpose (no behavioral advertising; no sale; no profile-building outside the educational service).
4. The school has reviewed the operator's privacy practices.
5. The school has executed a written agreement with the operator addressing data use, retention, deletion, and parental rights.
6. The school can give parents notice of and access to their child's data on request.

If the operator wants to use student data for any non-educational purpose, the operator — not the school — must obtain verifiable parental consent directly.

## What this means for AI vendors specifically

The following AI-specific practices fail one or more of the above conditions and require either a contractual carve-out or direct parental consent:

- Training a foundation model on student inputs across districts.
- Using student data to improve a vendor product that is not the same instructional service for which the district contracted.
- Sharing student inputs with subprocessors not disclosed in the DPA.
- Behavioral advertising or product marketing to students.
- Retaining student data beyond the contracted retention period.

The COPPA/FERPA-compliant AI vendor either:

- Does not train on district student data at all (operates in inference-only mode), or
- Trains only on the district's data for the district's benefit, with no cross-district pooling, or
- Anonymizes data to a standard that meets the FERPA de-identification requirements at 34 C.F.R. § 99.31(b), reviewed by the district before any training occurs.

## State law layer

Several state laws stack on top of FERPA and COPPA. A vendor that satisfies federal law may still fail under state law. Common state student data privacy regimes to check by district:

- California AB 1584 and SOPIPA (Cal. Bus. & Prof. Code § 22584 et seq.)
- New York Education Law § 2-d and Part 121 regulations
- Texas SB 820 and Tex. Educ. Code § 32.151 et seq.
- Connecticut Public Act 16-189 and successors
- Illinois Student Online Personal Protection Act (SOPPA), 105 ILCS 85/
- Colorado SB 24-205 (AI-specific)

State AI laws layer further: Texas TRAIGA (Tex. Bus. & Comm. Code Ch. 552), NY SHIELD-AI, Colorado SB 24-205, Illinois AI guidance. State AI law shifts; the vendor review should track the district's home state and any state where the vendor's processors are located.

## Decision rule for the vendor review

A vendor passes the federal-law layer when:

1. The data processing agreement establishes direct control under 34 C.F.R. § 99.31(a)(1).
2. For under-13 use, the operator's practices satisfy the COPPA school authorization mechanism conditions.
3. The vendor's AI-specific data practices (training, retention, subprocessors) do not break either of the above.

A vendor passes the full review only when 1-3 hold and the applicable state laws are also satisfied.

---

*Built by [WhitegloveAI](https://whitegloveai.com) — your Managed AI Service Provider™.*
