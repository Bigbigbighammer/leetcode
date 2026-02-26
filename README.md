# LeetCode ACM 模式在线编辑器

一个本地化的 LeetCode 在线编程平台，支持 ACM 模式（用户自己处理输入输出逻辑）的在线代码编辑器。

## 功能特性

- 📚 **题库同步**: 从 LeetCode 官方 API 同步题目数据
- 💻 **多语言支持**: Python, Java, C++, JavaScript, Go
- 🎨 **Monaco Editor**: 使用 VS Code 同款编辑器，支持语法高亮和智能提示
- ⚡ **本地执行**: 代码在本地沙箱中执行，快速反馈
- 📝 **提交记录**: 保存所有提交历史，方便查看
- 🌙 **深色主题**: 护眼的深色界面设计
- 💾 **自动保存**: 代码自动保存到本地存储

## 快速开始

### 安装依赖

```bash
pip install -r requirements.txt
```

### 启动应用

```bash
python app.py
```

访问 http://localhost:5000

### 首次使用

1. 点击右上角的"同步题目"按钮获取题库数据
2. 点击任意题目进入编辑器
3. 选择编程语言，编写代码
4. 点击"运行"测试代码，或点击"提交"进行完整测试

## 项目结构

```
D:\Project4P\leetcode\
├── app.py                          # Flask 应用入口
├── config.py                       # 应用配置
├── requirements.txt                 # Python 依赖
├── README.md                       # 项目文档
│
├── backend/                        # 后端核心代码
│   ├── api/
│   │   ├── leetcode_api.py         # LeetCode API 封装
│   │   └── github_scraper.py       # GitHub 数据抓取
│   ├── models/
│   │   ├── problem.py              # 题目模型
│   │   ├── test_case.py            # 测试用例模型
│   │   └── submission.py           # 提交记录模型
│   ├── executor/
│   │   ├── sandbox.py              # 沙箱执行器
│   │   ├── language_config.py      # 语言配置
│   │   └── judge.py                # 判题逻辑
│   └── utils/
│       ├── db.py                   # 数据库工具
│       └── cache.py                # 缓存工具
│
├── frontend/
│   ├── static/
│   │   ├── css/style.css          # 全局样式
│   │   └── js/
│   │       ├── app.js              # 全局逻辑
│   │       ├── api.js              # API 封装
│   │       ├── editor.js           # 编辑器逻辑
│   │       ├── list.js             # 题目列表逻辑
│   │       └── submissions.js      # 提交记录逻辑
│   └── templates/
│       ├── base.html               # 基础模板
│       ├── index.html              # 题目列表
│       ├── problem.html            # 题目详情/编辑器
│       └── submissions.html        # 提交历史
│
├── data/
│   └── problems.json               # 题目数据缓存
│
└── database/
    └── leetcode.db                 # SQLite 数据库
```

## 支持的编程语言

| 语言 | 编译/运行命令 |
|------|--------------|
| Python 3 | `python` |
| Java | `javac` + `java` |
| C++ | `g++` |
| JavaScript (Node.js) | `node` |
| Go | `go run` |

## ACM 模式说明

本编辑器采用 ACM 模式，用户需要自己处理输入输出的逻辑：

### Python 示例

```python
import sys

def main():
    # 读取所有输入
    data = sys.stdin.read().strip().split()
    # 处理输入...

    # 输出结果
    print(result)

if __name__ == "__main__":
    main()
```

### Java 示例

```java
import java.util.*;

public class Solution {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        // 处理输入...

        // 输出结果
        System.out.println(result);
        sc.close();
    }
}
```

## ACM 格式化说明

题目详情与示例会在拉取时尝试转换为 ACM stdin/stdout 形式：

- 根据 `metaData` 自动生成 Input/Output 规格块并插入到题面顶部
- 示例输入会从 `a = ..., b = ...` 形式规整为多行 stdin
- 可选 AI 端点用于更严格的格式转换

### AI 配置

设置以下环境变量后，系统会调用 OpenAI 兼容的 Chat Completions 接口：

- `ACM_AI_ENDPOINT`: 例如 `https://api.openai.com/v1/chat/completions`
- `ACM_AI_API_KEY`: API Key
- `ACM_AI_MODEL`: 模型名（默认 `gpt-4o-mini`）

### ACM 格式化演示脚本

```bash
python scripts/acm_format_demo.py
```

## 配置说明

编辑 `config.py` 可以修改以下配置：

- `DATABASE_PATH`: 数据库文件路径
- `EXECUTION_TIMEOUT`: 代码执行超时时间（秒）
- `EXECUTION_OUTPUT_LIMIT`: 输出大小限制（字节）
- `TEMP_CODE_DIR`: 临时代码目录

## 技术栈

| 层级 | 技术选型 |
|------|---------|
| Web 框架 | Flask |
| 数据库 | SQLite 3 |
| 代码编辑器 | Monaco Editor (VS Code 同款) |
| 样式框架 | Tailwind CSS (CDN) |
| 前端框架 | Alpine.js (CDN) |
| HTTP 客户端 | requests |
| 代码执行 | subprocess (进程隔离) |

## 安全注意事项

本编辑器在本地沙箱中执行用户代码，但仍请注意：

1. 不要在生产环境中使用本编辑器
2. 执行代码有超时和资源限制
3. 仅在可信环境中使用

## 开发计划

- [ ] 添加更多测试用例
- [ ] 支持自定义测试用例
- [ ] 添加代码排名功能
- [ ] 支持多人比赛模式
- [ ] 添加题解分享功能

## 许可证

MIT License
