# 行动指南：小红书图文生成魔法神器开发

你好，Gemini。这是我们本次项目的总行动计划。请严格按照以下里程碑顺序，一步步执行。在每个里程碑完成后，请暂停并等待我的验收确认，只有在我确认通过后，才能进入下一个里程碑。

在开始前，请确保你已经完整学习并理解了 `gemini.md` 和 `rules.md` 中的所有准则。

---

### 里程碑零：项目初始化

**目标**：创建本地Git仓库，并将我们所有的规划文档作为项目的基石进行首次提交。

**执行步骤**:

1.  **初始化仓库**:
    * 在当前项目根目录下，执行 `git init`。
2.  **暂存规划文件**:
    * 执行 `git add gemini.md rules.md cc-runner.md`。
3.  **首次提交**:
    * 执行 `git commit -m "chore: initial commit with project planning documents"`。
4.  **开始记录日志**:
    * 从现在开始，将我们的所有互动和你的执行步骤记录到 `dev_log.md` 中。

**验收成果物**:

* **一个初始化的本地Git仓库**。
* **验收动作**: 我会执行 `git log`，能够看到一次标题为 "chore: initial commit with project planning documents" 的提交记录。

---

### 里程碑一：构建并验证核心视觉引擎 (TDD流程)

**目标**：创建一个像素级完美的、符合 `rules.md` 所有视觉规范的、可作为我们最终产品的**静态HTML/CSS模板**。

**执行步骤**:

1.  **创建测试基准**:
    * 在项目根目录下创建 `./tests/reference/` 目录。
    * 提醒我（人类）：“请根据 `rules.md` 的规范，手动制作 `reference_cover.png` 和 `reference_content.png`，并将它们放置在 `./tests/reference/` 目录下。”
2.  **编写测试脚本**:
    * 在 `./tests/` 目录下编写一个名为 `test_visual_diff.py` 的Python脚本。此脚本需使用 `Pillow` 库。脚本功能是接收两个图片路径作为参数，然后计算并打印出它们之间的像素差异百分比。
3.  **进入“红-绿-重构”循环 (针对首页模板)**:
    * **RED (红)**: 创建 `templates/template_cover.html` 和 `static/style.css` 文件的初版。调用Playwright MCP对其进行截图，然后运行测试脚本与 `reference_cover.png` 对比，记录下初始的失败结果。
    * **GREEN (绿)**: 进入自动迭代。请你自行对比图片间的视觉差异，并结合 `rules.md` 的要求，提出一个CSS或HTML的修改计划。在我批准后，执行修改、重新截图、重新测试。重复此过程，直到像素差异低于30%且经过人工验收。
    * **REFACTOR (重构)**: 在测试通过后，审视并优化你的HTML和CSS代码。
4.  **重复循环 (针对内容页模板)**:
    * 完全重复第3步的循环，但目标是创建 `templates/template_content.html`，并以 `reference_content.png` 为标准进行测试。

**验收成果物**:

* **两个HTML文件**: `templates/template_cover.html` 和 `templates/template_content.html`。
* **一个测试脚本**: `tests/test_visual_diff.py`。
* **验收动作**: 我会用浏览器直接打开这两个HTML文件，它们看起来应该和参考图片基本一致。同时，运行测试脚本，输出的像素差异应小于30%且经过人工验收确认。

**里程碑存档 (Git Commit)**:

* 在我验收通过后，执行 `git add .`。
* 然后执行 `git commit -m "feat: build and verify core visual engine via TDD"`。

---

### 里程碑二：搭建Web应用骨架

**目标**：将我们已经验证过的完美静态模板，封装到一个可以运行的、带有前端交互界面的Flask Web应用中。

**执行步骤**:

1.  **初始化依赖管理**: 创建 `requirements.txt` 文件，并写入 `Flask`、`Pillow` 和 `deepseek`。
2.  **创建配置文件**: 创建 `config.py` 文件，在其中定义 `UPLOAD_FOLDER = './uploads/'` 和 `OUTPUT_FOLDER = './output/'`。
3.  **创建项目结构**: 建立完整的项目目录结构，包括 `uploads/`, `output/` 等，并创建`.gitignore`文件忽略这两个目录及 `*.pyc` 等临时文件。
4.  **编写后端服务**: 创建 `app.py` 文件，编写一个基础的Flask应用，并从`config.py`导入配置。创建路由 (`/`)，渲染并展示 `template_cover.html`。
5.  **构建前端表单**: 修改 `template_cover.html`，将其改造为包含所有输入框、文件上传控件和提交按钮的完整HTML表单。**特别注意：必须根据`rules.md`的要求，实现API Key输入框（密码模式）、显示/隐藏按钮和验证按钮。**

**验收成果物**:

* **核心文件**: `app.py`, `config.py`, `requirements.txt`。
* **验收动作**: 我在终端运行 `pip install -r requirements.txt` 和 `python app.py`后，在浏览器中访问 `http://127.0.0.1:5000`，能看到一个带有所有输入框和按钮（包括API Key相关UI）的完整网页界面。

**里程碑存档 (Git Commit)**:

* 在我验收通过后，执行 `git add .`。
* 然后执行 `git commit -m "feat: create web application skeleton with Flask"`。

---

### 里程碑三：注入AI智能与核心生成逻辑

**目标**：让Web应用“活”起来。实现接收用户输入、调用AI处理文本、并最终生成多张图片的核心功能。

**执行步骤**:

1.  **实现API密钥验证后端**: 创建 `/validate_key` 路由，接收前端传来的密钥并调用DeepSeek API进行验证，向前端返回验证结果。
2.  **实现后端数据接收**: 创建 `/generate` 路由，用于接收前端表单提交的所有数据（包括已验证的API Key），并将上传的图片保存到 `config.py` 中定义的 `UPLOAD_FOLDER` 目录。
3.  **集成AI内容处理**: 编写调用DeepSeek API的Python函数，严格按照 `rules.md` 的规定，实现**智能摘要**、**智能分段**、**重点高亮**和**智能分页**。
4.  **实现图片生成**: 编写动态渲染HTML和调用Playwright MCP的逻辑，对每一页内容进行截图，并根据 `rules.md` 的命名规范保存到 `OUTPUT_FOLDER` 目录。
5.  **返回结果**: 图片生成后，向前端返回一个成功的提示信息，并附上所有生成图片的URL访问路径列表。

**验收成果物**:

* **功能完备的 `app.py`**。
* **验收动作**: 我重新运行Web应用，在首页验证API Key成功后，完整地填写所有信息并提交。成功后，页面应提示我，并提供生成图片的链接。同时，我能在 `output/` 文件夹里，看到所有生成好的PNG图片。

**里程碑存档 (Git Commit)**:

* 在我验收通过后，执行 `git add .`。
* 然后执行 `git commit -m "feat: implement AI content processing and image generation logic"`。

---

### 里程碑四：交付准备

**目标**：编写所有交付文档，并准备好部署文件，确保项目完整可交付。

**执行步骤**:

1.  **编写部署文件**:
    * **指令**: “Gemini，请为我们的Flask应用编写一个 `Dockerfile`。它应该基于 **Python 3.8** 的官方镜像，能安装Playwright的依赖和浏览器核心，复制我们的项目文件，安装`requirements.txt`中的依赖，并最终通过`gunicorn`或类似工具来启动Web服务。”
    * **补充实现**: 镜像中需安装 `nodejs` 与 `npm` 并全局安装 `playwright@1.45.0`，以便在容器内使用 `npx playwright screenshot` 完成 MCP 截图。
2.  **撰写交付文档**:
    * **`README.md`**: 指令：“Gemini，请为项目撰写 `README.md`。内容需包含项目简介、技术栈和亮点，并引导用户查阅`manual.md`。” 需要补充 运行前提、环境变量 LINES_PER_PAGE 与 CHARS_PER_LINE 的作用与示例、uploads/output 路径与 Docker 挂载、数据安全轻量化策略、快速演示步骤、FAQ 入口、版本兼容与许可证说明。
    * **`manual.md`**: 指令：“Gemini，请根据`requirements.txt`和`app.py`的代码，为本项目撰写一份详细的`manual.md`，说明如何在本地（非Docker）环境下配置和运行。” 需要逐块覆盖页面元素与流程，并明确 浏览器存储策略(API Key 与头像)、排版与分页逻辑、封面摘要约120字、全流程示意图与字段规则表。
    * **`deployment.md`**: 指令：“Gemini，请撰写 `deployment.md`，详细说明如何使用`Dockerfile`在我的CentOS 7.9服务器上部署和运行这个应用。”
    * **`experience.md`**: 指令：“Gemini，请通读`dev_log.md`，为本项目撰写一份`experience.md`的初稿，总结流程、挑战和心得。”

**验收成果物**:

* **部署文件**: 包含可用的 `Dockerfile`。
* **完整的交付文档**: `README.md`, `manual.md`, `deployment.md`, `experience.md`。
* **验收动作**: 我会根据 `deployment.md` 尝试构建与运行容器，并检查文档内容是否详实清晰。

**里程碑存档 (Git Commit)**:

* 在我验收通过后，执行 `git add .`。
* 然后执行 `git commit -m "chore: add deployment files and all documentation"`。

---

### 里程碑五：项目交付

**目标**：将我们本地的、包含完整版本历史的Git仓库，推送到一个公开的GitHub远程仓库，完成最终交付。

**执行步骤**:

1.  **创建远程仓库**: 提醒我（人类）：“请先在你的GitHub上创建一个新的**公开**仓库，并把仓库的URL地址提供给我。”
2.  **关联远程仓库**: 等待我提供URL后，执行 `git remote add origin [我提供的URL]`。
3.  **确认主分支名称**: 执行 `git branch -M main`，确保主分支名为`main`。
4.  **推送至GitHub**: 执行 `git push -u origin main`，将所有代码和提交历史推送到远程仓库。

**验收成果物**:

* **一个公开的GitHub仓库链接**。
* **验收动作**: 我会打开你提供的GitHub链接，确认所有项目文件、文档以及清晰的提交历史都已成功上传。