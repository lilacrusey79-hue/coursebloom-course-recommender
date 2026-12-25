# AI-Assisted Coding and Debugging

## Project: CourseBloom – Online Course Recommender (AI-54)

## 1. Introduction

During the development of CourseBloom, I used AI tools as a coding assistant to understand Python errors, identify possible causes and improve application functionality.

## 2. Coding Task

**Task:** Debugging Python code used in the learning schedule display.

**Technology:** Python, Pandas, and Streamlit.

## 3. Problem Encountered

During application testing, I encountered the following error:

```text
'list' object has no attribute 'iterrows'
```

The error occurred because the application attempted to use the Pandas `iterrows()` method on a Python list.

## 4. AI Prompt Used

```text
I am developing a course recommendation
application using Python, Pandas, and Streamlit.

I encountered this error:

'list' object has no attribute 'iterrows'

Explain why this error occurs and suggest
a suitable correction.

Consider the difference between a Python list
and a Pandas DataFrame.

Suggest a solution without unnecessarily
changing the existing application logic.
```

## 5. Bug Analysis

The error indicated a mismatch between the data structure and the method being used.

- `iterrows()` is a Pandas DataFrame method.
- A normal Python list does not support this method.
- The data needed to be handled according to its actual structure.

## 6. Solution
The issue was addressed by correcting how the schedule data was accessed based on its actual data structure.

## 7. Testing
The application was tested again to check whether the schedule data was processed correctly.

## 8. What I Learned
- Understanding Python error messages.
- Difference between lists and DataFrames.
- Using AI for debugging.
- Importance of testing code.

## 9. Conclusion
AI assistance helped me understand Python errors and improve my debugging skills during CourseBloom development.
