# 徐州工程学院论文指导 Skill

这是一个面向 **徐州工程学院金融学院本科毕业论文** 工作流的 Codex Skill，用于把论文指导、论文评阅和指导日志生成三个高频任务标准化。

## 项目用途

本 skill 主要服务于以下场景：

- 指导教师根据学生论文生成 Markdown 版修改指导文件
- 评阅教师根据学生论文撰写评阅意见并给出分数
- 根据论文进展生成指导日志 TXT
- 在配置服务器信息后自动上传指导日志
- 依据学院毕业论文模板进行格式检查和终稿提交提醒

## 核心能力

### 1. 论文指导

根据学生论文内容生成正式的指导文件，通常包括：

- 论文基本信息
- 总体评价
- 主要问题
- 逐章修改建议
- 格式与参考文献检查
- 终稿修改清单

输出文件建议命名为：

```text
论文指导-{学生姓名}-{YYYYMMDD}.md
```

### 2. 论文评阅

以评阅教师视角输出：

- 评阅意见
- 主要优点
- 不足与修改建议
- 百分制分数
- 建议等级
- 是否建议答辩或推优

默认评分采用百分制，并按优秀、良好、中等、及格、不及格给出等级判断。

### 3. 指导日志

生成学校论文管理场景中常用的指导日志 TXT，单次记录包括：

- 指导时间
- 指导方式
- 指导内容
- 存在问题
- 修改要求
- 学生落实情况

输出文件建议命名为：

```text
指导日志-{学生姓名}-{YYYYMMDD}.txt
```

## 仓库结构

```text
xzit-thesis-guidance/
├── SKILL.md
├── README.md
├── agents/
│   └── openai.yaml
├── assets/
│   └── templates/
│       └── 徐州工程学院金融学院毕业论文模板.doc
├── references/
│   └── output-templates.md
└── scripts/
    └── upload_guidance_log.py
```

## 重要依据

`assets/templates/徐州工程学院金融学院毕业论文模板.doc` 是本 skill 的重要格式依据。

在进行格式检查、终稿修改、匿名化检查或提交前审查时，应优先参考该模板中的封面、声明、摘要、目录、正文层级、图表、参考文献和附录要求。

## 使用方式

在 Codex 中可以这样调用：

```text
用 $xzit-thesis-guidance 给这篇徐州工程学院金融学院本科论文生成三件套。
```

也可以分别调用：

```text
用 $xzit-thesis-guidance 根据这篇论文生成指导意见。
```

```text
用 $xzit-thesis-guidance 作为评阅老师给这篇论文写评阅意见和分数。
```

```text
用 $xzit-thesis-guidance 生成指导日志并上传。
```

## 指导日志上传

上传脚本位于：

```text
scripts/upload_guidance_log.py
```

支持三种方式。

### 复制到共享目录

```powershell
$env:XZIT_LOG_UPLOAD_METHOD="copy"
$env:XZIT_LOG_UPLOAD_DIR="D:\upload\logs"
python scripts\upload_guidance_log.py --file "指导日志-张三-20260601.txt"
```

### HTTP 上传

```powershell
$env:XZIT_LOG_UPLOAD_METHOD="http"
$env:XZIT_LOG_UPLOAD_URL="https://example.com/upload"
$env:XZIT_LOG_UPLOAD_TOKEN="your-token"
python scripts\upload_guidance_log.py --file "指导日志-张三-20260601.txt"
```

### SFTP 上传

```powershell
$env:XZIT_LOG_UPLOAD_METHOD="sftp"
$env:XZIT_SFTP_HOST="example.com"
$env:XZIT_SFTP_USER="username"
$env:XZIT_SFTP_REMOTE_DIR="/upload/logs"
python scripts\upload_guidance_log.py --file "指导日志-张三-20260601.txt"
```

如果没有配置上传参数，脚本会保留本地 TXT 文件并提示缺少服务器配置。

## 输出原则

- 先阅读论文正文，再生成判断
- 不编造实习、获奖、查重率、成绩、签字或服务器信息
- 不确定的信息使用 `[待核对]`
- 指导意见要具体、可执行、能帮助学生修改
- 评阅意见要体现独立评阅立场，并且分数要与论文质量一致
- 指导日志优先使用真实指导日期，没有日期时使用占位符

## 适用范围

本 skill 主要面向徐州工程学院金融学院本科毕业论文，尤其适用于信用管理、金融风险管理、公司金融、证券投资、债券信用风险、企业财务风险分析等方向的论文。

