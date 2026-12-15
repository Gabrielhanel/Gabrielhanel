"""Gera o cartão de terminal do README (assets/card-dark.svg e assets/card-light.svg).

Roda todo dia pelo GitHub Actions (.github/workflows/card.yml). Lê o retrato em
ASCII de scripts/portrait.txt, calcula o uptime e busca as estatísticas públicas
do perfil na API GraphQL do GitHub. Só usa a biblioteca padrão do Python.

Local: GITHUB_TOKEN=<token> python scripts/card.py
Sem token, os números saem como "—" e o resto do cartão é gerado igual.
"""
import datetime as dt
import json
import os
import urllib.request
from html import escape
from pathlib import Path

USER = "Gabrielhanel"
UPTIME_START = dt.date(2024, 3, 14)
ROOT = Path(__file__).resolve().parent.parent
WIDTH = 64  # caracteres por linha da ficha

THEMES = {
    "dark": {"bg": "#161b22", "border": "#30363d", "text": "#c9d1d9", "art": "#8b949e",
             "key": "#ffa657", "value": "#a5d6ff", "dots": "#616e7f"},
    "light": {"bg": "#f6f8fa", "border": "#d0d7de", "text": "#24292f", "art": "#57606a",
              "key": "#953800", "value": "#0a3069", "dots": "#8c959f"},
}


def uptime(today: dt.date) -> str:
    years = today.year - UPTIME_START.year
    months = today.month - UPTIME_START.month
    days = today.day - UPTIME_START.day
    if days < 0:
        months -= 1
        prev_month_end = today.replace(day=1) - dt.timedelta(days=1)
        days += prev_month_end.day
    if months < 0:
        years -= 1
        months += 12

    def unit(n, one, many):
        return f"{n} {one if n == 1 else many}"

    return ", ".join([unit(years, "ano", "anos"), unit(months, "mês", "meses"), unit(days, "dia", "dias")])


def github_stats() -> dict:
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        return {}
    year = dt.date.today().year
    query = """
    query($login: String!, $from: DateTime!) {
      user(login: $login) {
        followers { totalCount }
        repositories(ownerAffiliations: OWNER, privacy: PUBLIC, first: 100) {
          totalCount
          nodes { stargazerCount }
        }
        repositoriesContributedTo(contributionTypes: [COMMIT, PULL_REQUEST], first: 1) { totalCount }
        year: contributionsCollection(from: $from) { totalCommitContributions }
        last: contributionsCollection { contributionCalendar { totalContributions } }
      }
    }"""
    body = json.dumps({"query": query, "variables": {"login": USER, "from": f"{year}-01-01T00:00:00Z"}}).encode()
    req = urllib.request.Request("https://api.github.com/graphql", data=body,
                                 headers={"Authorization": f"bearer {token}", "User-Agent": "profile-card"})
    with urllib.request.urlopen(req, timeout=30) as res:
        user = json.load(res)["data"]["user"]
    return {
        "repos": user["repositories"]["totalCount"],
        "stars": sum(n["stargazerCount"] for n in user["repositories"]["nodes"]),
        "contrib": user["repositoriesContributedTo"]["totalCount"],
        "followers": user["followers"]["totalCount"],
        "commits": user["year"]["totalCommitContributions"],
        "contributions": user["last"]["contributionCalendar"]["totalContributions"],
        "year": year,
    }


def fmt(n) -> str:
    return "—" if n is None else f"{n:,}".replace(",", ".")


def row(key: str, value: str, width: int = WIDTH):
    """Uma linha 'chave: ....... valor', com os pontos completando a largura."""
    dots = max(2, width - len(key) - len(value) - 5)
    return [("cc", ". "), ("key", key), ("text", ":"), ("cc", " " + "." * dots + " "), ("value", value)]


def pair(k1, v1, k2, v2, width: int = WIDTH):
    """Duas chaves na mesma linha, separadas por ' | '."""
    half = (width - 3) // 2
    left = row(k1, v1, half)
    right = row(k2, v2, width - half - 3 + 2)[1:]
    return left + [("text", " | ")] + right


def heading(title: str, width: int = WIDTH):
    return [("text", f"- {title} "), ("cc", "—" * (width - len(title) - 3))]


def build_lines(stats: dict, today: dt.date):
    s = lambda k: fmt(stats.get(k))
    year = stats.get("year", today.year)
    return [
        [("text", "gabriel@hanel "), ("cc", "—" * (WIDTH - 14))],
        row("OS", "Ciência da Computação, 7º semestre"),
        row("Uptime", uptime(today)),
        row("Host", "Spread"),
        row("Kernel", "Automatizador de Testes"),
        [],
        row("Testes.UI", "Selenium, Cypress, Cucumber, JUnit"),
        row("Testes.API", "RestAssured, Postman"),
        row("Testes.Bugs", "ALM Octane"),
        row("Mobile", "React Native, Expo, TypeScript"),
        row("Linguagens", "Java, JavaScript, TypeScript, Python"),
        [],
        heading("Contato"),
        row("Portfólio", "gabrielhanel.vercel.app"),
        row("LinkedIn", "gabriel-hanel"),
        row("E-mail", "ghanel527@gmail.com"),
        [],
        heading("GitHub Stats"),
        pair("Repositórios", s("repos"), "Seguidores", s("followers")),
        row(f"Commits em {year}", s("commits")),
        row("Contribuições nos últimos 12 meses", s("contributions")),
    ]


def render(theme: dict, lines, portrait) -> str:
    art_size, art_lh = 9, 11
    font_size, lh = 14, 20
    art_w = max(len(l) for l in portrait) * art_size * 0.6
    text_x = int(20 + art_w + 30)
    text_w = WIDTH * font_size * 0.6
    width = int(text_x + text_w + 25)
    height = int(max(len(portrait) * art_lh, len(lines) * lh) + 40)
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" font-family="ui-monospace,SFMono-Regular,Consolas,\'Liberation Mono\',Menlo,monospace">',
        "<style>"
        f"text,tspan{{white-space:pre}}"
        f".key{{fill:{theme['key']}}}.value{{fill:{theme['value']}}}.cc{{fill:{theme['dots']}}}.text{{fill:{theme['text']}}}"
        "</style>",
        f'<rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="12" fill="{theme["bg"]}" stroke="{theme["border"]}"/>',
        f'<text x="20" y="{20 + art_size}" font-size="{art_size}" fill="{theme["art"]}">',
    ]
    for i, line in enumerate(portrait):
        out.append(f'<tspan x="20" y="{20 + art_size + i * art_lh}">{escape(line)}</tspan>')
    out.append("</text>")
    top = (height - len(lines) * lh) // 2 + font_size
    out.append(f'<text x="{text_x}" y="{top}" font-size="{font_size}">')
    for i, parts in enumerate(lines):
        if not parts:
            continue
        spans = "".join(f'<tspan class="{cls}">{escape(txt)}</tspan>' for cls, txt in parts)
        out.append(f'<tspan x="{text_x}" y="{top + i * lh}">{spans}</tspan>')
    out.append("</text></svg>")
    return "\n".join(out)


def main():
    today = dt.date.today()
    portrait = (ROOT / "scripts" / "portrait.txt").read_text(encoding="utf-8").splitlines()
    lines = build_lines(github_stats(), today)
    (ROOT / "assets").mkdir(exist_ok=True)
    for name, theme in THEMES.items():
        (ROOT / "assets" / f"card-{name}.svg").write_text(render(theme, lines, portrait), encoding="utf-8")


if __name__ == "__main__":
    main()
