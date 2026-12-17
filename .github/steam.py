"""Render the public Steam recent activity panel without an API key."""
import html
import re
import subprocess
from pathlib import Path

url = "https://steamcommunity.com/profiles/76561198319119786/?l=english"
page = subprocess.check_output(
    ["curl", "-fsSL", "--max-time", "30", "--retry", "3", url], text=True
)
recent = re.search(r"([\d,.]+) hours? past 2 weeks", page)
games = []
for block in page.split('class="recent_game"')[1:4]:
    title = re.search(r'class="game_name">\s*<a[^>]*>([^<]+)</a>', block)
    hours = re.search(r'class="game_info_details">\s*([\d,.]+)\s+hrs? on record', block)
    if title and hours:
        games.append((html.escape(html.unescape(title[1])), hours[1]))

if not games:
    raise SystemExit("No public Steam playtime found. Keeping previous card.")

summary = f"{recent[1]}h in the last 2 weeks" if recent else "Recently played"
height = 89 + 36 * len(games)
svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="504" height="{height}" viewBox="0 0 504 {height}">
  <title>Steam · {summary}</title>
  <defs>
    <linearGradient id="bg" x2="1" y2="1">
      <stop stop-color="#183650"/><stop offset="1" stop-color="#101927"/>
    </linearGradient>
    <clipPath id="name"><rect x="55" y="70" width="337" height="{height-70}"/></clipPath>
  </defs>
  <style>
    text {{ font: 16px -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; fill:#edf6ff }}
    .label {{ font-size:14px; fill:#97b6ce }}
    .number {{ font: 14px ui-monospace, monospace; fill:#7dd3fc }}
    .end {{ text-anchor:end; font-variant-numeric:tabular-nums }}
  </style>
  <rect width="504" height="{height}" rx="14" fill="url(#bg)"/>
  <circle cx="28" cy="29" r="4" fill="#67d6ff"/>
  <text x="42" y="34" style="font-weight:700;letter-spacing:2px">STEAM</text>
  <text class="end" x="480" y="34" style="fill:#a1e3ff">{summary}</text>
  <path d="M24 50H480" stroke="#38516a"/>
  <text class="label" x="24" y="73">Recently played</text>
  <text class="label end" x="480" y="73">All time</text>
"""
for i, (name, time) in enumerate(games):
    y = 104 + i * 36
    svg += f"""  <text class="number" x="24" y="{y}">0{i+1}</text>
  <text x="55" y="{y}" clip-path="url(#name)">{name}</text>
  <text class="end" x="480" y="{y}">{time}h</text>
"""
Path("steam.svg").write_text(svg + "</svg>\n", encoding="utf-8")
