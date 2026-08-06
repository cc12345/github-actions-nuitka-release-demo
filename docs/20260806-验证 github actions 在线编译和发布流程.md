# 任务目标：验证 github actions 在线编译和发布流程
可通过 actions 方式对我的 python 项目进行编译，将编译结果发布到 github release assests，作为功能演示项目，进行全流程的演示验证，为后续其它项目的编译发布任务提供参考

# 具体要求
1 项目设计
最简项目：类似 hello-world 项目，提供简单输出，并打印输出当前的 os、conda、python 等运行时环境信息
项目依赖：采用 nuitka 工具编译 python 代码，conda 环境下执行，这样可以模拟我的当前主力开发项目基础环境

2 验证要求
先在当前 host 上验证，有独立的编译验证脚本，例如：build.py, 
添加支持 github actions 工作的 yml 脚本，然后上传到 github 上，自动触发编译和发布全流程，例如： git push origin  v1.0.0 就可自动完成编译和发布

3 系统要求
github actions 编译发布系统采用 ubuntu，包含 x64、arm64 两类 cpu 架构，发布包名称要体现 os、cpu 等类型信息，方便使用

ref /Users/cai/Downloads/BaiduSyncDisk/AI-New-Infrastructure-MacOS/ github 上通过 actions 进行自动化编译并将结果输出到 release assets.md

# 执行要求
在当前目录下 创建一个新的项目目录，用于实现上述任务，最终完成所有的代码、文档、验证工作，确认 本地 macos 验证编译脚本可工作、github actions 完成在线编译和发布工作（具与 x64，arm64 双架构编译产物）

先给出你的分析建议和落地方案，让我确认。
