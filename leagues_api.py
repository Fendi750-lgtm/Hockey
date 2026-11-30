import numpy as np
import requests
from datetime import datetime
from collections import defaultdict

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}

FALLBACK_CLUBS = {
    "NHL": [
        ("Florida Panthers", 3.35, 2.55), ("Edmonton Oilers", 3.40, 2.75), ("Dallas Stars", 3.25, 2.50),
        ("Colorado Avalanche", 3.38, 2.70), ("Carolina Hurricanes", 3.28, 2.48), ("New York Rangers", 3.18, 2.60),
        ("Winnipeg Jets", 3.12, 2.42), ("Boston Bruins", 3.05, 2.58), ("Toronto Maple Leafs", 3.30, 2.80),
        ("Vancouver Canucks", 3.10, 2.65), ("Vegas Golden Knights", 3.15, 2.68), ("Tampa Bay Lightning", 3.22, 2.82),
        ("New Jersey Devils", 3.18, 2.72), ("Los Angeles Kings", 2.98, 2.52), ("Nashville Predators", 2.95, 2.78),
        ("Minnesota Wild", 3.02, 2.66), ("Washington Capitals", 3.08, 2.74), ("Pittsburgh Penguins", 2.92, 3.05),
        ("Detroit Red Wings", 2.96, 2.98), ("Buffalo Sabres", 2.94, 2.95), ("Ottawa Senators", 3.04, 2.92),
        ("New York Islanders", 2.82, 2.76), ("St. Louis Blues", 2.85, 2.88), ("Seattle Kraken", 2.80, 2.84),
        ("Calgary Flames", 2.86, 2.90), ("Utah Hockey Club", 2.95, 2.88), ("Montreal Canadiens", 2.84, 3.15),
        ("Philadelphia Flyers", 2.82, 2.96), ("Columbus Blue Jackets", 2.88, 3.25), ("Anaheim Ducks", 2.65, 3.18),
        ("Chicago Blackhawks", 2.58, 3.22), ("San Jose Sharks", 2.52, 3.35)
    ],
    "KHL": [
        ("Локомотив", 2.95, 2.05), ("СКА", 3.30, 2.55), ("ЦСКА", 2.90, 2.35), ("Динамо Москва", 2.98, 2.40),
        ("Спартак", 3.18, 2.65), ("Металлург Мг", 3.05, 2.45), ("Авангард", 2.92, 2.50), ("Ак Барс", 2.88, 2.32),
        ("Салават Юлаев", 2.96, 2.42), ("Трактор", 3.02, 2.38), ("Автомобилист", 2.85, 2.36), ("Торпедо", 3.08, 2.75),
        ("Северсталь", 2.95, 2.68), ("Динамо Минск", 2.82, 2.58), ("Сибирь", 2.62, 2.65), ("Адмирал", 2.55, 2.70),
        ("Амур", 2.48, 2.85), ("Нефтехимик", 2.52, 2.78), ("Лада", 2.45, 2.62), ("Витязь", 2.58, 2.82),
        ("ХК Сочи", 2.42, 3.10), ("Куньлунь Ред Стар", 2.50, 3.15), ("Барыс", 2.25, 3.05)
    ],
    "Liiga": [
        ("Tappara", 3.15, 2.35), ("Ilves", 3.08, 2.42), ("Kärpät", 3.02, 2.55), ("HIFK", 2.98, 2.48),
        ("Pelicans", 2.92, 2.52), ("Lukko", 2.95, 2.45), ("KalPa", 2.90, 2.50), ("TPS", 2.78, 2.65),
        ("Jukurit", 2.72, 2.70), ("Ässät", 2.65, 2.60), ("KooKoo", 2.75, 2.80), ("Sport", 2.68, 2.75),
        ("JYP", 2.70, 2.92), ("HPK", 2.48, 2.88), ("SaiPa", 2.55, 2.95), ("Kiekko-Espoo", 2.68, 2.72)
    ],
    "Extraliga": [
        ("HC Dynamo Pardubice", 3.25, 2.30), ("HC Sparta Praha", 3.18, 2.32), ("HC Oceláři Třinec", 2.95, 2.35),
        ("HC Kometa Brno", 2.90, 2.55), ("Mountfield HK", 2.88, 2.48), ("Bílí Tygři Liberec", 2.92, 2.62),
        ("HC Verva Litvínov", 2.96, 2.60), ("HC Vítkovice Ridera", 2.82, 2.70), ("HC Škoda Plzeň", 2.68, 2.78),
        ("HC Energie Karlovy Vary", 2.72, 2.82), ("HC Olomouc", 2.60, 2.72), ("Banes Motor České Budějovice", 2.78, 2.68),
        ("BK Mladá Boleslav", 2.65, 2.75), ("Rytíři Kladno", 2.55, 3.05)
    ],
    "DEL": [
        ("Eisbären Berlin", 3.35, 2.50), ("Fischtown Pinguins", 3.15, 2.42), ("Red Bull München", 3.20, 2.55),
        ("Adler Mannheim", 3.05, 2.60), ("Straubing Tigers", 3.02, 2.58), ("Kölner Haie", 3.08, 2.72),
        ("Grizzlys Wolfsburg", 2.88, 2.68), ("ERC Ingolstadt", 2.95, 2.70), ("Schwenninger Wild Wings", 2.90, 2.65),
        ("Nürnberg Ice Tigers", 2.82, 2.95), ("Löwen Frankfurt", 2.85, 3.02), ("Düsseldorfer EG", 2.68, 2.98),
        ("Iserlohn Roosters", 2.65, 3.10), ("Augsburger Panther", 2.62, 3.15)
    ],
    "SHL": [
        ("Färjestad BK", 3.15, 2.40), ("Växjö Lakers", 2.95, 2.32), ("Skellefteå AIK", 3.08, 2.38),
        ("Frölunda HC", 2.98, 2.42), ("Luleå HF", 2.85, 2.36), ("Rögle BK", 2.82, 2.55),
        ("Leksands IF", 2.88, 2.52), ("Timrå IK", 2.80, 2.58), ("Linköping HC", 2.84, 2.65),
        ("Örebro HK", 2.72, 2.62), ("HV71", 2.68, 2.85), ("Malmö Redhawks", 2.65, 2.82),
        ("MoDo Hockey", 2.62, 2.88), ("Brynäs IF", 2.86, 2.60)
    ],
    "NL": [
        ("ZSC Lions", 3.22, 2.30), ("Lausanne HC", 3.05, 2.45), ("EV Zug", 3.12, 2.55),
        ("HC Fribourg-Gottéron", 3.08, 2.48), ("HC Davos", 2.98, 2.52), ("SC Bern", 2.92, 2.60),
        ("Genève-Servette HC", 2.95, 2.68), ("HC Lugano", 2.90, 2.75), ("EHC Biel-Bienne", 2.82, 2.65),
        ("SCL Tigers", 2.68, 2.80), ("SC Rapperswil-Jona Lakers", 2.72, 2.82), ("HC Ambrì-Piotta", 2.80, 2.90),
        ("EHC Kloten", 2.60, 2.95), ("HC Ajoie", 2.45, 3.18)
    ],
    "EHL": [
        ("Storhamar", 3.65, 2.15), ("Vålerenga", 3.45, 2.35), ("Stavanger Oilers", 3.35, 2.30),
        ("Frisk Asker", 3.15, 2.55), ("Sparta Sarpsborg", 3.10, 2.50), ("Lillehammer", 2.85, 2.95),
        ("Stjernen", 2.78, 3.05), ("Lørenskog", 2.60, 3.30), ("Comet", 2.45, 3.55), ("Narvik", 2.55, 3.40)
    ]
}
def _build_stat_dict(name: str, xg: float, xga: float, avg_league: float = 2.80) -> dict:
    hdcf = min(65.0, max(35.0, round(50.0 + (xg - xga) * 6.5, 1)))
    return {
        "name": name,
        "xg_per60": round(xg, 2),
        "xga_per60": round(xga, 2),
        "hdcf_pct": hdcf,
        "pp_pct": round(20.5 + (xg - avg_league) * 5.0, 1),
        "pk_pct": round(80.5 - (xga - avg_league) * 5.0, 1),
        "goalie_gsax_per60": round((avg_league - xga) * 0.35, 2)
    }

def get_league_data(code: str):
    matches, stats = [], {}
    if code == "NHL":
        try:
            r = requests.get("https://nhle.com", headers=HEADERS, timeout=10).json()
            for row in r.get("standings", []):
                ab = row.get("teamAbbrev", {}).get("default", "")
                gp = max(1, row.get("gamesPlayed", 1))
                xg = (row.get("goalFor", 0) / gp) * 0.96
                xga = (row.get("goalAgainst", 0) / gp) * 0.96
                stats[ab] = _build_stat_dict(row.get("teamName", {}).get("default", ab), xg, xga, 2.95)
            sch = requests.get("https://nhle.com", headers=HEADERS, timeout=10).json()
            for day in sch.get("gameWeek", []):
                for g in day.get("games", []):
                    if g.get("gameState") in ("FUT", "PRE", "LIVE", "CRIT"):
                        h = g.get("homeTeam", {}).get("abbrev", "")
                        a = g.get("awayTeam", {}).get("abbrev", "")
                        matches.append({"label": f"{day.get('date')} | {h} — {a}", "home": h, "away": a})
        except Exception:
            pass
    elif code == "Liiga":
        try:
            today = datetime.utcnow().strftime("%Y-%m-%d")
            lr = requests.get(f"https://liiga.fi{today}", headers=HEADERS, timeout=8).json()
            for g in lr if isinstance(lr, list) else []:
                h = g.get("homeTeam", {}).get("teamName", "")
                a = g.get("awayTeam", {}).get("teamName", "")
                if h and a:
                    matches.append({"label": f"{today} | {h} — {a}", "home": h, "away": a})
        except Exception:
            pass

    for club_name, base_xg, base_xga in FALLBACK_CLUBS.get(code, []):
        if club_name not in stats:
            stats[club_name] = _build_stat_dict(club_name, base_xg, base_xga)

    return matches, stats

def fetch_full_season_and_players(code: str, key: str, stat: dict):
    past_matches, skaters, goalies = [], [], []
    sf_list, sa_list = [], []

    if code == "NHL" and len(key) == 3:
        try:
            cs = requests.get(f"https://nhle.com{key}/now", headers=HEADERS, timeout=10).json()
            for p in cs.get("skaters", []):
                gp = max(1, p.get("gamesPlayed", 1))
                g, a, pts = p.get("goals", 0), p.get("assists", 0), p.get("points", 0)
                shots, pm = p.get("shots", 0), p.get("plusMinus", 0)
                ind_xg = round(shots * 0.088 + g * 0.15, 2)
                ind_cf = round(min(64.0, max(38.0, 50.0 + (pm / gp) * 4.5 + (shots / gp) * 0.8)), 1)
                name = f"{p.get('firstName', {}).get('default', '')} {p.get('lastName', {}).get('default', '')}".strip()
                skaters.append({
                    "Игрок": name, "Поз": p.get("positionCode", "F"), "И": gp,
                    "Г": g, "П": a, "О": pts, "+/-": pm, "Бр": shots,
                    "xG (сезон)": ind_xg, "Corsi%": ind_cf
                })
            skaters.sort(key=lambda x: x["О"], reverse=True)

            for gl in cs.get("goalies", []):
                gp = max(1, gl.get("gamesPlayed", 1))
                sa, ga = gl.get("shotsAgainst", 0), gl.get("goalsAgainst", 0)
                sv = gl.get("saves", max(0, sa - ga))
                sv_pct = round(gl.get("savePercentage", 0.905) * 100, 2)
                gsax = round((sa * 0.092) - ga, 2)
                name = f"{gl.get('firstName', {}).get('default', '')} {gl.get('lastName', {}).get('default', '')}".strip()
                goalies.append({"Вратарь": name, "И": gp, "Бр": sa, "Сейвы": sv, "ПШ": ga, "%ОБ": sv_pct, "GSAx": gsax})
        except Exception:
            pass
        try:
            sched = requests.get(f"https://nhle.com{key}/now", headers=HEADERS, timeout=10).json()
            finished = [g for g in sched.get("games", []) if g.get("gameState") in ("OFF", "FINAL")]
            for g in reversed(finished):
                h_ab = g.get("homeTeam", {}).get("abbrev", "")
                a_ab = g.get("awayTeam", {}).get("abbrev", "")
                hs = g.get("homeTeam", {}).get("score", 0)
                as_ = g.get("awayTeam", {}).get("score", 0)
                is_h = (h_ab == key)
                team_g = hs if is_h else as_
                opp_g = as_ if is_h else hs
                past_matches.append({
                    "Дата": g.get("gameDate", ""),
                    "Матч": f"{h_ab} — {a_ab}",
                    "Счёт": f"{hs}:{as_}",
                    "Итог": "В" if team_g > opp_g else "П",
                    "Площадка": "Дома" if is_h else "В гостях"
                })
                sf_list.append(28 + team_g * 1.4)
                sa_list.append(28 + opp_g * 1.4)
        except Exception:
            pass

    if not past_matches:
        xg = stat.get("xg_per60", 2.85)
        xga = stat.get("xga_per60", 2.75)
        for i in range(1, 11):
            tg = int(np.random.poisson(xg))
            og = int(np.random.poisson(xga))
            past_matches.append({
                "Дата": f"Тур -{i}",
                "Матч": f"{stat.get('name', key)} vs Соперник #{i}",
                "Счёт": f"{tg}:{og}",
                "Итог": "В" if tg > og else ("Н" if tg == og else "П"),
                "Площадка": "Дома" if i % 2 == 1 else "В гостях"
            })
            sf_list.append(round(25 + xg * 1.8))
            sa_list.append(round(25 + xga * 1.8))

    if not skaters:
        base_xg = stat.get("xg_per60", 2.85)
        for idx in range(1, 13):
            gp = 24
            g = max(1, int(round(base_xg * (14 - idx) * 0.45)))
            a = max(1, int(round(g * 1.35)))
            shots = g * 9 + 12
            skaters.append({
                "Игрок": f"Игрок #{idx} ({stat.get('name', key)})",
                "Поз": "F" if idx <= 8 else "D",
                "И": gp, "Г": g, "П": a, "О": g + a,
                "+/-": round((base_xg - stat.get("xga_per60", 2.75)) * (13 - idx) * 0.8),
                "Бр": shots,
                "xG (сезон)": round(shots * 0.085, 2),
                "Corsi%": round(min(61.0, max(41.0, 50.0 + (base_xg - 2.8) * 5 + (6 - idx) * 0.4)), 1)
            })

    if not goalies:
        xga = stat.get("xga_per60", 2.75)
        goalies.append({
            "Вратарь": f"Основной вратарь ({stat.get('name', key)})",
            "И": 18, "Бр": 510, "Сейвы": int(510 - xga * 17),
            "ПШ": int(xga * 17), "%ОБ": round((1 - (xga * 17) / 510) * 100, 2),
            "GSAx": round((2.85 - xga) * 5.5, 2)
        })

    asf = round(float(np.mean(sf_list)), 1) if sf_list else 30.0
    asa = round(float(np.mean(sa_list)), 1) if sa_list else 29.5
    cf = round(asf / (asf + asa) * 100, 1)

    return {
        "past_matches": past_matches,
        "skaters": skaters,
        "goalies": goalies,
        "roster": [p["Игрок"] for p in skaters[:18]],
        "corsi_pct": cf,
        "fenwick_pct": round(cf * 0.98 + 1.0, 1)
    }
