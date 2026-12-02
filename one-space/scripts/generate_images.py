#!/usr/bin/env python3
"""Batch Gemini image generator for 《萬界風月樓》 extracted prompt files.

Supports token-saving defaults (gemini-3.1-flash-image, 1K, IMAGE-only output,
system_instruction style offloading, breakpoint resume, dry-run estimation),
single-turn synchronous generation, and Gemini Batch API (50% cost discount).
"""

from __future__ import annotations

import argparse
import base64
import glob
import json
import os
import re
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
PROMPTS_DIR = REPO_ROOT / "images" / "prompts"
DEFAULT_OUT_BASE = REPO_ROOT / "images" / "chapters"
BATCH_STATE_DIR = PROMPTS_DIR / ".batches"

OUTPUT_TOKENS_BY_SIZE = {
    "512": 747,
    "512px": 747,
    "1K": 1120,
    "2K": 1680,
    "4K": 2520,
}

MIME_TO_EXT = {
    "image/png": ".png",
    "image/jpeg": ".jpg",
    "image/jpg": ".jpg",
    "image/webp": ".webp",
}

BASE_STYLE_INSTRUCTION = (
    "You are an illustrator for the Chinese Xianxia novel Myriad Realms Pavilion. "
    "Render clean borderless artwork without embedded text or watermarks."
)

# Concise character anchors injected only when --include-char-anchors is enabled.
CHAR_ANCHORS = {
    "顧淵": "Gu Yuan: tall handsome young scholar-cultivator, black hair in plain wooden or white-jade hairpin, flowing moon-white Hanfu, calm deep starry eyes",
    "靈素": "Ling Su: translucent snow-fair spirit maiden, waist-length black hair, flowing aqua-white feather-silk dress, faint silvery stardust glow",
    "柳清虛": "Liu Qingxu: cold-elegant fairy sect-master, black hair in green-jade hairpin, moon-white cloud-patterned Daoist Hanfu, emerald-blue lotus sword Qiushui",
    "沈玄清": "Shen Xuanqing: regal mature immortal beauty, flowing black hair, moon-white Taiji cloud-patterned wide-sleeved Daoist robes, barefoot on white jade",
    "慕容玥": "Murong Yue: alluring noble merchant beauty, golden-jade swaying hairpins, dark-crimson and deep-purple gold-embroidered silk gown",
    "貂蟬": "Diao Chan: serene young adult classical beauty, unadorned pure white Hanfu robes, plain wooden or white-jade hairpin, white autumn chrysanthemums",
    "王允": "Wang Yun: lean white-bearded scholar-elder in plain grey-indigo robes",
    "董卓": "Dong Zhuo: towering burly heavily armored or dark-gold robed warlord shrouded in dark crimson-black demonic qi",
    "呂布": "Lv Bu: towering fierce young warrior general in dark iron armor or obsidian brocade, crimson cloak, Fangtian Huaji halberd",
}

TERMINAL_BATCH_STATES = {
    "JOB_STATE_SUCCEEDED",
    "JOB_STATE_FAILED",
    "JOB_STATE_CANCELLED",
    "JOB_STATE_EXPIRED",
}


def parse_chap_spec(spec: str | None) -> set[int] | None:
    """Parse chapter selectors like '1', '1-5', or '1,3,5-7'."""
    if not spec:
        return None
    selected: set[int] = set()
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            lo_s, hi_s = part.split("-", 1)
            lo, hi = int(lo_s), int(hi_s)
            if lo > hi:
                lo, hi = hi, lo
            selected.update(range(lo, hi + 1))
        else:
            selected.add(int(part))
    return selected


def existing_image_path(out_dir: Path, item_id: str) -> Path | None:
    """Return existing generated image path for item_id across supported extensions."""
    matches = sorted(glob.glob(str(out_dir / f"{item_id}.*")))
    for m in matches:
        p = Path(m)
        if p.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"} and p.stat().st_size > 0:
            return p
    return None


def resolve_prompts_path(args: argparse.Namespace) -> Path:
    if args.prompts:
        return Path(args.prompts).expanduser().resolve()
    if args.vol is not None:
        return PROMPTS_DIR / f"vol{args.vol:02d}.json"
    raise SystemExit("錯誤：請指定 --vol <卷數> 或 --prompts <JSON 路徑>。")


def resolve_out_dir(args: argparse.Namespace, data: dict[str, Any]) -> Path:
    if args.out_dir:
        return Path(args.out_dir).expanduser().resolve()
    vol = int(data.get("volume", args.vol or 0))
    return DEFAULT_OUT_BASE / f"vol{vol:02d}"


def build_request_texts(
    item: dict[str, Any],
    default_style: str,
    use_system_instruction: bool,
    include_char_anchors: bool,
) -> tuple[str | None, str]:
    """Assemble (system_instruction, user_prompt) with optional style offloading."""
    core_prompt = item["prompt"].strip()
    if not use_system_instruction:
        standalone = f"{core_prompt.rstrip('.')}. {default_style}" if default_style else core_prompt
        return None, standalone

    sys_parts = [BASE_STYLE_INSTRUCTION]
    if default_style:
        sys_parts.append(f"Visual style: {default_style}.")
    if include_char_anchors:
        anchors = [CHAR_ANCHORS[c] for c in item.get("characters", []) if c in CHAR_ANCHORS]
        if anchors:
            sys_parts.append("Character references: " + "; ".join(anchors) + ".")
    return " ".join(sys_parts), core_prompt


def filter_items(
    data: dict[str, Any],
    args: argparse.Namespace,
    out_dir: Path,
) -> tuple[list[dict[str, Any]], int]:
    """Filter prompt items by chapter/id/limit and skip existing files unless --overwrite."""
    chap_filter = parse_chap_spec(args.chap)
    id_filter = {s.strip() for s in args.id.split(",") if s.strip()} if args.id else None

    pending: list[dict[str, Any]] = []
    skipped = 0
    for item in data.get("items", []):
        if chap_filter is not None and int(item["chapter"]) not in chap_filter:
            continue
        if id_filter is not None and item["id"] not in id_filter:
            continue
        if not args.overwrite and existing_image_path(out_dir, item["id"]) is not None:
            skipped += 1
            continue
        pending.append(item)
        if args.limit is not None and len(pending) >= args.limit:
            break
    return pending, skipped


def decode_bytes(raw: Any) -> bytes:
    if isinstance(raw, (bytes, bytearray)):
        return bytes(raw)
    if isinstance(raw, str):
        return base64.b64decode(raw)
    raise TypeError(f"Unsupported inline image payload type: {type(raw)}")


def save_image_bytes(out_dir: Path, item_id: str, data: bytes, mime_type: str | None) -> Path:
    ext = MIME_TO_EXT.get((mime_type or "image/png").lower(), ".png")
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / f"{item_id}{ext}"
    target.write_bytes(data)
    return target


def require_genai():
    try:
        from google import genai
        from google.genai import types
    except ImportError as exc:
        raise SystemExit(
            "找不到 google-genai 套件。請先執行 `pip install google-genai` 並設定 GEMINI_API_KEY。"
        ) from exc
    return genai, types


def confirm_execution(count: int, mode: str, size: str, force_yes: bool) -> None:
    if force_yes or count <= 5:
        return
    est_tokens = count * OUTPUT_TOKENS_BY_SIZE[size]
    discount_note = "（Batch API 享約 5 折計費）" if mode == "batch-submit" else ""
    msg = (
        f"即將以 mode={mode}, size={size} 生成 {count} 張圖片，"
        f"預估圖像輸出約 {est_tokens:,} tokens{discount_note}。確定繼續？[y/N] "
    )
    if not sys.stdin.isatty():
        raise SystemExit(
            f"非互動終端機下待生成 {count} 張（> 5），請加上 --yes 確認執行或先使用 --dry-run。"
        )
    ans = input(msg).strip().lower()
    if ans not in {"y", "yes"}:
        raise SystemExit("已取消執行。")


def run_dry_run(
    pending: list[dict[str, Any]],
    skipped: int,
    data: dict[str, Any],
    out_dir: Path,
    args: argparse.Namespace,
) -> None:
    default_style = data.get("default_style", "")
    per_img_out = OUTPUT_TOKENS_BY_SIZE[args.size]
    total_out_tokens = len(pending) * per_img_out
    word_counts = [len(it["prompt"].split()) for it in pending]
    avg_words = (sum(word_counts) / len(word_counts)) if word_counts else 0.0

    print("=== Dry Run 檢查結果 ===")
    print(f"卷別          : {data.get('volume_name', data.get('volume'))}")
    print(f"輸出目錄      : {out_dir}")
    print(f"執行模式      : {args.mode} | 模型: {args.model}")
    print(f"解析度 / 比例 : {args.size} ({per_img_out} output tokens/張) | aspect={args.aspect_ratio}")
    print(f"回傳模態      : {args.modalities.split(',')}")
    print(f"待生成張數    : {len(pending)} 張（已跳過既有圖檔: {skipped} 張）")
    print(f"Prompt 字數   : 平均 {avg_words:.1f} 英文詞/張")
    est_note = "（Batch API 計費約標準價 50%）" if "batch" in args.mode else ""
    print(f"預估圖像輸出  : {total_out_tokens:,} tokens {est_note}")

    if pending:
        sample = pending[0]
        sys_inst, prompt_text = build_request_texts(
            sample,
            default_style=default_style,
            use_system_instruction=not args.no_system_instruction,
            include_char_anchors=args.include_char_anchors,
        )
        ar = sample["aspect_ratio"] if args.aspect_ratio == "auto" else args.aspect_ratio
        print("\n--- 首筆組裝範例 ---")
        print(f"ID            : {sample['id']} ({sample['chapter_file']} #{sample['section_index']} {sample['section_heading']})")
        print(f"Aspect Ratio  : {ar}")
        if sys_inst:
            print(f"System Inst   : {sys_inst}")
        print(f"User Prompt   : {prompt_text}")


def run_sync(
    pending: list[dict[str, Any]],
    data: dict[str, Any],
    out_dir: Path,
    args: argparse.Namespace,
) -> None:
    if not pending:
        print("沒有待生成的圖片（所有符合條件項目皆已存在）。")
        return
    confirm_execution(len(pending), args.mode, args.size, args.yes)
    genai, types = require_genai()
    client = genai.Client()

    default_style = data.get("default_style", "")
    modalities = [m.strip() for m in args.modalities.split(",") if m.strip()]
    succeeded = 0
    failed: list[tuple[str, str]] = []

    for idx, item in enumerate(pending, 1):
        sys_inst, prompt_text = build_request_texts(
            item,
            default_style=default_style,
            use_system_instruction=not args.no_system_instruction,
            include_char_anchors=args.include_char_anchors,
        )
        ar = item["aspect_ratio"] if args.aspect_ratio == "auto" else args.aspect_ratio
        cfg_kwargs: dict[str, Any] = {
            "response_modalities": modalities,
            "image_config": types.ImageConfig(aspect_ratio=ar, image_size=args.size),
        }
        if sys_inst:
            cfg_kwargs["system_instruction"] = sys_inst

        saved_path: Path | None = None
        last_err = ""
        for attempt in range(args.retries + 1):
            try:
                resp = client.models.generate_content(
                    model=args.model,
                    contents=prompt_text,
                    config=types.GenerateContentConfig(**cfg_kwargs),
                )
                for cand in getattr(resp, "candidates", []) or []:
                    content = getattr(cand, "content", None)
                    for part in getattr(content, "parts", []) or []:
                        inline = getattr(part, "inline_data", None)
                        if inline and getattr(inline, "data", None):
                            raw = decode_bytes(inline.data)
                            mime = getattr(inline, "mime_type", "image/png")
                            saved_path = save_image_bytes(out_dir, item["id"], raw, mime)
                            break
                    if saved_path:
                        break
                if saved_path:
                    break
                last_err = "API 回應中未包含圖片資料"
            except Exception as exc:  # noqa: BLE001 - report and retry cleanly
                last_err = str(exc)
            if attempt < args.retries:
                time.sleep(2.0 * (attempt + 1))

        if saved_path:
            succeeded += 1
            print(f"[{idx}/{len(pending)}] {item['id']} -> {saved_path.relative_to(REPO_ROOT)} ({item['section_heading']})")
        else:
            failed.append((item["id"], last_err))
            print(f"[{idx}/{len(pending)}] FAILED {item['id']}: {last_err}", file=sys.stderr)

        if idx < len(pending) and args.delay > 0:
            time.sleep(args.delay)

    print(f"\n完成：成功 {succeeded}/{len(pending)} 張，失敗 {len(failed)} 張。")
    if failed:
        raise SystemExit(1)


def _extract_state_name(batch_job: Any) -> str:
    state = getattr(batch_job, "state", None)
    return getattr(state, "name", None) or str(state)


def _save_batch_responses_from_jsonl(jsonl_text: str, out_dir: Path) -> tuple[int, int]:
    saved = 0
    errors = 0
    for line in jsonl_text.splitlines():
        line = line.strip()
        if not line:
            continue
        row = json.loads(line)
        key = row.get("key") or "unknown"
        if row.get("error") or row.get("status"):
            err_obj = row.get("error") or row.get("status")
            print(f"BATCH ERROR [{key}]: {err_obj}", file=sys.stderr)
            errors += 1
            continue
        resp = row.get("response") or {}
        found = False
        for cand in resp.get("candidates", []):
            parts = (cand.get("content") or {}).get("parts", [])
            for part in parts:
                inline = part.get("inlineData") or part.get("inline_data")
                if inline and inline.get("data"):
                    raw = decode_bytes(inline["data"])
                    mime = inline.get("mimeType") or inline.get("mime_type") or "image/png"
                    out_path = save_image_bytes(out_dir, key, raw, mime)
                    print(f"Saved {key} -> {out_path.relative_to(REPO_ROOT)}")
                    saved += 1
                    found = True
                    break
            if found:
                break
        if not found:
            print(f"BATCH WARN [{key}]: 回應中無圖片 inlineData", file=sys.stderr)
            errors += 1
    return saved, errors


def _fetch_job_results(client: Any, job_name: str, out_dir: Path, wait: bool, poll_interval: int) -> None:
    while True:
        job = client.batches.get(name=job_name)
        state_name = _extract_state_name(job)
        if state_name in TERMINAL_BATCH_STATES or not wait:
            break
        print(f"[{datetime.now().strftime('%H:%M:%S')}] {job_name} 狀態：{state_name}，等待 {poll_interval}s...")
        time.sleep(poll_interval)

    state_name = _extract_state_name(job)
    print(f"Batch Job {job_name} 最終狀態：{state_name}")
    if state_name != "JOB_STATE_SUCCEEDED":
        err = getattr(job, "error", None)
        if state_name in TERMINAL_BATCH_STATES:
            raise SystemExit(f"Batch 任務未成功結束：{state_name} | {err}")
        print("任務仍在排程執行中，稍後可執行 `--mode batch-fetch --job", job_name, "` 取回圖片。")
        return

    dest = getattr(job, "dest", None)
    result_file = getattr(dest, "file_name", None) if dest else None
    if result_file:
        raw_bytes = client.files.download(file=result_file)
        jsonl_text = raw_bytes.decode("utf-8") if isinstance(raw_bytes, (bytes, bytearray)) else str(raw_bytes)
        saved, errors = _save_batch_responses_from_jsonl(jsonl_text, out_dir)
        print(f"Batch 取圖完成：成功 {saved} 張，失敗 {errors} 張。")
        return

    inlined = getattr(dest, "inlined_responses", None) if dest else None
    if inlined:
        saved = 0
        for idx, item_resp in enumerate(inlined, 1):
            resp = getattr(item_resp, "response", None)
            for cand in getattr(resp, "candidates", []) or []:
                for part in getattr(getattr(cand, "content", None), "parts", []) or []:
                    inline = getattr(part, "inline_data", None)
                    if inline and getattr(inline, "data", None):
                        raw = decode_bytes(inline.data)
                        mime = getattr(inline, "mime_type", "image/png")
                        out_path = save_image_bytes(out_dir, f"batch_{idx:04d}", raw, mime)
                        print(f"Saved -> {out_path.relative_to(REPO_ROOT)}")
                        saved += 1
                        break
        print(f"Batch 內嵌回應取圖完成：成功 {saved} 張。")
        return

    raise SystemExit("Batch 任務顯示成功，但找不到 dest.file_name 或 inlined_responses。")


def run_batch_submit(
    pending: list[dict[str, Any]],
    data: dict[str, Any],
    out_dir: Path,
    args: argparse.Namespace,
) -> None:
    if not pending:
        print("沒有待生成的圖片（所有符合條件項目皆已存在）。")
        return
    confirm_execution(len(pending), args.mode, args.size, args.yes)
    genai, types = require_genai()
    client = genai.Client()

    BATCH_STATE_DIR.mkdir(parents=True, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    vol = int(data.get("volume", args.vol or 0))
    jsonl_path = BATCH_STATE_DIR / f"vol{vol:02d}_{ts}.jsonl"
    default_style = data.get("default_style", "")
    modalities = [m.strip() for m in args.modalities.split(",") if m.strip()]

    with jsonl_path.open("w", encoding="utf-8") as jf:
        for item in pending:
            sys_inst, prompt_text = build_request_texts(
                item,
                default_style=default_style,
                use_system_instruction=not args.no_system_instruction,
                include_char_anchors=args.include_char_anchors,
            )
            ar = item["aspect_ratio"] if args.aspect_ratio == "auto" else args.aspect_ratio
            req_obj: dict[str, Any] = {
                "contents": [{"role": "user", "parts": [{"text": prompt_text}]}],
                "generationConfig": {
                    "responseModalities": modalities,
                    "imageConfig": {"aspectRatio": ar, "imageSize": args.size},
                },
            }
            if sys_inst:
                req_obj["systemInstruction"] = {"parts": [{"text": sys_inst}]}
            jf.write(json.dumps({"key": item["id"], "request": req_obj}, ensure_ascii=False) + "\n")

    uploaded = client.files.upload(
        file=str(jsonl_path),
        config=types.UploadFileConfig(mime_type="application/jsonl"),
    )
    job = client.batches.create(
        model=args.model,
        src=uploaded.name,
        config={"display_name": f"one-space-vol{vol:02d}-{ts}"},
    )
    manifest_path = BATCH_STATE_DIR / f"vol{vol:02d}_{ts}.manifest.json"
    manifest = {
        "job_name": job.name,
        "volume": vol,
        "count": len(pending),
        "model": args.model,
        "size": args.size,
        "out_dir": str(out_dir),
        "jsonl_path": str(jsonl_path),
        "created_at": ts,
    }
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Batch 任務已送出：{job.name}（共 {len(pending)} 張）")
    print(f"任務記錄檔：{manifest_path.relative_to(REPO_ROOT)}")

    if args.wait:
        _fetch_job_results(client, job.name, out_dir, wait=True, poll_interval=args.poll_interval)
    else:
        print(f"稍後可執行：python3 scripts/generate_images.py --mode batch-fetch --job {job.name}")


def run_batch_fetch(args: argparse.Namespace) -> None:
    job_name = args.job
    out_dir = Path(args.out_dir).expanduser().resolve() if args.out_dir else None

    manifests = sorted(BATCH_STATE_DIR.glob("*.manifest.json"), key=lambda p: p.stat().st_mtime, reverse=True)
    if not job_name:
        if not manifests:
            raise SystemExit("找不到任何 Batch 記錄檔，請以 --job <batches/...> 指定。")
        latest = json.loads(manifests[0].read_text(encoding="utf-8"))
        job_name = latest["job_name"]
        if out_dir is None:
            out_dir = Path(latest["out_dir"])
    elif out_dir is None:
        for mf in manifests:
            info = json.loads(mf.read_text(encoding="utf-8"))
            if info.get("job_name") == job_name:
                out_dir = Path(info["out_dir"])
                break
        if out_dir is None:
            if args.vol is None:
                raise SystemExit("請指定 --vol 或 --out-dir 以決定圖片輸出目錄。")
            out_dir = DEFAULT_OUT_BASE / f"vol{args.vol:02d}"

    genai, _ = require_genai()
    client = genai.Client()
    _fetch_job_results(client, job_name, out_dir, wait=args.wait, poll_interval=args.poll_interval)


def run_insert(
    data: dict[str, Any],
    out_dir: Path,
    args: argparse.Namespace,
) -> None:
    """Insert existing generated images into matching chapter Markdown sections."""
    vol = int(data.get("volume", args.vol or 0))
    chap_dir = REPO_ROOT / "chapters" / f"volume{vol}"
    chap_filter = parse_chap_spec(args.chap)
    id_filter = {s.strip() for s in args.id.split(",") if s.strip()} if args.id else None

    by_chap: dict[str, list[dict[str, Any]]] = {}
    for item in data.get("items", []):
        if chap_filter is not None and int(item["chapter"]) not in chap_filter:
            continue
        if id_filter is not None and item["id"] not in id_filter:
            continue
        if existing_image_path(out_dir, item["id"]) is None:
            continue
        by_chap.setdefault(item["chapter_file"], []).append(item)

    if not by_chap:
        print("找不到任何已生成的圖檔可插入章節。")
        return

    inserted_total = 0
    skipped_total = 0
    for chap_file, items in sorted(by_chap.items()):
        chap_path = chap_dir / chap_file
        if not chap_path.exists():
            print(f"WARN: 找不到章節檔案 {chap_path}", file=sys.stderr)
            continue
        lines = chap_path.read_text(encoding="utf-8").splitlines(keepends=True)
        changed = False

        for item in items:
            img_path = existing_image_path(out_dir, item["id"])
            if img_path is None:
                continue
            rel_path = Path(os.path.relpath(img_path, start=chap_path.parent)).as_posix()
            img_line = f"![{item['section_heading']}]({rel_path})\n"

            full_text = "".join(lines)
            existing_pat = re.compile(rf"!\[[^\]]*\]\([^)]*{re.escape(item['id'])}\.[a-zA-Z0-9]+\)")
            if existing_pat.search(full_text):
                skipped_total += 1
                continue

            sec_header = f"### {item['section_heading']}"
            sec_idx = next((i for i, ln in enumerate(lines) if ln.strip() == sec_header), None)
            if sec_idx is None:
                print(f"WARN: {chap_file} 找不到段落 `{sec_header}`", file=sys.stderr)
                continue

            if args.insert_pos == "heading":
                insert_at = sec_idx + 1
                block = ["\n", img_line]
                if insert_at < len(lines) and lines[insert_at].strip() != "":
                    block.append("\n")
            else:
                next_sec = next(
                    (i for i in range(sec_idx + 1, len(lines)) if lines[i].startswith("### ")),
                    len(lines),
                )
                insert_at = next_sec
                block = ["\n", img_line, "\n"]

            lines[insert_at:insert_at] = block
            inserted_total += 1
            changed = True

        if changed and not args.dry_run:
            chap_path.write_text("".join(lines), encoding="utf-8")
            print(f"Updated {chap_path.relative_to(REPO_ROOT)}")

    action = "Dry Run 預覽將插入" if args.dry_run else "已插入"
    print(f"{action} {inserted_total} 張圖片（略過已存在連結 {skipped_total} 張）。")


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="《萬界風月樓》Gemini 省 Token 批次生圖腳本（支援同步單輪 & 5折 Batch API）"
    )
    p.add_argument("--vol", type=int, help="卷數編號（例如 1 -> images/prompts/vol01.json）")
    p.add_argument("--prompts", type=str, help="自訂 Prompt JSON 檔案路徑")
    p.add_argument("--out-dir", type=str, help="圖片輸出目錄（預設 images/chapters/volXX）")
    p.add_argument("--chap", type=str, help="指定章節，例如 '1'、'1-3' 或 '1,5,8-10'")
    p.add_argument("--id", type=str, help="指定單一或逗號分隔項目 ID，例如 '01-001-01,01-001-02'")
    p.add_argument("--limit", type=int, help="最多處理前 N 張未生成圖片")
    p.add_argument("--overwrite", action="store_true", help="強制覆蓋已存在圖檔（預設斷點續傳跳過）")

    p.add_argument(
        "--mode",
        choices=["sync", "batch-submit", "batch-fetch"],
        default="sync",
        help="執行模式：sync（單輪即時）/ batch-submit（Batch 5折送件）/ batch-fetch（取回 Batch 結果）",
    )
    p.add_argument("--job", type=str, help="batch-fetch 時指定的 Batch job name（預設自動抓最新一筆）")
    p.add_argument("--wait", action="store_true", help="batch-submit / batch-fetch 時等待直到完成並存圖")
    p.add_argument("--poll-interval", type=int, default=30, help="等待 Batch 完成的輪詢秒數（預設 30）")

    p.add_argument(
        "--model",
        type=str,
        default="gemini-3.1-flash-image",
        help="Gemini 生圖模型 ID（預設 gemini-3.1-flash-image，預覽版可改 gemini-3.1-flash-image-preview）",
    )
    p.add_argument(
        "--size",
        choices=["512px", "512", "1K", "2K", "4K"],
        default="1K",
        help="輸出解析度（預設 1K=1,120 tokens；試構圖可用 512px=747 tokens）",
    )
    p.add_argument(
        "--aspect-ratio",
        choices=["auto", "16:9", "3:4", "1:1", "4:3", "9:16"],
        default="auto",
        help="畫面比例（auto 依 JSON 各段設定；亦可強制統一為 16:9）",
    )
    p.add_argument(
        "--modalities",
        choices=["IMAGE", "TEXT,IMAGE"],
        default="IMAGE",
        help="回傳模態（預設 IMAGE 省去文字輸出 Token）",
    )
    p.add_argument(
        "--no-system-instruction",
        action="store_true",
        help="關閉 system_instruction，將畫風尾綴併回每則 Prompt 直接傳送",
    )
    p.add_argument(
        "--include-char-anchors",
        action="store_true",
        help="將出場角色的外觀錨點按需注入 system_instruction（適合精簡短 Prompt）",
    )
    p.add_argument("--delay", type=float, default=1.0, help="sync 模式下每張之間間隔秒數（預設 1.0）")
    p.add_argument("--retries", type=int, default=2, help="sync 模式單張失敗重試次數（預設 2）")
    p.add_argument("--dry-run", action="store_true", help="只預覽組裝結果與 Token 估算，不呼叫 API")
    p.add_argument("-y", "--yes", action="store_true", help="待生成超過 5 張時略過互動確認")
    p.add_argument("--insert", action="store_true", help="將已生成的圖檔依段落插回對應章節 Markdown")
    p.add_argument(
        "--insert-pos",
        choices=["heading", "end"],
        default="heading",
        help="插圖位置：heading（各 ### 標題正下方，預設）或 end（該段落結尾）",
    )
    return p


def main() -> None:
    args = build_parser().parse_args()
    if args.mode == "batch-fetch":
        if args.dry_run:
            print("Dry run 不適用於 batch-fetch。")
            return
        run_batch_fetch(args)
        return

    prompts_path = resolve_prompts_path(args)
    if not prompts_path.exists():
        raise SystemExit(f"找不到 Prompt 檔案：{prompts_path}")
    data = json.loads(prompts_path.read_text(encoding="utf-8"))
    out_dir = resolve_out_dir(args, data)

    if args.insert:
        run_insert(data, out_dir, args)
        return

    pending, skipped = filter_items(data, args, out_dir)

    if args.dry_run:
        run_dry_run(pending, skipped, data, out_dir, args)
        return

    if args.mode == "sync":
        run_sync(pending, data, out_dir, args)
    elif args.mode == "batch-submit":
        run_batch_submit(pending, data, out_dir, args)


if __name__ == "__main__":
    main()
