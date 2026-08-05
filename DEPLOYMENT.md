# 中文课程站部署说明

已经生成好的本地部署包是：

```text
build/site-upload.zip
```

解压后必须上传压缩包内的全部内容，而不是上传 `site-upload` 文件夹本身，也不要只上传 `docs`。站点使用与 Hugging Face 官方课程一致的绝对路径 `/docs/deep-rl-course/main/zh/...`，因此应部署在一个域名或子域名的根目录。

## 推荐：虚拟主机

把 `site-upload.zip` 解压后，将其中全部文件上传到网站根目录：

- cPanel：`public_html/`
- Plesk：`httpdocs/`
- 宝塔面板：`/www/wwwroot/你的域名/`
- 其他面板：面板标注的 Document Root、网站根目录或 `wwwroot/`

上传后访问域名根路径 `/`，它会自动跳转到：

```text
/docs/deep-rl-course/main/zh/unit0/introduction
```

Apache 虚拟主机会自动读取包内的 `.htaccess`。如果主机商禁止 `.htaccess`，页面仍可通过包内同时生成的 `路径/index.html` 访问。

## Nginx 服务器

将压缩包内容放到：

```text
/var/www/deep-rl-class-cn/
```

Nginx 配置示例：

```nginx
server {
    listen 80;
    server_name rl.example.com;

    root /var/www/deep-rl-class-cn;
    index index.html;

    location / {
        try_files $uri $uri/ /404.html;
    }
}
```

把 `server_name` 改成实际域名，然后检查并重载配置：

```bash
sudo nginx -t
sudo systemctl reload nginx
```

最后在服务器面板或 Certbot 中开启 HTTPS。

## 从 GitHub Actions 下载部署包

每次推送到 `main`，工作流 `Build deployable course site` 都会自动构建：

1. 打开仓库的 **Actions** 页面。
2. 打开最新一次 `Build deployable course site`。
3. 在页面底部下载 artifact：`deep-rl-class-cn-site`。
4. 解压 artifact，再解压其中的 `site-upload.zip`。
5. 将 `site-upload.zip` 内全部内容上传到上述网站根目录。

## GitHub Pages 限制

默认项目站地址 `https://fefhog.github.io/deep-rl-class-cn/` 不是域名根路径，而构建结果使用官方的 `/docs/...` 绝对路径，因此普通 GitHub Pages 项目站不能直接使用这个包。

只有在给 GitHub Pages 绑定独立自定义域名、让站点位于该域名根路径时才适合部署。你已经有服务器和虚拟主机，直接将部署包上传到虚拟主机根目录是最省事、最稳定的方案。

## 本地重新构建

Windows PowerShell：

```powershell
git clone https://github.com/huggingface/doc-builder.git .doc-builder
git -C .doc-builder checkout 9a495345d297ea11ab6f172524d7ee91a22a8baf
python -m venv .venv-site
.\.venv-site\Scripts\python -m pip install -e .\.doc-builder
.\.venv-site\Scripts\Activate.ps1
.\scripts\build_site.ps1
```

Linux/macOS：

```bash
git clone https://github.com/huggingface/doc-builder.git .doc-builder
git -C .doc-builder checkout 9a495345d297ea11ab6f172524d7ee91a22a8baf
python3 -m venv .venv-site
. .venv-site/bin/activate
python -m pip install -e ./.doc-builder
bash scripts/build_site.sh
```

构建产物不会提交进 Git；可上传目录为 `build/site-upload/`，压缩包为 `build/site-upload.zip`。
