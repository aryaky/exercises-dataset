import json
import re
import sys

sys.path.insert(0, "/Users/lilantao/multica_workspaces_desktop-10.130.92.143-8088/multica-143-cdb1dd36a1cc/mult-27-35b6c451052d/workdir")
from zh_glossary import zh_name

SRC = "index.html"
DST = "zh.html"

CAT = {
    "back": "背部", "cardio": "有氧", "chest": "胸部", "lower arms": "前臂",
    "lower legs": "小腿", "neck": "颈部", "shoulders": "肩部", "upper arms": "上臂",
    "upper legs": "大腿", "waist": "腰部",
}
EQ = {
    "assisted": "助力器械", "band": "弹力带", "barbell": "杠铃", "body weight": "自重",
    "bosu ball": "波苏球", "cable": "绳索滑轮", "dumbbell": "哑铃",
    "elliptical machine": "椭圆机", "ez barbell": "曲杆杠铃", "hammer": "战锤",
    "kettlebell": "壶铃", "leverage machine": "杠杆器械", "medicine ball": "药球",
    "olympic barbell": "奥杆杠铃", "resistance band": "阻力带", "roller": "滚筒",
    "rope": "长绳", "skierg machine": "划雪测功仪", "sled machine": "雪橇机",
    "smith machine": "史密斯机", "stability ball": "健身球", "stationary bike": "固定单车",
    "stepmill machine": "阶梯机", "tire": "轮胎", "trap bar": "六边杠铃",
    "upper body ergometer": "上肢测功仪", "weighted": "负重", "wheel roller": "健腹轮",
}
TGT = {
    "abductors": "髋外展肌", "abs": "腹肌", "adductors": "髋内收肌", "biceps": "肱二头肌",
    "calves": "小腿肌群", "cardiovascular system": "心肺系统", "delts": "三角肌",
    "forearms": "前臂肌群", "glutes": "臀肌", "hamstrings": "腘绳肌", "lats": "背阔肌",
    "levator scapulae": "肩胛提肌", "pectorals": "胸大肌", "quads": "股四头肌",
    "serratus anterior": "前锯肌", "spine": "脊柱肌群", "traps": "斜方肌",
    "triceps": "肱三头肌", "upper back": "上背部",
}
MUS = {
    "abdominals": "腹部肌群", "ankle stabilizers": "踝关节稳定肌", "ankles": "踝关节",
    "back": "背部肌群", "brachialis": "肱肌", "biceps": "肱二头肌", "calves": "小腿肌群", "chest": "胸部肌群",
    "core": "核心肌群", "deltoids": "三角肌", "feet": "足部", "forearms": "前臂肌群",
    "glutes": "臀部肌群", "grip muscles": "握力肌群", "groin": "腹股沟",
    "hamstrings": "腘绳肌", "hands": "手部", "hip flexors": "髋屈肌",
    "inner thighs": "大腿内侧", "latissimus dorsi": "背阔肌", "lats": "背阔肌",
    "lower abs": "下腹部", "lower back": "下背部", "obliques": "腹斜肌",
    "quadriceps": "股四头肌", "rear deltoids": "三角肌后束", "rhomboids": "菱形肌",
    "rotator cuff": "肩袖肌群", "shins": "胫骨前侧", "shoulders": "肩部肌群",
    "soleus": "比目鱼肌", "sternocleidomastoid": "胸锁乳突肌", "trapezius": "斜方肌",
    "traps": "斜方肌", "triceps": "肱三头肌", "upper back": "上背部",
    "upper chest": "上胸部", "wrist extensors": "腕伸肌群", "wrist flexors": "腕屈肌群",
    "wrists": "腕关节",
}

text = open(SRC, encoding="utf-8").read()
lines = text.split("\n")
idx = next(i for i, l in enumerate(lines) if l.lstrip().startswith("const EXERCISES"))
prefix = lines[idx][: lines[idx].index("[")]
assert lines[idx].rstrip().endswith("];")
data = json.loads(lines[idx][lines[idx].index("["):lines[idx].rstrip().rindex(";")])
assert len(data) == 1324, len(data)

missing = set()


def zh_map(table, value):
    if value is None:
        return None
    key = str(value).lower()
    if key not in table:
        missing.add(key)
        return value
    return table[key]


out = []
for ex in data:
    o = {}
    for k, v in ex.items():
        if k == "name":
            o["name"] = zh_name(v)
            o["name_en"] = v
        elif k in ("category", "body_part"):
            o[k] = zh_map(CAT, v)
            o[k + "_en"] = v
        elif k == "equipment":
            o[k] = zh_map(EQ, v)
            o["equipment_en"] = v
        elif k == "target":
            o[k] = zh_map(TGT, v)
            o["target_en"] = v
        elif k == "muscle_group":
            o[k] = zh_map(MUS, v)
            o["muscle_group_en"] = v
        elif k == "secondary_muscles":
            o["secondary_muscles_en"] = v
            o["secondary_muscles"] = [zh_map(MUS, m) for m in (v or [])]
        else:
            o[k] = v
    out.append(o)

assert not missing, sorted(missing)

zh_line = prefix + json.dumps(out, ensure_ascii=False, separators=(",", ":")) + ";"
lines[idx] = zh_line
text = "\n".join(lines)

R = [
    ('<html lang="en">', '<html lang="zh-CN">'),
    ("  <title>Exercise Library</title>", "  <title>健身动作库</title>"),
    ('<div class="sidebar-logo">Exercise<span>DB</span></div>',
     '<div class="sidebar-logo">健身<span>动作库</span></div>'),
    ('title="Database Setup"', 'title="数据库接入"'),
    ("        DB Setup\n", "        数据库接入\n"),
    ('placeholder="Search exercises…"', 'placeholder="搜索动作…（可输入中文或英文）"'),
    ('aria-label="Clear search"', 'aria-label="清空搜索"'),
    ('<div class="filter-summary">Category</div>', '<div class="filter-summary">部位分类</div>'),
    ('<div class="filter-summary">Equipment</div>', '<div class="filter-summary">器械</div>'),
    ('<div class="filter-summary">Target Muscle</div>', '<div class="filter-summary">目标肌群</div>'),
    ('<div class="filter-options" id="target-chips"></div>\n      </div>\n',
     '<div class="filter-options" id="target-chips"></div>\n      </div>\n'
     '      <a href="index.html" style="display:inline-block;margin-top:12px;font-size:12px;'
     'color:var(--text-secondary);text-decoration:none;border-bottom:1px solid var(--border)">English 原版页面 →</a>\n'),
    ("moreBtn.textContent = `+${rest.length} more`;", "moreBtn.textContent = `+${rest.length} 项`;",),
    ("'<p>🔍</p><p>No exercises found</p>'", "'<p>🔍</p><p>没有找到匹配的动作</p>'"),
    ('aria-label="Remove ${val}"', 'aria-label="移除 ${val}"'),
    ("clearAll.textContent = 'Clear all';", "clearAll.textContent = '全部清除';"),
    ("? `${all.toLocaleString()} exercises`", "? `共 ${all.toLocaleString()} 个动作`"),
    (": `${total.toLocaleString()} of ${all.toLocaleString()} exercises`;",
     ": `显示 ${total.toLocaleString()} / ${all.toLocaleString()} 个动作`;"),
    ("{ label: 'Body Part', value: ex.body_part || ex.category },",
     "{ label: '部位', value: ex.body_part || ex.category },"),
    ("{ label: 'Equipment', value: ex.equipment },", "{ label: '器械', value: ex.equipment },"),
    ("{ label: 'Target',    value: ex.target },", "{ label: '目标肌群',    value: ex.target },"),
    ("musclesHeader.textContent = 'Muscles';", "musclesHeader.textContent = '肌群分布';"),
    ("makeMuscleGroup('Primary', primaryMuscles, true)", "makeMuscleGroup('主要发力', primaryMuscles, true)"),
    ("makeMuscleGroup('Secondary', secondaryMuscles, false)", "makeMuscleGroup('协同参与', secondaryMuscles, false)"),
    ("instrLabel.textContent = 'Instructions';", "instrLabel.textContent = '动作说明';"),
    ("aria-label=\"Close\"", "aria-label=\"关闭\"", 2),
    ('<h2 class="db-panel-title" id="db-setup-title">Database Setup</h2>',
     '<h2 class="db-panel-title" id="db-setup-title">数据库接入</h2>'),
    ("<p class=\"db-panel-subtitle\">Import 1,324 exercises into your database in 3 steps.</p>",
     "<p class=\"db-panel-subtitle\">三步把 1,324 个动作导入你自己的数据库。</p>"),
    ('<h3 class="db-step-title">Create Table</h3>', '<h3 class="db-step-title">建表</h3>'),
    ('<p class="db-step-desc">Run this in your database client (SSMS, DBeaver, pgAdmin, etc.):</p>',
     '<p class="db-step-desc">在你的数据库客户端（SSMS、DBeaver、pgAdmin 等）里执行下面这段：</p>'),
    ('<h3 class="db-step-title">Import Data</h3>', '<h3 class="db-step-title">导入数据</h3>'),
    ('<p class="db-step-desc">Generate a <code>.sql</code> file with all 1,324 INSERT statements — runs in any DB client. The file is built entirely in your browser, nothing is uploaded.</p>',
     '<p class="db-step-desc">生成包含全部 1,324 条 INSERT 语句的 <code>.sql</code> 文件，任意数据库客户端都能直接执行。文件完全在浏览器本地生成，不会上传任何数据。</p>'),
    ("            Generate INSERT SQL\n", "            生成 INSERT SQL\n"),
    ('<h3 class="db-step-title">Media Files</h3>', '<h3 class="db-step-title">媒体文件</h3>'),
    ('<p class="db-step-desc">Copy the <code>images/</code> and <code>videos/</code> folders to your web server root (or a CDN). The <code>image</code> and <code>gif_url</code> columns store relative paths — prepend your base URL in your app if needed.</p>',
     '<p class="db-step-desc">把 <code>images/</code> 和 <code>videos/</code> 两个目录复制到你的 Web 服务器根目录（或 CDN）。<code>image</code> 和 <code>gif_url</code> 字段存的是相对路径，需要绝对地址时在你的应用里拼上基础 URL。</p>'),
    ("├── images/   ← 1,324 JPG thumbnails", "├── images/   ← 1,324 张 JPG 缩略图"),
    ("└── videos/   ← 1,324 GIF animations", "└── videos/   ← 1,324 个 GIF 演示"),
    ('btn.textContent = \'Copied!\';', 'btn.textContent = \'已复制\';'),
    ("btn.textContent = 'Copy';", "btn.textContent = '复制';"),
    ("generateStatus.textContent = 'Generating…';", "generateStatus.textContent = '生成中…';"),
    ("`✓ Downloaded exercises_insert_${currentDb}.sql`", "`✓ 已下载 exercises_insert_${currentDb}.sql`"),
    ("generateStatus.textContent = 'Error generating file.';", "generateStatus.textContent = '生成文件失败。';"),
    (">Copy</button>", ">复制</button>"),
    # keep the exported SQL in the original English vocabulary
    ("        escStr(ex.name, db),", "        escStr(ex.name_en, db),"),
    ("        escStr(ex.category, db),", "        escStr(ex.category_en, db),"),
    ("        escStr(ex.body_part, db),", "        escStr(ex.body_part_en, db),"),
    ("        escStr(ex.equipment, db),", "        escStr(ex.equipment_en, db),"),
    ("        escStr(ex.muscle_group, db),", "        escStr(ex.muscle_group_en, db),"),
    ("        escStr(ex.target, db),", "        escStr(ex.target_en, db),"),
    ("const muscles = JSON.stringify(Array.isArray(ex.secondary_muscles) ? ex.secondary_muscles : []);",
     "const muscles = JSON.stringify(Array.isArray(ex.secondary_muscles_en) ? ex.secondary_muscles_en : []);"),
    # search index keeps English so both languages match
    ("ex._idx = `${ex.name} ${ex.category} ${ex.target} ${ex.equipment} ${ex.muscle_group}`.toLowerCase();",
     "ex._idx = `${ex.name} ${ex.name_en} ${ex.category} ${ex.category_en} ${ex.target} ${ex.target_en} "
     "${ex.equipment} ${ex.equipment_en} ${ex.muscle_group} ${ex.muscle_group_en}`.toLowerCase();"),
    ("  function uniqueSorted(arr) {\n    return [...new Set(arr)].sort();\n  }",
     "  function uniqueSorted(arr) {\n    return [...new Set(arr)].sort((a, b) => a.localeCompare(b, 'zh-Hans-CN', { numeric: true }));\n  }"),
    ("const langs = ['en', 'es', 'it', 'tr', 'ru', 'zh', 'hi', 'pl', 'ko', 'fr']",
     "const langs = ['zh', 'en', 'es', 'it', 'tr', 'ru', 'hi', 'pl', 'ko', 'fr']"),
    ("  </style>\n",
     "    /* 中文语言标签较长：允许换行成两排，但每个标签自身不折字 */\n"
     "    .lang-tabs { flex-wrap: wrap; row-gap: 4px; }\n"
     "    .lang-tab { padding: 8px 14px; white-space: nowrap; flex: 0 0 auto; }\n"
     "  </style>\n"),
    ("const LANG_LABELS = { en: 'English', es: 'Español', it: 'Italiano', tr: 'Türkçe', ru: 'Русский', zh: '简体中文', hi: 'हिन्दी', pl: 'Polski', ko: '한국어', fr: 'Français' };",
     "const LANG_LABELS = { en: '英语', es: '西班牙语', it: '意大利语', tr: '土耳其语', ru: '俄语', zh: '简体中文', hi: '印地语', pl: '波兰语', ko: '韩语', fr: '法语' };"),
]

for item in R:
    old, new = item[0], item[1]
    expect = item[2] if len(item) > 2 else 1
    n = text.count(old)
    assert n == expect, (expect, n, old[:70])
    text = text.replace(old, new)

open(DST, "w", encoding="utf-8").write(text)
print("wrote", DST, len(text), "bytes")

leftovers = sorted(set(re.findall(r">([A-Za-z][A-Za-z0-9 ,.&'’/()\-]{2,60})<", text)))
leftovers = [s for s in leftovers if not s.strip().isdigit() and "var(" not in s]
print("text nodes still ASCII:", len(leftovers))
for s in leftovers[:60]:
    print("  ", s)
