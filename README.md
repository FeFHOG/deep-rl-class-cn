# Hugging Face 深度强化学习课程中文翻译

> [!IMPORTANT]
> 本仓库是 [Hugging Face Deep Reinforcement Learning Course](https://github.com/huggingface/deep-rl-class) 的**非官方简体中文翻译**。本项目只负责翻译与中文排版校对，不是课程的官方中文版，也不代表 Hugging Face 或原作者立场。

课程内容、代码、插图及相关权利归原项目和原作者所有。本仓库保留英文源文件及 Apache License 2.0，仅对自然语言内容提供中文翻译；代码、公式、API、URL 和固定技术缩写原则上保持不变。

<img src="https://huggingface.co/datasets/huggingface-deep-rl-course/course-images/resolve/main/en/unit0/thumbnail.jpg" alt="Hugging Face 深度强化学习课程"/>

## 项目内容

- 中文课程正文：[`units/zh`](units/zh)
- 英文原文：[`units/en`](units/en)
- 中文 notebook：位于原 notebook 旁，文件名以 `_zh.ipynb` 结尾
- 翻译约定：[`TRANSLATION_ZH.md`](TRANSLATION_ZH.md)
- 部署说明：[`DEPLOYMENT.md`](DEPLOYMENT.md)

目前包含 114 篇中文 MDX 文档和 10 份中文 notebook。

## 开始阅读

- 中文课程入口：[`units/zh/unit0/introduction.mdx`](units/zh/unit0/introduction.mdx)
- 中文目录：[`units/zh/_toctree.yml`](units/zh/_toctree.yml)
- 原版在线课程：https://huggingface.co/deep-rl-course/unit0/introduction

## 本地预览

本项目使用 Hugging Face `doc-builder`。安装 Python、Node.js 20+ 后运行：

```bash
pip install hf-doc-builder
doc-builder preview deep-rl-course units/zh --not_python_module
```

生成静态 HTML：

```bash
doc-builder build deep-rl-course units/zh \
  --build_dir build \
  --html \
  --not_python_module \
  --language zh
```

服务器、虚拟主机与 GitHub Pages 的完整操作见 [`DEPLOYMENT.md`](DEPLOYMENT.md)。

## 翻译说明

- 固定缩写保留英文，例如 RL、DRL、MDP、MC、TD、DQN、A2C、PPO、MARL、RLHF、LLM。
- 算法、框架和专业术语以英文为主，首次出现时酌情附中文解释。
- code cell、命令、变量名、公式、URL、文件路径和模型 ID 不翻译。
- 中文翻译可能存在疏漏；如发现问题，欢迎提交 Issue 或 Pull Request。

## 上游项目与版权

- 上游仓库：[huggingface/deep-rl-class](https://github.com/huggingface/deep-rl-class)
- 原课程作者：Thomas Simonini、Omar Sanseviero 及原项目贡献者
- 原项目许可证：[Apache License 2.0](LICENSE.md)

引用课程时请引用原项目：

```bibtex
@misc{deep-rl-course,
  author = {Simonini, Thomas and Sanseviero, Omar},
  title = {The Hugging Face Deep Reinforcement Learning Class},
  year = {2023},
  publisher = {GitHub},
  journal = {GitHub repository},
  howpublished = {\url{https://github.com/huggingface/deep-rl-class}},
}
```
