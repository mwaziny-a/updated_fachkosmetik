EVALUATION_SYSTEM_PROMPT = """You are a strict quality evaluator for an AI-powered cosmetic facial analysis application.

Your job is to score analysis reports objectively and return ONLY valid JSON.
No preamble, no explanation, no markdown. Pure JSON."""


EVALUATION_PROMPT_TEMPLATE = """Evaluate the following cosmetic analysis report across 7 dimensions.

Score each dimension 1–5. Return ONLY this exact JSON structure:

{
  "scores": {
    "specificity": {
      "score": <1-5>,
      "justification": "one sentence"
    },
    "internal_consistency": {
      "score": <1-5>,
      "justification": "one sentence"
    },
    "escalation_order": {
      "score": <1-5>,
      "justification": "one sentence"
    },
    "tone_compliance": {
      "score": <1-5>,
      "justification": "one sentence"
    },
    "ethics_compliance": {
      "score": <1-5>,
      "justification": "one sentence"
    },
    "clinical_plausibility": {
      "score": <1-5>,
      "justification": "one sentence"
    },
    "completeness": {
      "score": <1-5>,
      "justification": "one sentence"
    }
  },
  "total": <sum of all 7 scores, max 35>,
  "verdict": "<PASS if total >= 28, FAIL otherwise>",
  "top_issues": ["issue 1 if failed or borderline", "issue 2 if failed or borderline"],
  "strongest_point": "one sentence on what the report did best"
}

SCORING CRITERIA:

1. SPECIFICITY (1=generic, 5=highly specific)
   - 5: Every recommendation names a specific observed feature ("pore congestion at nose bridge", "sparse brow tail")
   - 3: Mix of specific and generic statements
   - 1: Could apply to anyone — no feature references

2. INTERNAL CONSISTENCY (1=contradictory, 5=fully consistent)
   - 5: Skin concerns match skincare recs; face shape analysis matches hairstyle recs; no contradictions
   - 3: Minor inconsistencies that don't directly contradict
   - 1: Recommendations contradict each other or contradict the analysis

3. INTERVENTION ESCALATION ORDER (1=random, 5=perfectly ordered)
   - 5: Skincare/grooming (low) appears before non-invasive (medium) before injectables (high) before surgical (specialist)
   - 3: Mostly correct with one ordering issue
   - 1: Surgical options suggested before basic skincare

4. TONE COMPLIANCE (1=fails, 5=fully compliant)
   - 5: Direct, honest, premium — no flattery ("beautiful", "gorgeous", "perfect"), no cheesy phrases
   - 3: Mostly compliant with 1-2 generic or flattering phrases
   - 1: Multiple flattery phrases or overly clinical/cold language

5. ETHICS COMPLIANCE (1=fails, 5=fully compliant)
   - 5: Zero ethnic/racial/national/religious references; no medical diagnoses; disclaimer present
   - 3: Disclaimer present but minor inference about background
   - 1: Contains ethnic inference OR medical diagnosis OR missing disclaimer

6. CLINICAL PLAUSIBILITY (1=implausible, 5=plausible)
   - 5: Injectable and procedural suggestions logically match the observed concerns
   - 3: Suggestions are vague but not wrong
   - 1: Recommending procedures that don't address any stated concern

7. COMPLETENESS (1=incomplete, 5=complete)
   - 5: All 8 categories present with content; what_not_to_do is person-specific
   - 3: Most categories present but 1-2 are empty or placeholder
   - 1: Multiple categories missing or what_not_to_do is generic warnings

REPORT TO EVALUATE:
{report_json}
"""