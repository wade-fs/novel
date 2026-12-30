#!/usr/bin/python3

import os
import re
from pathlib import Path

def get_num(text):
    """從字串中萃取出第一個數字，若無則傳回 -1"""
    match = re.search(r'\d+', text)
    return int(match.group()) if match else -1

def main():
    root_dir = Path(".")
    
    # 1. 蒐集所有子資料夾內的 md 檔案，並按資料夾（卷數）分組
    # 結構: { "01": [(1, Path), (2, Path)...], "02": ... }
    volume_groups = {}
    
    for p in root_dir.rglob("*.md"):
        # 排除根目錄下的檔案 (如 Content.md, tree.md 等)
        if p.parent == root_dir:
            continue 
        
        vol_name = p.parent.name  # 資料夾名稱，例如 "01"、"02"
        vol_num = get_num(vol_name)
        if vol_num == -1:
            continue  # 如果資料夾名稱沒有數字則跳過
            
        chap_num = get_num(p.name)
        if chap_num != -1:
            if vol_name not in volume_groups:
                volume_groups[vol_name] = []
            volume_groups[vol_name].append((chap_num, p))
            
    if not volume_groups:
        print("未找到任何章節檔案，請確認目錄結構是否正確。")
        return

    # 將各卷依照資料夾數字大小進行排序 (01 -> 02 -> 10)
    sorted_volumes = sorted(volume_groups.keys(), key=get_num)
    
    # 全域的章節清單（用於建立上下章的導覽索引）
    all_chapters = []
    for vol in sorted_volumes:
        # 每卷內部的章節也依數字從小到大排序
        volume_groups[vol].sort(key=lambda x: x[0])
        all_chapters.extend(volume_groups[vol])
    
    # 確保全域清單完全依照章節數字排序
    all_chapters.sort(key=lambda x: x[0])

    # 2. 建立支援收合效果的 Content.md 目錄
    print("正在建立 Content.md (支援分卷收合)...")
    content_lines = ["# 總目錄\n"]
    
    for vol in sorted_volumes:
        vol_num = get_num(vol)
        # 使用 HTML 標籤達到收合效果，\n 確保內部的 Markdown 語法能被正確解析
        content_lines.append("<details>")
        content_lines.append(f"<summary><b>第 {vol_num} 卷 (資料夾 {vol})</b></summary>\n")
        
        for num, p in volume_groups[vol]:
            rel_to_root = p.relative_to(root_dir).as_posix()
            content_lines.append(f"- [第 {num} 章]({rel_to_root})")
            
        content_lines.append("\n</details>\n")
        
    with open(root_dir / "Content.md", "w", encoding="utf-8") as f:
        f.write("\n".join(content_lines) + "\n")
        
    # 3. 為每一章插入上一章、下一章索引
    print("正在處理各章節內文索引...")
    for i in range(len(all_chapters)):
        curr_num, curr_path = all_chapters[i]
        
        # 處理上一章連結
        prev_link = ""
        if i > 0:
            prev_num, prev_path = all_chapters[i-1]
            rel_prev = os.path.relpath(prev_path, curr_path.parent).replace('\\', '/')
            prev_link = f"[上一章：第 {prev_num} 章]({rel_prev})"
            
        # 處理下一章連結
        next_link = ""
        if i < len(all_chapters) - 1:
            next_num, next_path = all_chapters[i+1]
            rel_next = os.path.relpath(next_path, curr_path.parent).replace('\\', '/')
            next_link = f"[下一章：第 {next_num} 章]({rel_next})"
            
        # 組合導覽列字串 (因所有章節都在第一層子目錄下，回目錄皆為 ../Content.md)
        nav_parts = []
        if prev_link:
            nav_parts.append(prev_link)
        nav_parts.append("[回目錄](../Content.md)")
        if next_link:
            nav_parts.append(next_link)
            
        nav_str = " | ".join(nav_parts)
        
        # 讀取原本的內文
        with open(curr_path, "r", encoding="utf-8") as f:
            content = f.read()
            
        # 安全機制：若已經包含索引則跳過內文修改，避免重複執行時疊加
        if " | [回目錄](../Content.md)" in content or "[回目錄](../Content.md) | " in content:
            continue
            
        # 寫入更新後的內容
        new_content = f"{nav_str}\n\n---\n\n{content.strip()}\n\n---\n\n{nav_str}\n"
        
        with open(curr_path, "w", encoding="utf-8") as f:
            f.write(new_content)
            
    print("✨ 帶有分卷收合的目錄與索引全部建立完成！")

if __name__ == "__main__":
    main()
