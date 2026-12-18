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

# URLの中に埋め込むのでエンコードが必要なキー
URL_TEXT_KEYS = {"header_title", "header_desc"}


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


def render(template: str, theme: dict) -> str:
    values = {}
    for key, val in theme.items():
        if key in ("name", "description", "period"):
            continue
        if key == "typing_lines":
            val = ";".join(urllib.parse.quote_plus(line) for line in val)
        elif key in URL_TEXT_KEYS:
            val = urllib.parse.quote(val, safe="")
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
    (ROOT / "README.md").write_text(render(template, themes[name]), encoding="utf-8")
    print(f"{today} -> theme: {name}")


if __name__ == "__main__":
    main()
