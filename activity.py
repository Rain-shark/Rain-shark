import datetime as dt
import json
import os
import urllib.request
from pathlib import Path

def fetch():
    query = """{ user(login:"Rain-shark") { contributionsCollection {
      contributionCalendar { weeks { contributionDays { date contributionCount } } }
    } } }"""
    request = urllib.request.Request("https://api.github.com/graphql",
        json.dumps({"query": query}).encode(),
        {"Authorization": "Bearer " + os.environ["GH_TOKEN"], "Content-Type":"application/json"})
    with urllib.request.urlopen(request, timeout=30) as response:
        result = json.load(response)
    weeks = result["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return {day["date"]:day["contributionCount"] for week in weeks for day in week["contributionDays"]}

def render(days):
    end = dt.date.fromisoformat(max(days))
    months = sorted({date[:7] for date in days})
    counts = [sum(n for date,n in days.items() if date.startswith(m)) for m in months]
    total = sum(counts)
    active = sum(n>0 for n in days.values())
    peak = max(counts)
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 274" width="900" height="274">',
           '<style>text{font-family:Arial,sans-serif;fill:#255976}.sub{fill:#52636a}@media(prefers-color-scheme:dark){text{fill:#a5dcf2}.sub{fill:#bccbd4}}</style>']
    def label(x,y,s,size,weight=400,style="",anchor="start"):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" class="{style}" text-anchor="{anchor}">{s}</text>')
    def rect(x,y,w,h,color):
        svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="{color}"/>')
    for x,n,title in [(4,total,"Contributions"),(326,active,"Active days"),(630,sum(n>0 for n in counts),"Active months")]:
        label(x,48,n,54,700)
        label(x,77,title,20,400,"sub")
    rect(4,97,892,1,"#b5c9cb")
    label(4,127,"Monthly contributions",19,600)
    label(895,127,f'{min(days)} – {end}',16,400,"sub","end")
    for i,(month,n) in enumerate(zip(months,counts)):
        x=round(4+(i+.5)*892/len(months))
        h=round(66*n/max(1,peak))
        rect(x-22,232-max(4,h),44,max(4,h),"#387e90" if n==peak and n else "#86ae68" if n else "#cddbdd")
        if n: label(x,223-h,n,18,600,"","middle")
        label(x,258,dt.date.fromisoformat(month+"-01").strftime("%b"),17,400,"sub","middle")
    return ''.join(svg)+'</svg>'

if __name__=="__main__":
    Path("activity.svg").write_text(render(fetch()),encoding="utf8")
