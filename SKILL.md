---
name: xzit-thesis-guidance
description: "Use when Codex needs to process Xuzhou University of Technology (徐州工程学院) Finance College undergraduate thesis materials as a thesis advisor or reviewer: produce a Markdown advisor guidance file from a student's thesis, write reviewer comments and score, generate thesis advising log TXT files, or upload advising logs to a configured server. Trigger on 徐州工程学院论文指导, 金融学院本科论文, 指导老师指导论文, 评阅老师评阅论文, 评阅意见和分数, 指导日志, 上传指导日志, 毕业论文三件套, or similar thesis workflow requests."
---

# XZIT Thesis Guidance

## Core Workflow

Use this skill for the recurring 徐州工程学院金融学院本科毕业论文 workflow:

1. Read the student's thesis or draft before writing judgments. For `.doc`/`.docx`, prefer the local `docx` skill or Word/WPS automation; for PDF, extract text with an available PDF parser. Do not edit source thesis files unless explicitly asked.
2. Identify the requested mode:
   - Advisor guidance: create a Markdown guidance file.
   - Reviewer evaluation: write review comments and score.
   - Advising log: generate a TXT log and upload it if configured.
   - If the user asks for "三件套", produce all three outputs.
3. Extract evidence: student name, class, major, title, abstract, chapter outline, research method, data source, model/results, references, formatting issues, and any awards/practice facts supplied by the user.
4. Treat the bundled school template `assets/templates/徐州工程学院金融学院毕业论文模板.doc` as the primary formatting basis when checking title pages, declarations, abstracts, contents, headings, captions, references, appendices, and final submission readiness.
5. Write in formal Chinese suitable for 徐州工程学院金融学院本科毕业论文 administration. Keep comments specific to the thesis. Mark missing factual fields as `[待核对]`; never invent internships, awards, scores, duplication rates, signatures, or server details.
6. Save deliverables beside the thesis or in the user-specified folder. Use file names:
   - `论文指导-{学生姓名}-{YYYYMMDD}.md`
   - `评阅意见-{学生姓名}-{YYYYMMDD}.md`
   - `指导日志-{学生姓名}-{YYYYMMDD}.txt`

For output skeletons and scoring language, read `references/output-templates.md` only when composing deliverables.

## Advisor Guidance Mode

Create a Markdown file that helps the student revise the thesis, not a generic evaluation. Include:

- Basic information: student, major/class, title, advisor, draft version/date if known.
- Overall diagnosis: one concise paragraph.
- Main issues: prioritize content, method/data/model, structure/logic, formatting, references, and academic writing.
- Chapter-by-chapter guidance: identify what to add, delete, verify, or rewrite.
- Finalization checklist: concrete tasks before submission or defense.
- Risk notes: plagiarism/AIGC/anonymous-review issues only when evidence is provided or school rules require checking.

Make suggestions actionable. For finance/credit-risk theses, check whether the thesis explains data sources, sample construction, variable definitions, model assumptions, regression/diagnostic results, and whether conclusions match evidence.

When the user asks for format review or finalization, compare the student's document against `assets/templates/徐州工程学院金融学院毕业论文模板.doc` before giving format judgments.

## Reviewer Evaluation Mode

Write as an independent reviewer. Give review comments and a numeric score. Default to a 100-point scale unless the user provides another scale.

Use a balanced rubric:

- Topic value and professional relevance: 15
- Literature/theory foundation: 15
- Research method, data, model, or case evidence: 25
- Analysis depth, conclusion, and application value: 25
- Writing norms, format, figures/tables, and references: 10
- Workload and academic attitude reflected by the thesis: 10

Score bands: 90-100 优秀, 80-89 良好, 70-79 中等, 60-69 及格, below 60 不及格. Tie the score to evidence from the thesis; do not give an "优秀" score if the methods, data, or formatting have unresolved serious issues.

The final output should include:

- Overall review comment.
- Main strengths.
- Main deficiencies and revision advice.
- Suggested score and grade.
- Whether the thesis meets defense/优秀推荐 standards, if requested.

## Advising Log Mode

Generate a TXT file for official advising records. Prefer real dates from task books, opening reports, system records, file metadata, or user-provided schedules. If dates are unavailable, use `[待填写日期]` placeholders instead of inventing official dates.

Each record should include:

- 指导时间
- 指导方式
- 指导内容
- 存在问题
- 修改要求
- 学生落实情况

If the user asks for automatic upload, save the TXT first, then run:

```powershell
& python .\scripts\upload_guidance_log.py --file "<指导日志.txt>"
```

Use the bundled script path relative to this skill folder. Report upload success or the missing configuration clearly.

## Upload Configuration

`scripts/upload_guidance_log.py` supports three methods through environment variables:

- Copy to a mounted/shared directory:
  - `XZIT_LOG_UPLOAD_METHOD=copy`
  - `XZIT_LOG_UPLOAD_DIR=<local or network directory>`
- HTTP multipart upload:
  - `XZIT_LOG_UPLOAD_METHOD=http`
  - `XZIT_LOG_UPLOAD_URL=<upload endpoint>`
  - Optional: `XZIT_LOG_UPLOAD_TOKEN=<bearer token>`
- SFTP upload:
  - `XZIT_LOG_UPLOAD_METHOD=sftp`
  - `XZIT_SFTP_HOST`, `XZIT_SFTP_USER`, `XZIT_SFTP_REMOTE_DIR`
  - Optional: `XZIT_SFTP_PORT`, `XZIT_SFTP_PASSWORD`, `XZIT_SFTP_KEY`

If `XZIT_LOG_UPLOAD_METHOD` is unset, the script auto-detects copy, HTTP, then SFTP based on available variables. If no upload configuration exists, keep the generated TXT locally and ask the user for the missing server method/credentials.
