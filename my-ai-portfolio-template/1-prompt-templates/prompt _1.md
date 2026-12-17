# Prompt 01: Structured prompt

**Task:** Task Generation

## Weak prompt (before)
```
explain photosynthesis.
```


## Improved prompt (after)
```
ROLE: you are a Biology teacher
TASK: explain the photosynthesis to class 8 student
CONTEXT: the student is studying for exams
INSTRUCTIONS / CONSTRAINTS:5 bullet points, within 100 words
FORMAT / AUDIENCE / TONE:
```

## Scores (1 to 5)
| Tool | Version | Relevance | Format | Tone | Accuracy |
|------|---------|-----------|--------|------|----------|
| ChatGPT | before | 5 | 4 | 5 | 5 |
| ChatGPT | after |  5| 5 | 3 | 5 |
| Gemini | before | 5 | 4 | 5 | 5 |
| Gemini | after | 5 | 5 | 3 | 5 |
| Claude | before |  |  |  |  |
| Claude | after |  |  |  |  |
| Copilot | before |  |  |  |  |
| Copilot | after |  |  |  |  |

## Failure observed

it doesnot followed tone .before prompt engineering the response was too lengthy

## Change made

i followed structured prompt instead of normal/vague prompt

## Result after change
impored

## Honest conclusion
