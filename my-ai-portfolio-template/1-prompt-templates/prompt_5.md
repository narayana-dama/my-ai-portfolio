# Prompt 05: Role-based vs Instruction-based
 

**Task:** resume summary

## Weak prompt (before)
explain what is role-based, instruction is
```
paste the original prompt here
```

## Improved prompt (after)
ROLE-BASED
You are a senior HR manager. Review
this resume summary and suggest
3 improvements.

INSTRUCTION-BASED
Review this resume summary.
Step 1: List 3 weaknesses.
Step 2: Rewrite it in 40 words.
Step 3: Explain what you changed.

```
ROLE:
TASK:
CONTEXT:
INSTRUCTIONS / CONSTRAINTS:
FORMAT / AUDIENCE / TONE:
```

## Scores (1 to 5)
| Tool | Version | Relevance | Format | Tone | Accuracy |
|------|---------|-----------|--------|------|----------|
| ChatGPT | before | 5 | 4 | 5 | 4 |
| ChatGPT | after | 3 | 5 | 4 | 5 |
| Gemini | before | 5 | 3 | 5 | 5 |
| Gemini | after | 5 | 4 | 5 | 5 |
| Claude | before |  |  |  |  |
| Claude | after |  |  |  |  |
| Copilot | before |  |  |  |  |
| Copilot | after |  |  |  |  |

## Failure observed
before prompt engineering the  explanation was good but not in a correct way for the differnt

## Change made
I used output role-based ,instruction-based to format the output for the target role-based

## Result after change
Improved 

## Honest conclusion
role-based, instruction-based , method prompt engineering it provides better output for the role-based
