# docx-extraction Specification

## Purpose

Extract structured domain/sub-domain/question data from assessment checklist `.docx` files into JSON.

## Requirements

### Requirement: DOCX parsing

The system SHALL read `.docx` files using `python-docx` and walk body paragraphs and tables in document order.

The system SHALL detect domain headings by `"DOMAIN N: Name"` pattern or `Heading 1` style (excluding "CHECKLIST" headings).

The system SHALL detect the `"SUBDOMAINS"` section marker to begin sub-domain collection.

The system SHALL detect sub-domain headings matching patterns like `"Sub-Domain: Name"` or `"Detailed Assessment: Name"`.

#### Scenario: Basic extraction flow

- GIVEN a valid `.docx` checklist file
- WHEN `extract()` is called with the document
- THEN it returns a list of domain dicts with name, description, and sub_domains

### Requirement: Table parsing

The system SHALL detect sub-domain tables by 3-column structure with headers `[#/No, Subdomain, Description]`.

The system SHALL detect question tables by 4–5 column structure with headers `[#, Question/Indicator/..., level_1, level_2?, level_3?]`.

#### Scenario: Sub-domain table

- GIVEN a table with 3 columns and headers containing "#" and "Subdomain"
- WHEN `is_subdomain_list(headers)` is called
- THEN it returns True
- AND `parse_subdomain_table(table)` extracts sl_no, name, and description from each row

#### Scenario: Question table with level columns

- GIVEN a table with 4-5 columns and question header matching "Question"/"Indicator"/"Assessment Criteria"
- WHEN `is_question(headers)` is called
- THEN it returns True
- AND `parse_question_table(table)` extracts sl_no, question text, and level marks

### Requirement: Level normalization

Source names SHALL be normalized according to the LEVEL_MAP:

| Source name | Normalized key |
|---|---|
| `abhilasha`, `prarambh` | `abhilasha` |
| `pragati`, `agragati` | `pragati` |
| `jagriti`, `samridhi` | `jagriti` |

### Requirement: Orphan question linking

The system SHALL attach orphan questions (those appearing without a sub-domain context) to the last sub-domain of the current domain.

#### Scenario: Linking orphan questions

- GIVEN extracted domains with `_extra_questions` on a domain
- WHEN `link(domains)` is called
- THEN the extra questions are appended to the last sub-domain's questions list

### Requirement: JSON output

The system SHALL produce structured JSON with the following shape:

```json
[
  {
    "name": "Domain Name",
    "sl_no": 1,
    "description": "...",
    "sub_domains": [
      {
        "name": "Sub-Domain Name",
        "sl_no": 1,
        "description": "...",
        "questions": [
          {
            "sl_no": 1,
            "question": "Question text",
            "abhilasha": "Yes/No or marks",
            "pragati": "Yes/No or marks",
            "jagriti": "Yes/No or marks"
          }
        ]
      }
    ]
  }
]
```

### Requirement: CLI interface

The system SHALL provide a command-line interface accepting a `.docx` input path and optional `-o` output path.

The system SHALL exit with a non-zero code and error message on invalid input or parsing failure.

#### Scenario: CLI usage

- GIVEN the CLI is invoked with `python main.py input.docx`
- WHEN the file is valid
- THEN it writes `input.json` with the extracted data
- AND prints a summary to stdout

### Requirement: Error handling

The system SHALL handle malformed or missing files gracefully with descriptive error messages.
