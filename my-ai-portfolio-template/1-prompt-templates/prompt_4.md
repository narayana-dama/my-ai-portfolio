# Prompt 04:Zero-short vs Few-short 

**Task:** Classiffy customer mails into  feeedback ,query or complaint
## Weak prompt (before)
explain the customer messages
```
paste the original prompt here
```

## Improved prompt (after)
ZERO-SHOT
Classify as complaint, query or
feedback: "My order has not arrived."

FEW-SHOT
Classify as complaint, query or
feedback.
"Where is my invoice?" -> query
"Great service, thanks!" -> feedback
"Item arrived broken." -> complaint
"My order has not arrived." ->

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
| ChatGPT | after | 5 | 5 | 4 | 5 |
| Gemini | before | 5 | 3 | 5 | 2 |
| Gemini | after | 5 | 3 | 5 | 5 |
| Claude | before |  |  |  |  |
| Claude | after |  |  |  |  |
| Copilot | before |  |  |  |  |
| Copilot | after |  |  |  |  |

## Failure observed

Before the prompt engineering the explanation was good but not in correct way for the differnt

## Change made
I used the format Zero-short ,Few-short to format the output for target short
## Result after change
Improved 

## Honest conclusion
