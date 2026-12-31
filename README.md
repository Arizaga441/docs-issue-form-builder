### TL;DR

- A generated Issue Form should preserve explicit support questions and their source fields rather than inventing a diagnostic questionnaire.
- This project compiles a marked HTML guide into YAML containing input, textarea, and dropdown elements.
- Unique IDs, nonempty labels, explicit required states, and bounded distinct options are checked before output is written.
- The YAML is parsed back and compared with the validated form object.
- Nstdata Crawl supplies optional HTML; local validation does not establish actual GitHub rendering or server acceptance.

## Compile a reviewed guide into a small form

A support form is easier to maintain when every question has a clear origin. Copying a guide into YAML manually can leave outdated field names, duplicate IDs, or required dropdown options that no longer match the supported workflow.

This repository uses source markers to make conversion reviewable. The pipeline is accepted HTML, question extraction, supported-subset validation, YAML serialization, and a parsed round trip. The output remains an example until its owner chooses to review and install it.

GitHub's [Issue Form configuration](https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/syntax-for-issue-forms) uses YAML with top-level name, description, and body fields. This project supports a small part of that format and does not expose every available feature through page attributes.

## Install the parser and reproduce the example

The project requires Python 3.12, `PyYAML==6.0.3`, the pinned Nstdata SDK, and HTML parsing dependencies. The guide is original fictional material, so its demo needs no service credential.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python forms.py demo --out runs/demo
```

The suite includes actual SDK requests to a local HTTP server with fictional credentials. Those checks establish serialization and reference retrieval without contacting a cloud account. The generated example contains three fields, two required answers, and one dropdown.

Use a new output directory. Existing directories are refused so a build cannot replace previously reviewed YAML. The [committed report](examples/demo/report.md) and [generated example](examples/demo/bug_report.yml) show the executed result.

Live acquisition needs your own valid key, service access, connectivity, and authorization for the selected public page. Authenticated collection was not run for this package. Actual GitHub rendering was also not tested; that separate boundary remains explicit below.

## Mark source fields instead of inferring questions

The parser expects one `main[data-form-name]` with a description. Each question appears in a `section[data-field-id]` declaring its type and an explicit true or false required state. A single marked label and description supply displayed text.

Input and textarea questions accept no options. A dropdown requires two to ten distinct nonempty options. The [original guide](fixtures/support.html) includes a colon in a label and an ampersand in a description and option so serialization is exercised with meaningful punctuation.

This contract keeps extraction narrow. A paragraph mentioning operating systems does not become a dropdown automatically. A checkbox type is rejected until the parser, validator, examples, and tests deliberately support it.

The field map records ID, section number, source URL, and HTML digest. Those identifiers explain where output came from. They do not establish that a question is useful, its wording is current, or collecting a response is appropriate for a public tracker. A maintainer still reviews the generated questionnaire.

## Validate the local supported subset

The validator checks the envelope and every supported field before emitting YAML. Only input, textarea, and dropdown elements are allowed. Unknown top-level keys, unsupported attributes, repeated IDs, empty text, and invalid required-state types reject the build.

GitHub's [form element syntax](https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/syntax-for-githubs-form-schema) describes these types and attributes. The repository adds local bounds: one to twenty fields, short safe IDs, bounded text, and small option lists. These bounds define the example's supported surface rather than GitHub-wide limits.

Required must be a Python boolean after parsing. A string containing `true` is not equivalent. This distinction avoids confusion as configuration crosses HTML attributes, Python objects, and YAML scalars. Whitespace-only metadata, labels, descriptions, and choices are also rejected.

The generator refuses options attached to ordinary text inputs. It does not discard those options and produce a form that looks successful while silently losing source content. Unsupported guides stop before a publishable form is written.

## Serialize YAML and read it back

The serializer uses PyYAML's safe object interface. The [PyYAML documentation](https://pyyaml.org/wiki/PyYAMLDocumentation) describes its parser and emitter; the project uses safe dumping and loading for a validated mapping instead of constructing YAML through string concatenation.

After serialization, the program parses the file, repeats local validation, and compares the restored object with the original form. That round trip catches altered scalar interpretation or structure before the artifact leaves the build step.

The round trip is a library check, not remote acceptance evidence. The generator writes no labels, assignees, projects, or default issue title. Those repository-owned settings remain outside its source contract instead of receiving invented values.

Output contains `bug_report.yml`, `field-sources.json`, and reports. JSON records field counts and explicitly sets `github_rendering_verified` to false. A successful build therefore cannot be mistaken for a successful server preview. Keep the source map alongside the reviewed YAML when questions change later.

## Preview the file before enabling it

The example remains under `examples/demo` and is not installed as this repository's own template. Review wording and required answers first, especially anything that could encourage contributors to paste tokens, account details, or private logs into a public issue.

**GitHub rendering gap:** actual acceptance and rendering were not tested. To evaluate reviewed output, copy `bug_report.yml` into `.github/ISSUE_TEMPLATE` in an appropriate repository and inspect the issue chooser and form before using it for contributors.

This package performs no remote action. Its `GITHUB_UPLOAD.md` explains uploading the tutorial; installing the generated example is a separate choice. The source-field map provides an inspectable basis for later edits but cannot replace that preview.

For another local build, run:

```bash
python forms.py build --manifest fixtures/manifest.json --out runs/rebuild
```

The command exits 0 after a valid build and 1 after invalid input or failure. Existing paths are refused. The implementation includes no automatic publish, issue creation, or repository settings operation.

## Retrieve an approved guide through the SDK

Optional collection uses the [Nstdata Python SDK](https://docs.nstdata.io/docs/sdks/python/overview?utm_source=github-post&utm_content=docs-issue-form-builder) to retrieve full returned HTML for the explicit adapter. Form generation stays local, allowing the same compiler to consume carefully prepared manual observations.

The application reads `NSTDATA_API_KEY` from process environment variables. `.env.example` is a template and is not automatically loaded. Referenced HTML is read inside the open client, and uncertain tasks are not automatically resubmitted.

**Credential gap:** this command requires your own valid key and was not run against the service. Replace the fictional address with an authorized public page matching the field layout, or adapt and test the parser first.

```bash
python forms.py collect --url https://guides.example.test/support --out captures/guide
```

Only completed, successful observations with a known successful target response and an explicitly false truncation flag are accepted. A failed or uncertain page cannot become an apparently complete questionnaire. Keep real captures private when their content or identifiers are not intended for publication.

## FAQ

**Q: Does the generator infer questions with an AI model?**

No. It compiles explicitly marked questions, types, descriptions, and options. No model call is part of the workflow.

**Q: Does a YAML round trip prove GitHub accepts the form?**

No. The round trip verifies local syntax and object preservation. GitHub rendering requires a separate repository preview.

**Q: Which field types are supported?**

The subset supports input, textarea, and dropdown. Other features require explicit implementation and tests before being accepted.

**Q: Is the example enabled when this repository is uploaded?**

No. It stays under `examples/demo`. Its owner must review and copy it to the intended repository's Issue Template directory.

**Q: Can the example run without a Nstdata key?**

Yes. Original fixtures, YAML generation, local validation, and SDK loopback tests need no real credentials. Only optional acquisition requires access.
