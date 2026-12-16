#!/usr/bin/env python3
"""モノの記録から items.json を書き出す。パーソナルデータベースの三大分類のひとつ。

持ってるもの（rows）・お気に入りのもの（picks）・欲しいもの（wants）の三レーン。
事実と評価を分けてあるのがこの形の肝で、持ってることは rows に一度だけ書き、
気に入っている理由は picks に別で持つ。picks に載せた分だけ picks.html に出る。

★このファイルは公開リポジトリに入り、誰でも全文を読める。非公開という状態は
持たない方針なので、公開していいものだけを書く。見せたくないものはここに書かない。
買った値段や型番の細かいところも、書く必要がなければ書かない。
ときめかなくなったら消す。

データは data.json にあり、このファイルは読んで確かめて items.json を書くだけ。
直し方は三通り。Mac の管理パネル（http://localhost:8787/db/favorites/）から直すか、
data.json を手で直して python3 build_items.py を走らせるか、GitHub の編集画面で
data.json を直してコミットするか（.github/workflows/build.yml が代わりにビルドする）。
どの場合も、手元で続きを直すときは先に git pull しておく（向こうのコミットが増えているため）。

data.json のキー:
- rows    持ってるもの。{slug, title, year, note, url, source, memo}。空の欄は書かない。
          year は使い始めた年。note は「それが何か」の説明で、気に入っている理由は picks に書く。
          memo は、お気に入りの印の無い行のメモ（ページには出ない）。
- picks   お気に入りのもの。{slug: メモ}。ここに載せた分だけ picks.html に出る。メモは空でもよい。
- wants   欲しいもの。{slug, title, note, memo, use, sub, state, url, source}。
          use は uses の領域名から。state に「いま」と書くと want.html の先頭の節に入る。
- others  どのチェックも付いていないもの。wants と同じ欄に year を足したもの。ページには出ない。
- uses    領域と細目。[{name, en, icon, ref, subs: [{name, slugs}]}]。同じ slug は一つの細目にだけ。
          細目が一つも無い領域は、まだ何も無いもの。
          icon は各HTMLに埋め込んである線画の名前。ref は無ければ空。
- out     領域に入れない slug。
- left    領域に出していないものについての一行。

写真は images/<slug>.jpg に置く（images/README.md と add_images.py）。slug が鍵なので、
一度決めた slug は変えない。リンクは公式の商品ページで、実際に開いて確かめたものだけ書く。
"""

import hashlib
import json
import re
from pathlib import Path

NOTE = ("モノ（持ってるもの・お気に入りのもの・欲しいもの）。"
        "build_items.py が書き出す。直すのはあちら。")

ROW_KEYS = ["slug", "title", "year", "note", "url", "source"]
WANT_KEYS = ["slug", "title", "note", "memo", "use", "sub", "state", "url", "source"]
# rows だけが持てる欄。お気に入りの印を付けていないときのメモの置き場（ページには出ない）。
ROW_EXTRA = ["memo"]
# どのチェックも付いていないもの。データには残すが、ページには出さない。
OTHER_KEYS = ["slug", "title", "year", "note", "memo", "use", "sub", "state", "url", "source"]
DATA_KEYS = ["rows", "picks", "wants", "others", "uses", "out", "left"]

ASSETS = ["style.css", "app.js"]
PAGES = ["index.html", "picks.html", "want.html"]
SLUG = re.compile(r"^[a-z0-9-]+$")
YEAR = re.compile(r"^[12][0-9]{3}$")
# app.js が領域の外のものと「いま」の節に使うアイコン。どのページにも要る。
ALWAYS = ["star", "sparkle"]


class DataError(Exception):
    """直せば通る形の間違い。コマンドでは SystemExit に、パネルでは画面の言葉になる。"""


def fail(msg):
    raise DataError(msg)


def table(data, key, cols, allowed=()):
    """data[key] の各件を、cols の順に全部の欄をそろえた辞書にする。知らない欄は止める。

    allowed は書いてあってもよいが items.json には出さない欄。
    """
    out = []
    for n, r in enumerate(data[key], 1):
        if not isinstance(r, dict):
            fail(f"{key} の{n}件目が {{…}} の形になっていない")
        extra = sorted(set(r) - set(cols) - set(allowed))
        if extra:
            fail(f"{key} の{n}件目に知らない欄がある: {extra}")
        out.append({c: str(r.get(c, "")).strip() for c in cols})
    return out


def load(here):
    data = json.loads((here / "data.json").read_text(encoding="utf-8"))
    data.setdefault("others", [])  # 2026-12-16 に足したキー。無い data.json も読めるように。
    for k in DATA_KEYS:
        if k not in data:
            fail(f"data.json に {k} が無い")
    return data


def dump_data(data):
    """1項目1行で書く。GitHub の差分が 1件 = 1行になるように。"""
    j = lambda v: json.dumps(v, ensure_ascii=False)
    parts = []
    for k in DATA_KEYS:
        v = data[k]
        if isinstance(v, list) and v:
            body = ",\n".join("    " + j(x) for x in v)
            parts.append(f"  {j(k)}: [\n{body}\n  ]")
        elif isinstance(v, dict) and v:
            body = ",\n".join(f"    {j(a)}: {j(b)}" for a, b in v.items())
            parts.append(f"  {j(k)}: {{\n{body}\n  }}")
        else:
            parts.append(f"  {j(k)}: {j(v)}")
    return "{\n" + ",\n".join(parts) + "\n}\n"


def check_common(it, where):
    """slug・年・リンクの書き方を確かめる。どれも直せば通る形の間違い。"""
    if not SLUG.match(it["slug"]):
        raise DataError(f"{where} の slug は英小文字・数字・ハイフンだけ: {it['slug']}")
    if it.get("year") and not YEAR.match(it["year"]):
        raise DataError(f"{where} の年は4桁: {it['slug']} の {it['year']}")
    if it.get("url") and not it["url"].startswith(("http://", "https://")):
        raise DataError(f"{where} のリンクは http/https だけ: {it['slug']}")
    if it.get("source") and not it["source"].startswith(("./", "../")):
        raise DataError(f"{where} の元になった記録は相対パスで: {it['slug']} の {it['source']}")


def check_icons(here, names):
    """使うアイコンが三枚ぜんぶに埋まっているか確かめる。

    優待で一度やられている。want.html にアイコンを三つしか持たせないまま銘柄を足して、
    カードの丸が空のまま公開された。線画は各HTMLに埋め込む作りなので、
    一枚だけ足し忘れても他の二枚では正しく出てしまい、見落としやすい。
    """
    for page in PAGES:
        have = set(re.findall(r'<symbol id="ic-([a-z0-9-]+)"', (here / page).read_text(encoding="utf-8")))
        missing = sorted(set(names) - have)
        if missing:
            raise DataError(f"{page} にアイコンが埋まっていない: {missing}")


def stamp_assets(here):
    """style.css と app.js の URL に中身のハッシュを付ける。

    一度来た人のブラウザには前の app.js が残っている。ページとデータだけ新しくなると
    古いコードが新しい形の items.json を読むことになり、節がまるごと出なくなる。
    中身が変わればURLも変わるようにして、取り違えが起きないようにする。
    """
    tag = hashlib.sha256(b"".join((here / f).read_bytes() for f in ASSETS)).hexdigest()[:8]
    touched = []
    for page in here.glob("*.html"):
        t = u = page.read_text(encoding="utf-8")
        for f in ASSETS:
            u = re.sub(rf'({re.escape(f)})(\?v=[0-9a-f]+)?"', rf'\1?v={tag}"', u)
        if u != t:
            page.write_text(u, encoding="utf-8")
            touched.append(page.name)
    return f"共通ファイルの版を {tag} にした" + (f"（{'・'.join(touched)}）" if touched else "（変更なし）")

def build_payload(data, here):
    """items.json の中身を作る。書き込みはしない。不正なら DataError。"""
    items = table(data, "rows", ROW_KEYS, ROW_EXTRA)
    wants = table(data, "wants", WANT_KEYS)
    others = table(data, "others", OTHER_KEYS)

    for it in items:
        check_common(it, "ROWS")
    for w in wants:
        check_common(w, "WANTS")
    for o in others:
        check_common(o, "OTHERS")

    slugs = [i["slug"] for i in items] + [w["slug"] for w in wants] + [o["slug"] for o in others]
    dup = sorted({s for s in slugs if slugs.count(s) > 1})
    if dup:
        fail(f"slug が重なっている: {dup}")

    by_slug = {i["slug"]: i for i in items}
    picks = data["picks"]
    unknown = sorted(set(picks) - set(by_slug))
    if unknown:
        fail(f"PICKS に ROWS に無い slug がある: {unknown}")
    # お気に入りの印。理由（メモ）は空でもよい。印があれば picks.html に出る。
    for slug, memo in picks.items():
        if str(memo).strip():
            by_slug[slug]["memo"] = str(memo).strip()
        by_slug[slug]["again"] = True

    # 領域と細目。
    uses, seen = [], []
    for u in data["uses"]:
        if not u.get("name"):
            fail("名前の無い領域がある")
        uses.append({"name": u["name"], "en": u.get("en", ""), "icon": u.get("icon", ""),
                     "ref": u.get("ref", ""), "subs": [], "n": 0})
        for s in u.get("subs", []):
            codes = [c.strip() for c in s.get("slugs", []) if c.strip()]
            uses[-1]["subs"].append(s["name"])
            uses[-1]["n"] += len(codes)
            seen += codes
            for c in codes:
                if c in by_slug:
                    by_slug[c]["use"], by_slug[c]["sub"] = u["name"], s["name"]

    dup = sorted({c for c in seen if seen.count(c) > 1})
    if dup:
        fail(f"USES で二つの細目に置かれた slug がある: {dup}")

    ghost = sorted(c for c in seen if c not in by_slug)
    if ghost:
        fail(f"USES に ROWS に無い slug がある: {ghost}")

    out_slugs = [c.strip() for c in data["out"] if c.strip()]
    stray = sorted(c for c in out_slugs if c not in by_slug)
    if stray:
        fail(f"OUT に ROWS に無い slug がある: {stray}")

    # 行を足したときの入れ忘れを防ぐ。どこかの領域に置くか、出さないと決めるか。
    nowhere = sorted(c for c in by_slug if c not in seen and c not in out_slugs)
    if nowhere:
        fail(f"USES にも OUT にも無い slug がある: {nowhere}")

    names = {u["name"] for u in uses}
    bad = sorted({w["use"] for w in wants + others if w["use"] and w["use"] not in names})
    if bad:
        fail(f"WANTS の領域が領域名に無い: {bad}")
    bad = sorted({w["state"] for w in wants + others if w["state"] not in ("", "いま")})
    if bad:
        fail(f"WANTS の状態は空か「いま」だけ: {bad}")

    check_icons(here, [u["icon"] for u in uses] + ALWAYS)

    # 写真は images/<slug>.jpg に置いてあれば拾う。items.json は生成物なので、
    # 写真があるかどうかはファイルの側で決める（誰も items.json に書き戻さない）。
    for it in items + wants:
        if (here / "images" / (it["slug"] + ".jpg")).exists():
            it["img"] = f"images/{it['slug']}.jpg"

    return {
        "note": NOTE,
        "items": [{k: v for k, v in i.items() if v} for i in items],
        "wants": [{k: v for k, v in w.items() if v} for w in wants],
        "uses": uses,
        "left": data["left"],
    }


def validate(data, here):
    """パネルが保存の前に呼ぶ。空なら通った。"""
    try:
        build_payload(data, here)
    except DataError as e:
        return [str(e)]
    except (KeyError, TypeError, ValueError, AttributeError) as e:
        return [f"data.json の形が違う: {e!r}"]
    return []


def main():
    here = Path(__file__).resolve().parent
    try:
        data = load(here)
        payload = build_payload(data, here)
    except DataError as e:
        raise SystemExit(str(e))
    (here / "items.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"items.json を書いた（{len(payload['items'])}件・お気に入り{len(data['picks'])}件・"
          f"これから{len(payload['wants'])}件）")
    print(stamp_assets(here))


if __name__ == "__main__":
    main()
