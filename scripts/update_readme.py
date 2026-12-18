#!/usr/bin/env python3
"""日付（JST）に合うテーマを選び、template.md から README.md を生成する。

使い方:
  python3 scripts/update_readme.py                   # 今日の日付で生成
  python3 scripts/update_readme.py --date 2026-12-24 # 日付を指定して確認
  python3 scripts/update_readme.py --theme christmas # テーマを強制
"""
import argparse
import datetime as dt
import json
import pathlib
import urllib.parse
from zoneinfo import ZoneInfo

ROOT = pathlib.Path(__file__).resolve().parent.parent
THEMES_DIR = ROOT / "themes"

def load_themes():
    return {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in THEMES_DIR.glob("*.json")}


def in_period(md: str, start: str, end: str) -> bool:
    """MM-DD 形式で比較。12-26〜01-07 のような年またぎにも対応。"""
    if start <= end:
        return start <= md <= end
    return md >= start or md <= end


def pick_theme(themes, today: dt.date):
    md = today.strftime("%m-%d")
    for name, t in sorted(themes.items()):
        period = t.get("period")
        if period and in_period(md, period["start"], period["end"]):
            return name
    return "base"


CAPSULE = "https://capsule-render.vercel.app/api?type=waving"
# テンプレートに直接は埋め込まず、スクリプトで組み立てるキー
BUILD_ONLY_KEYS = {
    "name", "description", "period", "header_image", "footer_image", "divider_image", "countdown",
    "header_gradient", "footer_gradient", "header_title", "header_desc", "header_font",
}


def build_header(theme):
    """自作SVGがあればそれを、なければ capsule-render の波形ヘッダーを使う"""
    if theme.get("header_image"):
        return f'<img width="100%" src="{theme["header_image"]}" alt="header" />'
    q = urllib.parse.quote
    return (
        f'<img width="100%" src="{CAPSULE}&color={theme["header_gradient"]}&height=180&section=header'
        f'&text={q(theme["header_title"], safe="")}&fontColor={theme["header_font"]}&fontSize=48&fontAlignY=38'
        f'&desc={q(theme["header_desc"], safe="")}&descAlignY=58&descSize=18" />'
    )


def build_footer(theme):
    if theme.get("footer_image"):
        return f'<img width="100%" src="{theme["footer_image"]}" alt="footer" />'
    return f'<img width="100%" src="{CAPSULE}&color={theme["footer_gradient"]}&height=100&section=footer" />'


def build_divider(theme):
    if theme.get("divider_image"):
        return f'<img width="100%" src="{theme["divider_image"]}" alt="" />\n\n'
    return ""


def build_countdown(theme, today: dt.date):
    """countdown.to（MM-DD）までの日数を表示。当日は countdown.on を表示"""
    cd = theme.get("countdown")
    if not cd:
        return ""
    month, day = map(int, cd["to"].split("-"))
    target = dt.date(today.year, month, day)
    if target < today:
        target = target.replace(year=today.year + 1)
    days = (target - today).days
    text = cd["on"] if days == 0 else cd["before"].format(days=days)
    return f"\n{text}\n"


def render(template: str, theme: dict, today: dt.date) -> str:
    values = {
        "header": build_header(theme),
        "footer": build_footer(theme),
        "divider": build_divider(theme),
        "countdown": build_countdown(theme, today),
    }
    for key, val in theme.items():
        if key in BUILD_ONLY_KEYS:
            continue
        if key == "typing_lines":
            val = ";".join(urllib.parse.quote_plus(line) for line in val)
        values[key] = val
    out = template
    for key, val in values.items():
        out = out.replace("{{" + key + "}}", val)
    if "{{" in out:
        missing = sorted({s.split("}}")[0] for s in out.split("{{")[1:]})
        raise SystemExit(f"テーマ {theme['name']} に未定義のキーがあります: {missing}")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", help="YYYY-MM-DD（省略時は今日のJST）")
    ap.add_argument("--theme", help="テーマ名を強制（themes/<name>.json）")
    args = ap.parse_args()

    themes = load_themes()
    today = dt.date.fromisoformat(args.date) if args.date else dt.datetime.now(ZoneInfo("Asia/Tokyo")).date()
    name = args.theme or pick_theme(themes, today)
    if name not in themes:
        raise SystemExit(f"テーマが見つかりません: {name}（候補: {', '.join(sorted(themes))}）")

    template = (ROOT / "template.md").read_text(encoding="utf-8")
    (ROOT / "README.md").write_text(render(template, themes[name], today), encoding="utf-8")
    print(f"{today} -> theme: {name}")


if __name__ == "__main__":
    main()
