# qwen-chan-stickers

千问娘 / 千问大小姐 Q 版表情包，共 12 张，透明背景、中文配字。

角色原设：Bilibili UP 主 **ZipZipPipe（胖次狐）**。本仓库是非官方二创，仅限个人非商业使用，与阿里巴巴 / 千问官方无关。

![预览](docs/contact-sheet.png)

## 表情清单

| # | 文件 | 台词 |
|---|------|------|
| 01 | `01_hello.png` | 你好呀～ |
| 02 | `02_roger.png` | 收到！ |
| 03 | `03_nice.png` | 干得漂亮 |
| 04 | `04_speechless.png` | 无语 |
| 05 | `05_humph.png` | 哼！ |
| 06 | `06_cry.png` | 呜呜 |
| 07 | `07_eh.png` | 诶？ |
| 08 | `08_online.png` | 在吗？ |
| 09 | `09_slack.png` | 摸鱼中 |
| 10 | `10_milktea.png` | 请你喝奶茶 |
| 11 | `11_goodnight.png` | 晚安 |
| 12 | `12_ojousama.png` | 大小姐驾到 |

## 尺寸

| 目录 | 规格 | 用途 |
|------|------|------|
| `out/240/` | 240×240 RGBA PNG，55–66 KB | 微信 / QQ 表情 |
| `out/512/` | 512×512 RGBA PNG | 群聊、帖子、常规使用 |
| `out/1024/` | 1024×1024 RGBA PNG | 母版 / 二次排版 |

Flova 免费档提供的无水印预览上限为 600px；1024 母版由 600px 干净图高质量放大。240 / 512 为实际表情尺寸。

## 目录结构

```text
docs/            预览与验收图（含 contact-sheet.png）
out/             成品：240 / 512 / 1024
raw/             Flova 600px 绿幕原图 + Q 版基准图
refs/            参考图预览与来源链接（完整原图不入库）
scripts/         build_stickers.py
prompts.json     完整提示词、模型参数、resource ID
captions.json    文件 / 台词 / Flova resource ID 清单
resources.json   文件名 -> resource ID
flova-links.txt  临时签名链接（约 30 天过期）
```

## 重新构建成品

依赖 Pillow 与 numpy：

```bash
python3 -m pip install pillow numpy
python3 scripts/build_stickers.py
```

脚本读取 `raw/*.png`，完成绿幕抠图、透明边缘处理、中文配字，输出到 `out/`，并重新生成 `docs/contact-sheet.png` 与 `docs/alpha-check-dark.png`。中文字体优先使用 `msyhbd.ttc`（微软雅黑 Bold），备选 `NotoSansCJK-Bold.ttc`。

## 复现生成

- 模型：`image_gpt_2_6_sunburst`（GPT Image 2.6 Sunburst）
- 能力：`ImageToImage`
- 参数：`{"resolution":"1K","aspect_ratio":"1:1"}`
- 参考输入：Q 版基准图 `resource_id` + 原设全身立绘 + 4K 执扇图
- Q 版基准图 `resource_id`：`60229b1a32d347f9894edb9fac977adc`
- 完整逐张提示词、负面提示词、client_request_id、resource_id 见 `prompts.json`

参考图上传后会得到临时 `file_ref`，会过期；复现时需重新上传。原图来源与授权见 `refs/SOURCES.md`。

03、05、11 首次生成遇到平台超时，使用 `-r2` 请求 ID 重试成功；对应记录已写入 `prompts.json`。

## 说明

- 04 的原图自带省略号，因此台词改为“无语”，避免与配字重复。
- 04 由模型直接输出透明背景；其余 11 张使用纯绿幕生成后本地抠图。
- `flova-links.txt` 中的签名链接约 30 天后过期；长期使用请依赖 `resource_id` 或重新生成。

## 许可与署名

- **代码 / 脚本**：MIT，见 `LICENSE`。
- **角色与表情图**：非官方粉丝二创，仅限个人非商业使用；角色形象 © ZipZipPipe（胖次狐）。参考设定来自 `lmy414/ai-chan-sheets`，CC BY-NC-SA 4.0。详见 `NOTICE.md` 与 `refs/SOURCES.md`。
- 如原作者要求下架，请通过 Issue 联系，仓库会及时处理。