# Hugging Face 深度强化学习课程中文翻译

> [!IMPORTANT]
> 本仓库只是 [Hugging Face Deep Reinforcement Learning Course](https://github.com/huggingface/deep-rl-class) 的非官方简体中文翻译，不是官方中文版，也不代表 Hugging Face 或原作者立场。课程内容、代码、插图及相关权利归原项目和原作者所有。

![Hugging Face 深度强化学习课程](https://huggingface.co/datasets/huggingface-deep-rl-course/course-images/resolve/main/en/unit0/thumbnail.jpg)

## 在线课程内容

- 中文正文：[`units/zh`](units/zh)
- 英文原文：[`units/en`](units/en)
- 中文 notebook：文件名以 `_zh.ipynb` 结尾
- 翻译约定：[`TRANSLATION_ZH.md`](TRANSLATION_ZH.md)
- 部署说明：[`DEPLOYMENT.md`](DEPLOYMENT.md)

技术术语、算法名和固定缩写以英文为主，第一次出现时按需要附中文说明；代码、公式、API、URL、文件路径和模型 ID 不翻译。

## 独立中文课程站

仓库包含一套基于 Hugging Face 官方 `doc-builder` 的独立站构建流程，并补齐了官方生产构建中原本由 huggingface.co 注入的顶栏、课程目录和页面样式。

推送到 `main` 后，GitHub Actions 会生成名为 `deep-rl-class-cn-site` 的部署包。也可在本地运行：

```powershell
git clone https://github.com/huggingface/doc-builder.git .doc-builder
git -C .doc-builder checkout 9a495345d297ea11ab6f172524d7ee91a22a8baf
python -m venv .venv-site
.\.venv-site\Scripts\python -m pip install -e .\.doc-builder
.\.venv-site\Scripts\Activate.ps1
.\scripts\build_site.ps1
```

最终上传包位于 `build/site-upload.zip`。请解压后把其中的全部内容上传到域名根目录；完整步骤见 [`DEPLOYMENT.md`](DEPLOYMENT.md)。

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
