# 📚 MK · 个人知识库

一个功能全面的**个人知识管理系统**，基于 Python + Vue 构建。用纯 Markdown 文件存储你的知识，支持 AI 智能问答、双向链接、知识图谱、闪卡复习等高级功能。

> 写自己的笔记，建自己的知识王国。

---

## ✨ 功能特性

### 📝 基础体验
- **Markdown 编辑器**：实时预览、代码高亮、KaTeX 数学公式
- **图片嵌入 + 附件上传**：编辑器一键插入图片/附件
- **暗黑模式**：一键切换，跟随系统偏好
- **自动备份**：每 6 小时自动打包，可手动备份/下载
- **大纲视图**：阅读页右侧显示标题导航

### 🔗 知识组织
- **分类 + 标签**：文件夹式分类，`#标签` 自动提取
- **双向链接**：`[[笔记名]]` 互相引用，自动建立连接
- **反向链接**：显示谁引用了当前笔记
- **知识图谱**：可视化笔记间的关联网络，可拖拽缩放

### 🤖 AI 智能（DeepSeek 等 OpenAI 兼容接口）
- **RAG 私有库问答**：基于你的笔记回答问题，附带资料来源
- **AI 摘要**：长笔记一键提炼要点
- **AI 翻译**：选中外文段落直接翻译
- **AI 自测**：根据笔记生成选择题/判断题（答案可折叠、含干扰项）

### 🎓 学习功能
- **模板系统**：读书笔记、错题、学习计划等模板一键新建
- **闪卡间隔重复**：SM-2 算法，Anki 式记忆卡片
- **错题本**：题干/答案/反思，学科分类管理
- **网页剪藏**：输入 URL 一键抓取正文存为笔记
- **PDF 导入**：上传 PDF 提取全文生成笔记
- **图片 OCR**：内置 RapidOCR，识别图片文字（无需额外安装）

### 🔒 数据安全
- **历史版本**：每次保存自动留存，可一键恢复
- **批量导出/导入**：一键导出全部笔记为 zip
- **访问密码**：可选启用登录保护

---

## 🚀 快速开始

### 环境要求
- Python 3.8+
- Node.js 16+（用于构建前端，可选）

### 安装运行

```bash
# 1. 安装 Python 依赖
pip install -r requirements.txt

# 2. 构建前端（首次需要）
cd frontend
npm install
npm run build
cd ..

# 3. 一键启动
python run.py
```

浏览器打开 **http://localhost:8937** 即可使用。

> 默认端口 8937，可通过环境变量 `PORT` 修改。

### 启用 AI 功能
1. 打开 `设置` 页面
2. 填写 API Key（支持 DeepSeek / OpenAI / 通义千问等 OpenAI 兼容接口）
3. 保存后即可使用 AI 问答、摘要、翻译、自测

### 冒烟测试

```bash
python scripts/smoke_test.py
```

自动启动服务，测试 26 项核心功能，验证知识库是否正常。

---

## 🏗️ 项目结构

```
个人知识库/
├── app/                    # Python 后端（FastAPI）
│   ├── main.py             # 应用入口
│   ├── models.py           # 数据模型
│   ├── routers/            # API 路由
│   │   ├── notes.py        #   笔记 CRUD
│   │   ├── ai.py           #   AI 问答/摘要/翻译/自测
│   │   ├── flashcards.py   #   闪卡
│   │   ├── mistakes.py     #   错题
│   │   ├── graph.py        #   知识图谱
│   │   └── ...
│   └── services/           # 业务服务
├── frontend/               # Vue 3 前端
│   └── src/
│       ├── views/          # 页面组件
│       └── components/     # UI 组件
├── knowledge/              # 你的笔记（Markdown 文件）
├── templates/              # 笔记模板
├── scripts/                # 工具脚本（冒烟测试等）
├── run.py                  # 一键启动
└── requirements.txt
```

---

## 🛠️ 技术栈

| 层 | 技术 |
|----|------|
| 后端 | Python · FastAPI · SQLAlchemy · SQLite |
| 前端 | Vue 3 · Vite · Tailwind CSS |
| AI | OpenAI SDK（兼容 DeepSeek 等） |
| OCR | RapidOCR |
| 算法 | SM-2 间隔重复 · 中文分词 jieba |

---

## 📝 License

[MIT](LICENSE)

## 🙏 致谢

感谢所有开源项目：FastAPI、Vue、Tailwind、RapidOCR、trafilatura 等。
