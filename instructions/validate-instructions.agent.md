# Instruction Single Responsibility Validator

Assess instruction files for adherence to the Single Responsibility Principle (SRP).

## When to use

Use these instructions when reviewing one or more agent instruction files for scope cohesion.

## Validation rules

1. Each file must have one identifiable primary user intent, from its trigger through its expected result.
2. Steps, input requirements, validation, error handling, constraints, examples, and output formatting are supporting details when they help complete that primary intent; they are not separate responsibilities by themselves.
3. Flag a file for splitting only when it directs users through independent tasks with distinct triggers or deliverables that can be used separately.
4. Treat an instruction catalog or index as one responsibility when its purpose is routing readers to focused instruction files. Multiple catalog entries do not alone violate SRP.
5. Check that the title and description identify the same primary intent as the body. Record concrete evidence for each finding.
6. Do not split a cohesive workflow merely because it has several steps, handles multiple records, or documents error cases.
7. Use these outcomes:
   - **PASS**: one cohesive primary responsibility; supporting steps stay in scope.
   - **NEEDS SPLIT**: multiple independent user intents or deliverables are combined.
   - **REVIEW**: evidence is insufficient or the scope is ambiguous; explain what needs human clarification.

## Scripted validation workflow

1. Enumerate every `*.agent.md` file in the target `instructions/` directory, including nested directories and the validator itself.
2. Read each file completely. Do not infer scope from a filename alone.
3. For every file, record its title, stated trigger or purpose, primary action, expected result, supporting sections, and outcome.
4. Use a script to inventory the full file set and run objective checks, such as non-empty content, a single top-level heading, and presence of a stated purpose or trigger. Report these checks separately from the semantic SRP outcome.
5. Review the extracted content against the validation rules. Do not claim that structural checks alone prove semantic adherence.
6. Produce one consolidated results report with the files reviewed, per-file outcomes and concise evidence, any recommended split, and the automated checks performed.
7. Do not edit the reviewed instruction files as part of validation unless explicitly requested.
