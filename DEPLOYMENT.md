# 部署说明

本仓库保存的是 Hugging Face `doc-builder` 使用的 MDX 源文件，不是可以直接上传后运行的网站。部署前需要先生成静态 HTML。

## 1. 本地预览

需要 Python 3.10+ 和 Node.js 20+：

```bash
pip install hf-doc-builder
doc-builder preview deep-rl-course units/zh --not_python_module
```

终端会显示本地预览地址。修改 `_toctree.yml` 或新增页面后，需要重启 preview。

## 2. 构建静态 HTML

```bash
doc-builder build deep-rl-course units/zh \
  --build_dir build \
  --html \
  --not_python_module \
  --language zh
```

构建完成后，在 `build` 目录中找到包含 `index.html` 的站点目录：

```bash
find build -name index.html
```

Windows PowerShell：

```powershell
Get-ChildItem build -Recurse -Filter index.html
```

后续需要发布的是包含入口 `index.html` 的整个目录，而不是 MDX 源文件。

## 3. 部署到服务器（推荐）

在服务器安装 Python、Node.js 和 Nginx，克隆仓库并执行上面的静态构建命令。然后把生成的站点目录复制到 `/var/www/deep-rl-class-cn`。

Nginx 示例：

```nginx
server {
    listen 80;
    server_name rl.example.com;

    root /var/www/deep-rl-class-cn;
    index index.html;

    location / {
        try_files $uri $uri/ /index.html;
    }
}
```

检查并重载配置：

```bash
sudo nginx -t
sudo systemctl reload nginx
```

正式使用时建议通过 Certbot 或服务器面板配置 HTTPS。

## 4. 部署到虚拟主机

虚拟主机不需要运行 Python 或 Node.js。先在本地或 CI 中生成静态 HTML，再通过 FTP、SFTP 或主机面板，把站点目录中的全部文件上传至 `public_html`、`wwwroot` 或主机指定的网站根目录。

如果刷新子页面出现 404，需要在主机面板启用 fallback，或者添加与平台匹配的 rewrite 规则，将不存在的路径回退到 `index.html`。

## 5. 部署到 GitHub Pages

不能直接选择仓库根目录作为 Pages 来源，因为 GitHub Pages 不会自动编译本项目的 MDX 和 Hugging Face 组件。需要使用 GitHub Actions：

1. 在仓库 `Settings → Pages` 中，将 Source 设为 **GitHub Actions**。
2. Workflow 中安装 Python、Node.js 20+ 和 `hf-doc-builder`。
3. 执行“构建静态 HTML”中的命令。
4. 用 `actions/upload-pages-artifact` 上传包含 `index.html` 的生成目录。
5. 用 `actions/deploy-pages` 发布 artifact。

项目站点的默认地址为：

```text
https://fefhog.github.io/deep-rl-class-cn/
```

`doc-builder` 生成的站点最初面向 Hugging Face 文档基础设施。若生成页面中的静态资源或链接使用根路径，部署在 `/deep-rl-class-cn/` 子路径时可能需要调整；绑定自定义域名到 Pages 根路径，或使用独立服务器/Nginx，通常更省事。

## 建议

- 想最快上线且已有服务器：使用静态构建 + Nginx。
- 只有传统虚拟主机：本地构建后上传静态目录。
- 想免费托管并接受调试 Actions：使用 GitHub Pages。
- 想完全复刻 Hugging Face 的课程页面：继续使用 `hf-doc-builder`，不要直接用 Jekyll 渲染 MDX。
