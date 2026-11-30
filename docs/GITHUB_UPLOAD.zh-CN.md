# 上传到 GitHub

项目已经在本地整理完成。建议仓库名：`effective-bethe-ansatz`。

建议英文 Description：

> Research code and reproducible benchmarks for the effective Bethe ansatz in nearly integrable quantum spin chains.

## 上传方法：GitHub Desktop

该项目包含超过 100 个文件，适合使用 [GitHub Desktop](https://desktop.github.com/) 保持整个目录结构。

1. 登录 GitHub Desktop，选择 **File → Add local repository**，选择解压后的 `effective-bethe-ansatz` 文件夹。
2. 如果提示该目录不是 Git 仓库，选择界面中的 **create a repository here**。确认 Repository path 就是当前文件夹，避免再套一层同名文件夹。
3. 检查待提交列表，保留现有 README 和目录。填写提交说明，例如 `Organize EBA research code and reproducible examples`，提交到本地仓库。
4. 点击 **Publish repository**，选择自己的账号，名称使用 `effective-bethe-ansatz`。
5. 整理期间可以保留 **Keep this code private**；准备公开展示时再设置为 Public。个人网页的访客需要公开仓库才能查看。
6. 发布成功后复制仓库网址，交给老师。

项目没有替作者选择许可证。需要声明开源许可时，由作者决定适用的许可证，再添加 LICENSE。附带 PDF 是原始研究稿，首页引用正式发表论文。

## 也可以使用 Git 命令

先在 GitHub 创建空仓库，不再勾选新增 README、.gitignore 或 LICENSE。然后在本地项目根目录运行以下命令，并把 `YOUR-USERNAME` 改为你的真实用户名：

```bash
git init -b main
git add .
git commit -m "Organize EBA research code and reproducible examples"
git remote add origin https://github.com/YOUR-USERNAME/effective-bethe-ansatz.git
git push -u origin main
```

使用 GitHub 提供的登录流程完成认证。以上命令是上传指南，本次整理没有运行 `git push` 或创建远程仓库。

## 放到个人网页的文字

> **Effective Bethe Ansatz:** Research code, numerical experiments, and reproducible benchmarks accompanying our paper on nearly integrable quantum many-body systems.

将这段描述和实际仓库链接发给老师即可。可以在仓库 About 中加入 `quantum-many-body`、`bethe-ansatz`、`quantum-physics`、`variational-methods`、`pytorch` 等主题。

参考：[GitHub Desktop 添加本地仓库](https://docs.github.com/en/desktop/adding-and-cloning-repositories/adding-a-repository-from-your-local-computer-to-github-desktop)、[GitHub 仓库创建说明](https://docs.github.com/en/repositories/creating-and-managing-repositories/quickstart-for-repositories)、[上传文件说明](https://docs.github.com/en/repositories/working-with-files/managing-files/adding-a-file-to-a-repository)。

