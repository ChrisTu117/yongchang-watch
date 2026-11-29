# SPDX-License-Identifier: AGPL-3.0-only
"""参赛仓库规范检查（〔C19〕）。

依据两处：
- 《2026 开源游戏开发大赛 · 参赛手册》第三章第一节“Dora SSR 及兼容 Dora 的开源作品”和附录 A、B
  （https://fcn8s4698qmk.feishu.cn/wiki/JqDewSE1oiJfOfk4Uv1c8Fnoncb ，2026-11-29 读）；
- 大赛官网提交页“01 仓库提交 → 评审版本核验”在浏览器里运行的识别规则
  （2026-11-29 读的 _astro/repository-engine.*.js、repository-licenses.*.js、SubmissionPreview.*.js）。
  下面的 detect_project、named_licenses、scoped_license_types、readme_declarations、identify_code_license
  是这些函数的 Python 移植，正则原样照抄。提交页上的结果才是准的；这里用来在推送前发现问题。

检查项：
1. README.md 第一行是大赛横幅；第一个二级标题之前有 Dora SSR 1.10.2、LÖVE2D 11.5、License AGPL-3.0-only、
   Assets CC BY 4.0 四个徽标；依次有“游戏介绍、操作说明、开源协议、第三方素材与组件、AIGC 声明”；没有【】占位符。
2. 提交页会把本仓库识别为“LÖVE2D v11.5 · 已适配 Dora SSR”，入口 init.lua（源码评审，Dora 开源社区奖可勾选的前提）。
3. 提交页读到的代码许可全是 AGPL-3.0，资产许可只有 CC BY 4.0；README 里能找到第三方素材和 AIGC 声明。
4. .dora/repo.json 有中英文标题和简介；.dora/banner.png 是实机画面。
5. LICENSES/CC-BY-4.0.txt 是 CC BY 4.0 全文；LICENSES/ 里的字体许可与 assets/fonts/OFL.txt 逐字节相同。
6. README 里写的第三方素材比例（文件数、按大小）与 assets/ 实际一致。
用法：python3 tools/check_osgj_repo.py
"""
import json
import os
import re
import subprocess
import sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
BANNER = ('<a href="https://2026gamejam.osgame.org/"><img src="https://atompie.osgame.org/api/v1/promotions/9/'
          'revisions/14/image?file_id=2963" alt="2026 开源游戏开发大赛" width="100%" /></a>')
HEADINGS = ["游戏介绍", "操作说明", "开源协议", "第三方素材与组件", "AIGC 声明"]


def read(rel):
    p = os.path.join(ROOT, rel)
    return open(p, encoding="utf-8").read() if os.path.exists(p) else None


def tracked():
    r = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True)
    return r.stdout.split("\n") if r.returncode == 0 else []


# ------------------------------------------------ repository-engine.js：入口与引擎识别
def _strip(code):
    def keep_strings(m):
        return m.group(0) if m.group(0)[:1] in "\"'" else " "
    t = re.sub(r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|--\[(=*)\[[\s\S]*?\]\1\]|/\*[\s\S]*?\*/|(?:--|//)[^\n]*',
               keep_strings, code)
    n = re.sub(r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'', "", t)
    return t, n


DORA_API = r"(?:App|Content|Director|Keyboard|Controller|Sprite|Vec2|Node|Label|Path|Audio|View|PhysicsWorld|GodotNode|LoveNode|TIC80Node)"


def _uses_dora(e, t):
    if re.search(r'^\s*(?:(?:local\s+)?[\w{},\s]+\s*=\s*)?require\s*\(?\s*["\']Dora["\']', e, re.M) \
            or re.search(r'^\s*import\s+(?:(?:[\w*{},\s]+)\s+from\s+)?["\']Dora["\']', e, re.M) \
            or re.search(r"\bDora\s*\.\s*" + DORA_API + r"\b", t) \
            or (re.search(r'\brequire\s*\(?\s*["\']Content["\']', e) and re.search(r'\brequire\s*\(?\s*["\']Path["\']', e)
                and re.search(r"\bContent:insertSearchPath\(.*\bPath:getScriptPath\(", e)):
        return True
    m = re.search(r"\blocal\s+([A-Za-z_]\w*)\s*(?:<const>\s*)?=\s*Dora\b", t)
    return bool(m) and bool(re.search(r"\b" + re.escape(m.group(1)) + r"\s*\.\s*" + DORA_API + r"\b", t))


def _adapters(code):
    t, n = _strip(code)
    if _uses_dora(t, n):
        return [name for name, rx in [("Godot", r"\bGodotNode\b"), ("LÖVE2D", r"\bLoveNode\b"), ("TIC-80", r"\bTIC80Node\b")]
                if re.search(rx, n)]
    return None


def detect_project(files):
    entries = []
    for e in ["init.lua", "init.yue", "init.tl", "init.ts", "init.tsx"]:
        if e in files:
            a = _adapters(read(e) or "")
            if a:
                entries.append((e, a))
    b = {}
    if "main.lua" in files:
        main = read("main.lua") or ""
        conf = read("conf.lua") or ""
        if re.search(r"^\s*(?:function\s+love\.(?:load|update|draw|run)\s*\(|love\.(?:load|update|draw|run)\s*=)", main, re.M):
            v = re.search(r'^\s*\w+\.version\s*=\s*["\'](\d+\.\d+)(?:\.\d+)?["\']', conf, re.M)
            b = {"engine": "LÖVE2D", "version": v.group(1) if v else None, "entry": "main.lua"}
    for e, a in entries:
        if b.get("engine") in a:
            return dict(b, entry=e, doraAdapter=True)
    return b


def dora_compatibility(p):
    if p.get("engine") == "LÖVE2D" and p.get("version") == "11.5":
        return "LÖVE2D v11.5"
    return None


# ------------------------------------------------ repository-licenses.js：许可与声明识别
ASSET_RX = re.compile(
    r"(?:资产|素材)(?:采用|使用|适用|按)|(?:^|[|#\s])(?:资产|素材|assets?)(?:许可|协议| licen[cs]e)?(?=\s*(?:[|：:]|$))"
    r"|\bassets?\s+(?:are|is|licensed|use)\b|(?:原创|自制|自创|本团队的?|本作的?|本项目的?)(?:非代码|游戏|原创|自制)?"
    r"(?:资产|素材|美术|音乐|音效|图像|角色|图案|贴图|关卡(?:编排|设计|布局)?|界面(?:图形|设计)|(?:实机|游戏)截图)"
    r"|\b(?:original|our|team[- ]created|game) (?:non-code )?(?:assets|artwork|art|music|sounds?|graphics)\b", re.I)
THIRD_RX = re.compile(r"第三方|外部(?:素材|资产)|third[- ]party|external assets", re.I)
CODE_RX = re.compile(
    r"代码(?:采用|使用|适用|按)|(?:^|[|#\s])(?:代码|code)(?=\s*(?:[|：:]|$))|\bcode\s+(?:is|licensed|uses)\b"
    r"|(?:(?:项目|程序|本作|游戏|原创|源)代码|代码(?:许可|协议)|\b(?:source code|project code|original code|code licen[cs]e)\b)", re.I)
NAMES_RX = re.compile(
    r"\b(?:MIT|Apache[- ]2\.0|(?:A?GPL|LGPL)-\d\.\d(?:-only|-or-later)?|BSD-[23]-Clause|MPL-2\.0|OFL-1\.1|ISC|Unlicense"
    r"|CC0(?:[- ]1\.0)?|CC[ -]BY(?:[ -](?:NC|ND|SA))*[ -]\d\.\d)\b", re.I)
NEG_RX = re.compile(
    r"未(?:经|获|采用|授权|许可)|(?:不|并非|禁止)(?:适用|采用|使用|按|以|属于|授权|开放)|请(?:在|声明|注明|填写)"
    r"|(?:应当|要求|须采用|须按|须使用|建议采用)|待(?:填|定|确认)|【|例如|示例"
    r"|not (?:licensed|available|released|covered|under)|does not apply|仅供参考|暂不|尚未|并不|all rights reserved|保留所有权利", re.I)


def named_licenses(e):
    def cc(m):
        t = m.group(1)
        t = re.sub(r"[- ]NonCommercial", "-NC", t, flags=re.I)
        t = re.sub(r"[- ]ShareAlike", "-SA", t, flags=re.I)
        t = re.sub(r"[- ]NoDerivatives", "-ND", t, flags=re.I)
        return "CC BY" + t + " " + m.group(2)
    t = re.sub(r"https?://creativecommons\.org/licenses/(by(?:-(?:sa|nc|nd))*)/(\d\.\d)/?", r" CC-\1-\2 ", e, flags=re.I)
    t = re.sub(r"https?://creativecommons\.org/publicdomain/zero/1\.0/?", " CC0-1.0 ", t, flags=re.I)
    t = re.sub(r"Creative Commons Attribution((?:[- ](?:NonCommercial|ShareAlike|NoDerivatives))*) (\d\.\d)", cc, t, flags=re.I)
    out = []
    for m in NAMES_RX.finditer(t):
        s = m.group(0)
        c = re.match(r"^CC[ -](BY(?:[ -](?:NC|ND|SA))*)[ -](\d\.\d)$", s, re.I)
        if c:
            v = "CC " + c.group(1).replace(" ", "-").upper() + " " + c.group(2)
        elif re.match(r"^CC0", s, re.I):
            v = "CC0 1.0"
        elif re.match(r"^apache", s, re.I):
            v = "Apache-2.0"
        elif re.match(r"^bsd-", s, re.I):
            v = s.upper().replace("CLAUSE", "Clause")
        elif re.match(r"^unlicense$", s, re.I):
            v = "Unlicense"
        else:
            v = s.upper().replace("-ONLY", "-only").replace("-OR-LATER", "-or-later")
        if v not in out:
            out.append(v)
    return out


def scoped_license_types(e, scope=ASSET_RX):
    found, stack, fence = [], [], ""
    for line in re.split(r"\r?\n", re.sub(r"<!--[\s\S]*?(?:-->|$)", "", e)):
        m = re.match(r"^ {0,3}(`{3,}|~{3,})", line)
        if m:
            if fence:
                if m.group(1).startswith(fence):
                    fence = ""
            else:
                fence = m.group(1)
            continue
        if fence or re.match(r"^(?: {4}|\t|\s*>)", line):
            continue
        s = re.sub(r"\[!\[[^\]]*\]\([^)]*\)\]\([^)]*\)|!\[[^\]]*\]\([^)]*\)|<[^>]*>", "", line).strip()
        h = re.match(r"^(#{1,6})\s+(.+)", s)
        if h:
            while stack and stack[-1][0] >= len(h.group(1)):
                stack.pop()
            stack.append((len(h.group(1)), h.group(2)))
        if any(THIRD_RX.search(t) or re.search(r"示例|examples?", t, re.I) for _, t in stack):
            continue
        d = s.split("|") if s.startswith("|") else []
        table = len(d) >= 4
        parts = [d[1]] if table else re.split(
            r"[。；;]|[,，]\s*(?=(?:原创|团队|资产|代码|程序|(?:our )?assets?|code))|\.\s+(?=[A-Z])", s)
        for p in parts:
            i = re.sub(r"除第三方(?:素材|资产|内容)[以之]?外|except (?:for )?third[- ]party (?:assets|materials)", "", p, flags=re.I)
            if not (THIRD_RX.search(i) or NEG_RX.search(i)) and (scope.search(i) or any(scope.search(t) for _, t in stack)):
                val = d[2] if table else i
                if table and (NEG_RX.search(val) or THIRD_RX.search(val)):
                    continue
                names = named_licenses(val)
                for n in names:
                    if n not in found:
                        found.append(n)
                if not names and table and val.strip() and re.search(r"协议|许可证|licen[cs]e", val, re.I) \
                        and not re.search(r"待填|【|示例", val) and val.strip() not in found:
                    found.append(val.strip())
    return found


def identify_code_license(e):
    t = scoped_license_types(e, CODE_RX)
    if t:
        return " / ".join(t)
    m = re.search(r"^\s*SPDX-License-Identifier:\s*([^\r\n]+)\s*$", e, re.I | re.M)
    if m:
        return m.group(1).strip()
    if re.match(r"^\s*GNU AFFERO GENERAL PUBLIC LICENSE\s+Version 3\b", e, re.I):
        return "AGPL-3.0"
    if re.search(r"^\s*(?:The )?MIT License\b", e, re.I | re.M) or re.search(r"Permission is hereby granted, free of charge", e, re.I):
        return "MIT"
    if re.search(r"SIL OPEN FONT LICENSE Version 1\.1", e, re.I):
        return "OFL-1.1"
    return None


def readme_declarations(text):
    assets_rx = re.compile(r"第三方(?:素材|资产|组件)|third[- ]party (?:assets|materials|components)", re.I)
    ai_rx = re.compile(r"AIGC|(?:生成式\s*AI|\bAI)\s*(?:使用|声明|disclosure|usage|use)", re.I)
    placeholder = re.compile(r"^(?:[-—….\s]+|[（(【\[].*[）)】\]]|(?:请填写|待填写|待补充|待完善|示例|TODO|TBD).*)$", re.I)
    sep = re.compile(r"^\s*\|?\s*:?-{3,}:?\s*\|")
    found = {"assets": False, "ai": False}
    lines = re.split(r"\r?\n", re.sub(r"<!--[\s\S]*?(?:-->|$)", "", text))
    stack, fence = [], ""
    for idx, c in enumerate(lines):
        l = c.strip()
        m = re.match(r"^(`{3,}|~{3,})", l)
        if m:
            if fence:
                if l == m.group(1) and m.group(1).startswith(fence):
                    fence = ""
            else:
                fence = m.group(1)
            continue
        if fence or not l:
            continue
        h = re.match(r"^(#{1,6})\s+(.+)", l)
        if h:
            depth = len(h.group(1))
            while stack and stack[-1][0] >= depth:
                stack.pop()
            a = bool(assets_rx.search(h.group(2)))
            if a != bool(ai_rx.search(h.group(2))):
                stack.append((depth, "assets" if a else "ai"))
            continue
        topic = stack[-1][1] if stack else None
        if topic and not found[topic]:
            if "|" in l:
                nxt = lines[idx + 1] if idx + 1 < len(lines) else ""
                if sep.search(l) or sep.search(nxt):
                    continue
                cells = [x.strip() for x in re.sub(r"^\||\|$", "", l).split("|")]
                if len(cells) >= 2 and all(x and not placeholder.search(x) for x in cells):
                    found[topic] = True
            elif not placeholder.search(l) and re.search(r"[^\W_]", l):
                found[topic] = True
    return found


LICENSE_FILE_RX = re.compile(r"^(?:licen[cs]e|copying)(?:[.-](?:assets?|art|media|code))?(?:\.(?:md|txt|rst))?$", re.I)


# ------------------------------------------------ 检查
def main():
    problems, notes = [], []
    files = set(f for f in tracked() if f)
    readme = read("README.md") or ""
    lines = readme.split("\n")

    # 1. README 结构
    if not lines or lines[0].strip() != BANNER:
        problems.append("README 第一行不是大赛横幅（参赛手册第三章：固定赛事横幅，禁止移除或修改）")
    head = re.split(r"^ {0,3}(?:#{2,6}\s|~~~|```)", readme, maxsplit=1, flags=re.M)[0]
    badges = re.findall(r"!\[([^\]\n]+)\]\((https://img\.shields\.io/badge/[^\s)]+)\)", head)
    labels = [b[0] for b in badges]
    for need in ["Dora SSR 1.10.2", "LÖVE2D 11.5"]:
        if need not in labels:
            problems.append(f"README 开头缺引擎徽标「{need}」")
    if not any("AGPL--3.0--only" in u for _, u in badges):
        problems.append("README 开头缺代码许可徽标 License: AGPL-3.0-only")
    if not any("CC%20BY%204.0" in u for _, u in badges):
        problems.append("README 开头缺资产许可徽标 Assets: CC BY 4.0")
    pos = []
    for h in HEADINGS:
        m = re.search(r"^## " + re.escape(h) + r"\s*$", readme, re.M)
        pos.append(m.start() if m else -1)
        if not m:
            problems.append(f"README 缺“## {h}”")
    if all(p >= 0 for p in pos) and pos != sorted(pos):
        problems.append("README 的五个必需部分顺序不对：" + "、".join(HEADINGS))
    if "【" in readme or "】" in readme:
        problems.append("README 里有【】占位符")

    # 2. 提交页的引擎识别
    proj = detect_project(files)
    compat = dora_compatibility(proj)
    if not (proj.get("doraAdapter") and proj.get("entry") == "init.lua" and compat):
        problems.append(f"提交页不会识别为“LÖVE2D 已适配 Dora SSR”（识别结果 {proj}）")
    else:
        notes.append(f"提交页识别：{compat} · 已适配 Dora SSR，入口 {proj['entry']}（源码评审）")

    # 3. 许可与声明
    lic_files = sorted(f for f in files if LICENSE_FILE_RX.match(f))
    code_types, asset_types = [], []
    for f in lic_files:
        text = read(f) or ""
        if re.search(r"[.-](?:assets?|art|media)(?:[.]|$)", f, re.I):
            t = scoped_license_types(text)
            if not t:
                cl = identify_code_license(text)
                t = [cl] if cl else named_licenses(text) or ["?"]
            asset_types += t
        else:
            code_types.append(identify_code_license(text) or "?")
    asset_types = list(dict.fromkeys(scoped_license_types(readme) + asset_types))
    if not code_types or not all(re.match(r"^AGPL-3\.0(?:-only|-or-later)?$", t, re.I) for t in code_types):
        problems.append(f"提交页读到的代码许可不全是 AGPL-3.0：{code_types}（根目录许可文件 {lic_files}）")
    if asset_types != ["CC BY 4.0"]:
        problems.append(f"提交页读到的资产许可应只有 CC BY 4.0，实际 {asset_types}")
    decl = readme_declarations(readme)
    if not (decl["assets"] and decl["ai"]):
        problems.append(f"提交页找不到 README 里的声明：{decl}")
    notes.append(f"根目录许可文件 {lic_files}；代码许可 {code_types}；资产许可 {asset_types}；声明 {decl}")

    # 4. .dora/
    try:
        info = json.loads(read(".dora/repo.json") or "")
        for k in ["title", "description"]:
            for lang in ["zh", "en"]:
                v = (info.get(k) or {}).get(lang, "")
                if not v.strip() or re.search(r"【|】|TODO|待填", v):
                    problems.append(f".dora/repo.json 的 {k}.{lang} 为空或是占位")
    except ValueError:
        problems.append(".dora/repo.json 不存在或不是合法 JSON")
    if ".dora/repo.json" not in files:
        problems.append(".dora/repo.json 没有加入 git")
    banner = os.path.join(ROOT, ".dora", "banner.png")
    if ".dora/banner.png" not in files or not os.path.exists(banner):
        problems.append("缺 .dora/banner.png（实机封面）")
    else:
        with open(banner, "rb") as f:
            head8 = f.read(24)
        if head8[:8] != b"\x89PNG\r\n\x1a\n":
            problems.append(".dora/banner.png 不是 PNG")
        else:
            w, h = int.from_bytes(head8[16:20], "big"), int.from_bytes(head8[20:24], "big")
            notes.append(f".dora/banner.png {w}×{h}")

    # 5. LICENSES/
    cc = read("LICENSES/CC-BY-4.0.txt") or ""
    if "Attribution 4.0 International" not in cc or "LICENSES/CC-BY-4.0.txt" not in files:
        problems.append("LICENSES/CC-BY-4.0.txt 不是 CC BY 4.0 全文或没有加入 git")
    ofl = sorted(f for f in files if re.match(r"^LICENSES/OFL-1\.1-.*\.txt$", f))
    if not ofl:
        problems.append("LICENSES/ 里没有字体的 OFL 1.1 许可证")
    for f in ofl:
        if read(f) != read("assets/fonts/OFL.txt"):
            problems.append(f"{f} 与 assets/fonts/OFL.txt 不一致")
    if not (read("LICENSE") or "").lstrip().startswith("GNU AFFERO GENERAL PUBLIC LICENSE"):
        problems.append("根目录 LICENSE 不是英文原版 AGPL-3.0")

    # 6. 第三方素材比例
    assets = []
    for d, _, fs in os.walk(os.path.join(ROOT, "assets")):
        for f in fs:
            if not f.upper().startswith(("OFL", "LICENSE")):
                p = os.path.join(d, f)
                assets.append((os.path.relpath(p, ROOT), os.path.getsize(p)))
    third = [a for a in assets if a[0].startswith("assets/fonts/")]
    n, k = len(assets), len(third)
    by_count = round(100 * k / n)
    by_size = round(100 * sum(s for _, s in third) / sum(s for _, s in assets))
    want = f"共 {n} 个，第三方 {k} 个（字体），按文件数占 {by_count}%，按大小占 {by_size}%"
    if want not in readme:
        problems.append(f"README 里的第三方素材比例和实际不符，应为“{want}”")
    notes.append("第三方素材比例：" + want)

    for x in notes:
        print("  " + x)
    for p in problems:
        print("FAIL " + p)
    print("OSGJ REPO PASS" if not problems else "OSGJ REPO FAIL")
    return 0 if not problems else 1


if __name__ == "__main__":
    sys.exit(main())
