#!/usr/bin/python3

import os
import re
from pathlib import Path

def get_num(text):
    """從字串中萃取出第一個數字，若無則傳回 -1"""
    match = re.search(r'\d+', text)
    return int(match.group()) if match else -1

def main():
    # 根目錄設為腳本執行位置
    root_dir = Path(".")
    
    # 1. 蒐集所有子資料夾內的 md 檔案，並按資料夾（卷數）分組
    volume_groups = {}
    
    for p in root_dir.rglob("*.md"):
        # 排除根目錄下的檔案 (如 README.md 等)
        if p.parent == root_dir:
            continue 
            
        vol_name = p.parent.name
        vol_num = get_num(vol_name)
        
        # 確保檔名帶有數字 (如 ch010.md, 081.md) 且所在資料夾也有數字
        chap_num = get_num(p.name)
        if vol_num != -1 and chap_num != -1:
            if vol_name not in volume_groups:
                volume_groups[vol_name] = []
            volume_groups[vol_name].append((chap_num, p))
            
    if not volume_groups:
        print("未找到任何章節檔案，請確認目錄結構是否正確。")
        return

    # 將各卷依照資料夾數字大小進行排序
    sorted_volumes = sorted(volume_groups.keys(), key=get_num)
    
    # 全域的章節清單（用於建立上下章的導覽索引）
    all_chapters = []
    for vol in sorted_volumes:
        volume_groups[vol].sort(key=lambda x: x[0])
        all_chapters.extend(volume_groups[vol])
    
    all_chapters.sort(key=lambda x: x[0])

    # 2. 建立支援收合效果的 README.md 目錄
    print("正在建立/更新 README.md (支援分卷收合)...")
    content_lines = ["# 總目錄\n"]
    
    for vol in sorted_volumes:
        vol_num = get_num(vol)
        content_lines.append("<details>")
        content_lines.append(f"<summary><b>第 {vol_num} 卷 (資料夾 {vol})</b></summary>\n")
        
        for num, p in volume_groups[vol]:
            rel_to_root = p.relative_to(root_dir).as_posix()
            content_lines.append(f"- [第 {num} 章]({rel_to_root})")
            
        content_lines.append("\n</details>\n")
        
    with open(root_dir / "README.md", "w", encoding="utf-8") as f:
        f.write("\n".join(content_lines) + "\n")
        
    # 3. 為每一章插入上一章、下一章索引
    print("正在處理各章節內文索引...")
    
    # 辨識章節標題的正規表達式 (支援 "### 第十章...", "# 第 10 章", "第 83 章：..." 等)
    title_pattern = re.compile(r'^(#{1,6}\s*第.*?章.*|第\s*\d+\s*章.*)$', re.MULTILINE)

    for i in range(len(all_chapters)):
        curr_num, curr_path = all_chapters[i]
        
        # 讀取原本的內文
        with open(curr_path, "r", encoding="utf-8") as f:
            content = f.read()
            
        # 條件 2: 已經有索引的話就跳過不修改
        if "[上一章" in content or "[下一章" in content or "[回目錄]" in content:
            print(f"[{curr_path.name}] 已包含索引，略過。")
            continue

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
            
        # 自動計算回到 README.md 的相對路徑 (支援 ../../README.md 或 ../README.md)
        rel_readme = os.path.relpath(root_dir / "README.md", curr_path.parent).replace('\\', '/')

        # 組合導覽列字串
        nav_parts = []
        if prev_link:
            nav_parts.append(prev_link)
        nav_parts.append(f"[回目錄]({rel_readme})")
        if next_link:
            nav_parts.append(next_link)
            
        nav_str = " | ".join(nav_parts)
        
        # 條件 3: 尋找標題列，並插入在其正下方
        match = title_pattern.search(content)
        if match:
            insert_pos = match.end()
            head = content[:insert_pos]
            tail = content[insert_pos:].lstrip() # 移除標題後方多餘的空白或換行
            # 在標題下方插入導覽列
            new_content = f"{head}\n\n{nav_str}\n\n---\n\n{tail}"
        else:
            # 如果文中完全沒有符合的標題，做為備案放在檔案最頂部
            new_content = f"{nav_str}\n\n---\n\n{content.strip()}"
            
        # 在檔案的最底部加上導覽列
        new_content = f"{new_content.rstrip()}\n\n---\n\n{nav_str}\n"
        
        # 寫入更新後的內容
        with open(curr_path, "w", encoding="utf-8") as f:
            f.write(new_content)
            
    print("✨ README.md 目錄與各章節索引更新完成！")

if __name__ == "__main__":
    main()
