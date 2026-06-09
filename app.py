import os
import secrets
from http.server import BaseHTTPRequestHandler, HTTPServer
from html import escape
from http.cookies import SimpleCookie
from urllib.parse import parse_qs, quote, unquote, urlencode, urlparse
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware


PORT = int(os.environ.get("PORT", "8000"))
USERS = {}
SESSIONS = {}

TREKS = [
    {
        "slug": "valley-of-flowers",
        "name": "Valley of Flowers",
        "state": "Uttarakhand",
        "difficulty": "Moderate",
        "availability": "Limited",
        "season": "Jun-Sep",
        "best_time": "July to September",
        "duration": "6 days",
        "altitude": "14,100 ft",
        "remoteness": "Popular",
        "image": "https://images.unsplash.com/photo-1626621331169-5f34be280ed9?auto=format&fit=crop&w=1200&q=80",
        "summary": "Alpine meadows, rare flowers, and misty mountain views near Nanda Devi National Park.",
        "details": "A colorful monsoon trail for trekkers who want lush landscapes, waterfalls, and a softer Himalayan rhythm.",
    },
    {
        "slug": "kedarkantha",
        "name": "Kedarkantha",
        "state": "Uttarakhand",
        "difficulty": "Easy",
        "availability": "Open",
        "season": "Dec-Feb",
        "best_time": "December to April",
        "duration": "5 days",
        "altitude": "12,500 ft",
        "remoteness": "Popular",
        "image": "https://images.unsplash.com/photo-1605649487212-47bdab064df7?auto=format&fit=crop&w=1200&q=80",
        "summary": "Snowy forest trails with a rewarding summit sunrise.",
        "details": "A favorite first Himalayan winter trek with pine forests, campsites, and a clear summit objective.",
    },
    {
        "slug": "hampta-pass",
        "name": "Hampta Pass",
        "state": "Himachal Pradesh",
        "difficulty": "Moderate",
        "availability": "Limited",
        "season": "Jun-Sep",
        "best_time": "June to September",
        "duration": "5 days",
        "altitude": "14,100 ft",
        "remoteness": "Popular",
        "image": "https://images.unsplash.com/photo-1516406742981-2b7d67ec4ae8?auto=format&fit=crop&w=1200&q=80",
        "summary": "A dramatic crossover from green Kullu valleys to the stark landscapes near Spiti.",
        "details": "A compact high-altitude adventure with river crossings, glacial valleys, and strong contrast in scenery.",
    },
    {
        "slug": "dzongri",
        "name": "Dzongri",
        "state": "Sikkim",
        "difficulty": "Difficult",
        "availability": "Permits",
        "season": "Mar-May",
        "best_time": "April to May, October to November",
        "duration": "7 days",
        "altitude": "13,200 ft",
        "remoteness": "Remote",
        "image": "https://images.unsplash.com/photo-1623692704616-6f5c47d5737b?auto=format&fit=crop&w=1200&q=80",
        "summary": "Close views of Kanchenjunga and high Himalayan ridges.",
        "details": "A serious trail with big mountain views, forest sections, steep climbs, and permit requirements.",
    },
    {
        "slug": "kudremukh",
        "name": "Kudremukh",
        "state": "Karnataka",
        "difficulty": "Moderate",
        "availability": "Permits",
        "season": "Oct-Nov",
        "best_time": "October to February",
        "duration": "2 days",
        "altitude": "6,207 ft",
        "remoteness": "Remote",
        "image": "https://images.unsplash.com/photo-1609766418204-94aae0ecf55f?auto=format&fit=crop&w=1200&q=80",
        "summary": "Rolling grasslands, shola forests, and monsoon-fed valleys.",
        "details": "A Western Ghats classic with green slopes, forest permits, and a beautiful ridge walk.",
    },
    {
        "slug": "sandakphu",
        "name": "Sandakphu",
        "state": "West Bengal",
        "difficulty": "Moderate",
        "availability": "Open",
        "season": "Oct-Nov",
        "best_time": "October to April",
        "duration": "6 days",
        "altitude": "11,930 ft",
        "remoteness": "Offbeat",
        "image": "https://images.unsplash.com/photo-1500530855697-b586d89ba3ee?auto=format&fit=crop&w=1200&q=80",
        "summary": "A rare viewpoint for Everest, Lhotse, Makalu, and Kanchenjunga.",
        "details": "A borderland trail through villages, rhododendron forests, and sweeping sunrise viewpoints.",
    },
    {
        "slug": "chadar-trek",
        "name": "Chadar Trek",
        "state": "Ladakh",
        "difficulty": "Difficult",
        "availability": "Limited",
        "season": "Dec-Feb",
        "best_time": "January to February",
        "duration": "8 days",
        "altitude": "11,150 ft",
        "remoteness": "Remote",
        "image": "https://images.unsplash.com/photo-1582972236019-ea9e2453f2e4?auto=format&fit=crop&w=1200&q=80",
        "summary": "A frozen river journey through steep winter canyons.",
        "details": "A demanding cold-weather route that needs guides, local updates, and flexible plans.",
    },
    {
        "slug": "triund",
        "name": "Triund",
        "state": "Himachal Pradesh",
        "difficulty": "Easy",
        "availability": "Open",
        "season": "Mar-May",
        "best_time": "March to June, September to December",
        "duration": "2 days",
        "altitude": "9,350 ft",
        "remoteness": "Popular",
        "image": "https://images.unsplash.com/photo-1476611338391-6f395a0ebc7b?auto=format&fit=crop&w=1200&q=80",
        "summary": "A short, scenic climb above Dharamshala with Dhauladhar views.",
        "details": "A beginner-friendly weekend trail with big views for relatively low effort.",
    },
    {
        "slug": "phulara-ridge",
        "name": "Phulara Ridge",
        "state": "Uttarakhand",
        "difficulty": "Moderate",
        "availability": "Limited",
        "season": "Mar-May",
        "best_time": "May to June, September to November",
        "duration": "6 days",
        "altitude": "12,150 ft",
        "remoteness": "Offbeat",
        "image": "https://images.unsplash.com/photo-1544735716-392fe2489ffa?auto=format&fit=crop&w=1200&q=80",
        "summary": "A quiet ridge walk with open horizons and fewer crowds than famous summit treks.",
        "details": "A scenic offbeat route for trekkers who want long ridge views, campsites, and a peaceful trail mood.",
    },
    {
        "slug": "kanamo-peak",
        "name": "Kanamo Peak",
        "state": "Himachal Pradesh",
        "difficulty": "Difficult",
        "availability": "Permits",
        "season": "Jun-Sep",
        "best_time": "July to September",
        "duration": "7 days",
        "altitude": "19,600 ft",
        "remoteness": "Remote",
        "image": "https://images.unsplash.com/photo-1501785888041-af3ef285b470?auto=format&fit=crop&w=1200&q=80",
        "summary": "A high, less explored Spiti objective for experienced trekkers.",
        "details": "A remote high-altitude climb with stark landscapes, thin air, and a stronger need for acclimatization.",
    },
    {
        "slug": "goecha-la",
        "name": "Goecha La",
        "state": "Sikkim",
        "difficulty": "Difficult",
        "availability": "Permits",
        "season": "Oct-Nov",
        "best_time": "April to May, October to November",
        "duration": "10 days",
        "altitude": "15,100 ft",
        "remoteness": "Remote",
        "image": "https://images.unsplash.com/photo-1544735716-392fe2489ffa?auto=format&fit=crop&w=1200&q=80",
        "summary": "A grand Sikkim trail with forests, high camps, and close Kanchenjunga views.",
        "details": "A demanding route for experienced trekkers who want big mountain scenery and a proper high-altitude journey.",
    },
    {
        "slug": "bhrigu-lake",
        "name": "Bhrigu Lake",
        "state": "Himachal Pradesh",
        "difficulty": "Moderate",
        "availability": "Open",
        "season": "Jun-Sep",
        "best_time": "June to September",
        "duration": "4 days",
        "altitude": "14,100 ft",
        "remoteness": "Popular",
        "image": "https://images.unsplash.com/photo-1500534314209-a25ddb2bd429?auto=format&fit=crop&w=1200&q=80",
        "summary": "A short alpine lake trek above Manali with wide grasslands.",
        "details": "A compact route that gives quick access to high meadows, lake views, and Himalayan panoramas.",
    },
    {
        "slug": "brahmatal",
        "name": "Brahmatal",
        "state": "Uttarakhand",
        "difficulty": "Moderate",
        "availability": "Open",
        "season": "Dec-Feb",
        "best_time": "December to March",
        "duration": "6 days",
        "altitude": "12,250 ft",
        "remoteness": "Popular",
        "image": "https://images.unsplash.com/photo-1519681393784-d120267933ba?auto=format&fit=crop&w=1200&q=80",
        "summary": "A winter trail with frozen lakes, oak forests, and Trishul-Nanda Ghunti views.",
        "details": "A balanced snow trek for fit beginners and moderate trekkers who want scenic camps and summit-like views.",
    },
    {
        "slug": "har-ki-dun",
        "name": "Har Ki Dun",
        "state": "Uttarakhand",
        "difficulty": "Moderate",
        "availability": "Open",
        "season": "Mar-May",
        "best_time": "March to June, September to November",
        "duration": "7 days",
        "altitude": "11,700 ft",
        "remoteness": "Offbeat",
        "image": "https://images.unsplash.com/photo-1500530855697-b586d89ba3ee?auto=format&fit=crop&w=1200&q=80",
        "summary": "A classic valley trek through old villages, forests, and glacier-fed landscapes.",
        "details": "A culturally rich route with gentle gradients, remote villages, and a slower mountain rhythm.",
    },
    {
        "slug": "tarsar-marsar",
        "name": "Tarsar Marsar",
        "state": "Kashmir",
        "difficulty": "Moderate",
        "availability": "Limited",
        "season": "Jun-Sep",
        "best_time": "July to September",
        "duration": "7 days",
        "altitude": "13,200 ft",
        "remoteness": "Offbeat",
        "image": "https://images.unsplash.com/photo-1501785888041-af3ef285b470?auto=format&fit=crop&w=1200&q=80",
        "summary": "Twin alpine lakes, grassy camps, and dreamy Kashmir valley views.",
        "details": "A beautiful monsoon-to-autumn route for trekkers who want lake camps and a quieter Kashmir experience.",
    },
    {
        "slug": "markha-valley",
        "name": "Markha Valley",
        "state": "Ladakh",
        "difficulty": "Difficult",
        "availability": "Permits",
        "season": "Jun-Sep",
        "best_time": "June to September",
        "duration": "8 days",
        "altitude": "17,100 ft",
        "remoteness": "Remote",
        "image": "https://images.unsplash.com/photo-1523833082115-1e8e294bd14e?auto=format&fit=crop&w=1200&q=80",
        "summary": "A rugged Ladakh trail with villages, high passes, and dry mountain drama.",
        "details": "A remote route with long walking days, river crossings, homestays, and high-altitude pass crossings.",
    },
    {
        "slug": "pin-bhaba-pass",
        "name": "Pin Bhaba Pass",
        "state": "Himachal Pradesh",
        "difficulty": "Difficult",
        "availability": "Limited",
        "season": "Jun-Sep",
        "best_time": "July to September",
        "duration": "8 days",
        "altitude": "16,100 ft",
        "remoteness": "Remote",
        "image": "https://images.unsplash.com/photo-1516406742981-2b7d67ec4ae8?auto=format&fit=crop&w=1200&q=80",
        "summary": "A dramatic crossover from green Bhaba valley into the stark Pin valley.",
        "details": "A serious pass trek for strong hikers who enjoy changing landscapes and quieter high-altitude trails.",
    },
    {
        "slug": "dayara-bugyal",
        "name": "Dayara Bugyal",
        "state": "Uttarakhand",
        "difficulty": "Easy",
        "availability": "Open",
        "season": "Mar-May",
        "best_time": "March to June, December to February",
        "duration": "4 days",
        "altitude": "12,100 ft",
        "remoteness": "Popular",
        "image": "https://images.unsplash.com/photo-1476611338391-6f395a0ebc7b?auto=format&fit=crop&w=1200&q=80",
        "summary": "Rolling meadows, beginner-friendly trails, and clear Garhwal views.",
        "details": "A gentle trek for first-timers, families, and anyone looking for open meadows without a long expedition.",
    },
    {
        "slug": "nag-tibba",
        "name": "Nag Tibba",
        "state": "Uttarakhand",
        "difficulty": "Easy",
        "availability": "Open",
        "season": "Dec-Feb",
        "best_time": "October to March",
        "duration": "2 days",
        "altitude": "9,915 ft",
        "remoteness": "Popular",
        "image": "https://images.unsplash.com/photo-1464822759023-fed622ff2c3b?auto=format&fit=crop&w=1200&q=80",
        "summary": "A quick weekend summit trail with forest walks and Himalayan views.",
        "details": "A practical first trek for beginners who want a short itinerary and a satisfying summit feel.",
    },
    {
        "slug": "chembra-peak",
        "name": "Chembra Peak",
        "state": "Kerala",
        "difficulty": "Easy",
        "availability": "Permits",
        "season": "Oct-Nov",
        "best_time": "September to February",
        "duration": "1 day",
        "altitude": "6,890 ft",
        "remoteness": "Offbeat",
        "image": "https://images.unsplash.com/photo-1609766418204-94aae0ecf55f?auto=format&fit=crop&w=1200&q=80",
        "summary": "A lush Western Ghats day hike known for green slopes and a heart-shaped lake.",
        "details": "A short scenic option for travelers in Wayanad who want a beautiful, permit-managed hill trek.",
    },
    {
        "slug": "dzukou-valley",
        "name": "Dzukou Valley",
        "state": "Nagaland",
        "difficulty": "Moderate",
        "availability": "Limited",
        "season": "Jun-Sep",
        "best_time": "June to September, October to November",
        "duration": "3 days",
        "altitude": "8,045 ft",
        "remoteness": "Remote",
        "image": "https://images.unsplash.com/photo-1500534314209-a25ddb2bd429?auto=format&fit=crop&w=1200&q=80",
        "summary": "A serene Northeast India valley with rolling hills and seasonal blooms.",
        "details": "A less explored route with peaceful camps, green ridges, and a very different trekking character from the Himalayas.",
    },
    {
        "slug": "miyar-valley",
        "name": "Miyar Valley",
        "state": "Himachal Pradesh",
        "difficulty": "Difficult",
        "availability": "Limited",
        "season": "Jun-Sep",
        "best_time": "July to September",
        "duration": "9 days",
        "altitude": "13,500 ft",
        "remoteness": "Remote",
        "image": "https://images.unsplash.com/photo-1464822759023-fed622ff2c3b?auto=format&fit=crop&w=1200&q=80",
        "summary": "A secluded Lahaul valley with wildflower meadows, glaciers, and long empty trails.",
        "details": "A remote expedition-style trek for experienced hikers who want solitude and broad Himalayan landscapes.",
    },
]


def find_trek(slug):
    return next((item for item in TREKS if item["slug"] == slug), None)


def current_user(headers):
    cookie_header = headers.get("Cookie", "")
    cookie = SimpleCookie()
    cookie.load(cookie_header)
    session = cookie.get("trek_session")
    if not session:
        return None
    username = SESSIONS.get(session.value)
    return USERS.get(username)


def page(title, body, hero_class="", user=None):
    auth_links = (
        f'<a href="/profile">{escape(user["name"])}</a><a href="/logout">Logout</a>'
        if user
        else '<a href="/login">Login</a>'
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{escape(title)} | TrekIndia</title>
    <link rel="stylesheet" href="/style.css">
</head>
<body>
    <nav class="site-nav">
        <a class="brand" href="/">TrekIndia</a>
        <div class="nav-links">
            <a href="/treks">Treks</a>
            <a href="/plan">Plan trip</a>
            {auth_links}
        </div>
    </nav>
    <main class="{hero_class}">
        {body}
    </main>
</body>
</html>"""


def option(value, label, current):
    selected = " selected" if value == current else ""
    return f'<option value="{escape(value)}"{selected}>{escape(label)}</option>'


def trek_card(trek):
    remote_badge = '<span class="remote-badge">Less explored</span>' if trek["remoteness"] in ("Remote", "Offbeat") else ""
    return f"""
    <article class="trek-card">
        <img src="{trek["image"]}" alt="{escape(trek["name"])} trek landscape">
        <div class="trek-body">
            <div class="trek-heading">
                <div>
                    <h3>{escape(trek["name"])}</h3>
                    <p>{escape(trek["state"])}</p>
                </div>
                <span>{escape(trek["duration"])}</span>
            </div>
            {remote_badge}
            <p>{escape(trek["summary"])}</p>
            <div class="meta-row">
                <span>{escape(trek["difficulty"])}</span>
                <span>{escape(trek["availability"])}</span>
                <span>{escape(trek["remoteness"])}</span>
                <span>{escape(trek["best_time"])}</span>
            </div>
            <a class="text-link" href="/treks/{trek["slug"]}">View trek details</a>
        </div>
    </article>"""


def filtered_treks(query):
    difficulty = query.get("difficulty", ["all"])[0]
    availability = query.get("availability", ["all"])[0]
    season = query.get("season", ["all"])[0]
    remoteness = query.get("remoteness", ["all"])[0]

    matches = []
    for trek in TREKS:
        if difficulty != "all" and trek["difficulty"] != difficulty:
            continue
        if availability != "all" and trek["availability"] != availability:
            continue
        if season != "all" and trek["season"] != season:
            continue
        if remoteness != "all" and trek["remoteness"] != remoteness:
            continue
        matches.append(trek)
    return matches, difficulty, availability, season, remoteness


def home_page(user=None):
    best_slugs = ["valley-of-flowers", "kedarkantha", "hampta-pass"]
    visited_slugs = ["triund", "kedarkantha", "brahmatal"]
    remote_slugs = ["phulara-ridge", "tarsar-marsar", "dzukou-valley"]
    best_cards = "".join(trek_card(find_trek(slug)) for slug in best_slugs if find_trek(slug))
    visited_cards = "".join(trek_card(find_trek(slug)) for slug in visited_slugs if find_trek(slug))
    remote_cards = "".join(trek_card(find_trek(slug)) for slug in remote_slugs if find_trek(slug))
    body = f"""
    <section class="simple-home">
        <div class="hero-content">
            <p class="eyebrow">Indian trek recommendations</p>
            <h1>Tell us your trek style.</h1>
            <p>Choose your comfort level, travel window, availability needs, and whether you want a quieter less explored route.</p>
        </div>
        <form class="home-finder" method="get" action="/treks">
            <label>Difficulty
                <select name="difficulty">
                    <option value="all">Any difficulty</option>
                    <option value="Easy">Easy</option>
                    <option value="Moderate">Moderate</option>
                    <option value="Difficult">Difficult</option>
                </select>
            </label>
            <label>Availability
                <select name="availability">
                    <option value="all">Any availability</option>
                    <option value="Open">Open season</option>
                    <option value="Limited">Limited window</option>
                    <option value="Permits">Permit based</option>
                </select>
            </label>
            <label>Best time
                <select name="season">
                    <option value="all">Any month</option>
                    <option value="Mar-May">Mar-May</option>
                    <option value="Jun-Sep">Jun-Sep</option>
                    <option value="Oct-Nov">Oct-Nov</option>
                    <option value="Dec-Feb">Dec-Feb</option>
                </select>
            </label>
            <label>Trek style
                <select name="remoteness">
                    <option value="all">Any style</option>
                    <option value="Remote">Remote</option>
                    <option value="Offbeat">Less explored</option>
                    <option value="Popular">Popular</option>
                </select>
            </label>
            <button type="submit">Show recommended treks</button>
        </form>
    </section>
    <section class="home-row">
        <div class="row-heading">
            <div>
                <p class="section-label">Editor picks</p>
                <h2>Best treks to start with</h2>
            </div>
            <a class="text-link" href="/treks">View all treks</a>
        </div>
        <div class="trek-grid compact-grid">{best_cards}</div>
    </section>
    <section class="home-row">
        <div class="row-heading">
            <div>
                <p class="section-label">Previous years</p>
                <h2>Most visited treks</h2>
            </div>
            <a class="text-link" href="/treks?remoteness=Popular">See popular routes</a>
        </div>
        <div class="trek-grid compact-grid">{visited_cards}</div>
    </section>
    <section class="home-row">
        <div class="row-heading">
            <div>
                <p class="section-label">Quiet trails</p>
                <h2>Less explored recommendations</h2>
            </div>
            <a class="text-link" href="/treks?remoteness=Offbeat">Find offbeat treks</a>
        </div>
        <div class="trek-grid compact-grid">{remote_cards}</div>
    </section>
    """
    return page("Home", body, user=user)


def treks_page(query, user=None):
    matches, difficulty, availability, season, remoteness = filtered_treks(query)
    query_string = urlencode({
        "difficulty": difficulty,
        "availability": availability,
        "season": season,
        "remoteness": remoteness,
    })
    cards = "".join(trek_card(trek) for trek in matches)
    if not cards:
        cards = '<article class="empty-state"><h3>No exact match</h3><p>Try a different month or difficulty.</p></article>'

    body = f"""
    <section class="compact-hero">
        <p class="eyebrow">Trek finder</p>
        <h1>Recommended treks for you</h1>
        <p>{len(matches)} trek{"s" if len(matches) != 1 else ""} matched your preferences.</p>
    </section>
    <form class="finder-panel" method="get" action="/treks">
        <label>Difficulty
            <select name="difficulty">
                {option("all", "Any difficulty", difficulty)}
                {option("Easy", "Easy", difficulty)}
                {option("Moderate", "Moderate", difficulty)}
                {option("Difficult", "Difficult", difficulty)}
            </select>
        </label>
        <label>Availability
            <select name="availability">
                {option("all", "Any availability", availability)}
                {option("Open", "Open season", availability)}
                {option("Limited", "Limited window", availability)}
                {option("Permits", "Permit based", availability)}
            </select>
        </label>
        <label>Best time
            <select name="season">
                {option("all", "Any month", season)}
                {option("Mar-May", "Mar-May", season)}
                {option("Jun-Sep", "Jun-Sep", season)}
                {option("Oct-Nov", "Oct-Nov", season)}
                {option("Dec-Feb", "Dec-Feb", season)}
            </select>
        </label>
        <label>Trek style
            <select name="remoteness">
                {option("all", "Any style", remoteness)}
                {option("Remote", "Remote", remoteness)}
                {option("Offbeat", "Less explored", remoteness)}
                {option("Popular", "Popular", remoteness)}
            </select>
        </label>
        <button type="submit">Find treks</button>
    </form>
    <section class="trek-grid">{cards}</section>
    <p class="share-line">Share this filtered view: <a href="/treks?{query_string}">/treks?{query_string}</a></p>
    """
    return page("Treks", body, "page-shell", user)


def detail_page(slug, user=None):
    trek = find_trek(slug)
    if not trek:
        return page("Not found", '<section class="compact-hero"><h1>Trek not found</h1><p>Try the trek finder again.</p><a class="primary-action" href="/treks">Back to treks</a></section>', user=user), 404

    body = f"""
    <section class="detail-hero" style="background-image: linear-gradient(90deg, rgba(9, 34, 31, .78), rgba(9, 34, 31, .24)), url('{trek["image"]}')">
        <div>
            <p class="eyebrow">{escape(trek["state"])}</p>
            <h1>{escape(trek["name"])}</h1>
            <p>{escape(trek["details"])}</p>
        </div>
    </section>
    <section class="detail-grid">
        <article>
            <h2>Why go</h2>
            <p>{escape(trek["summary"])}</p>
            <p>Best time: <strong>{escape(trek["best_time"])}</strong></p>
            <a class="primary-action" href="/plan?trek={trek["slug"]}">Plan this trek</a>
        </article>
        <aside class="facts">
            <p><span>Difficulty</span>{escape(trek["difficulty"])}</p>
            <p><span>Availability</span>{escape(trek["availability"])}</p>
            <p><span>Trek style</span>{escape(trek["remoteness"])}</p>
            <p><span>Season</span>{escape(trek["season"])}</p>
            <p><span>Duration</span>{escape(trek["duration"])}</p>
            <p><span>Altitude</span>{escape(trek["altitude"])}</p>
        </aside>
    </section>
    """
    return page(trek["name"], body, user=user), 200


def plan_page(query, message="", user=None):
    selected_slug = query.get("trek", [""])[0]
    trek_options = '<option value="">Choose a trek</option>'
    trek_options += "".join(option(trek["slug"], trek["name"], selected_slug) for trek in TREKS)
    notice = f'<div class="notice">{escape(message)}</div>' if message else ""

    body = f"""
    <section class="compact-hero">
        <p class="eyebrow">Trip planning</p>
        <h1>Tell us what you want from the trail</h1>
        <p>This demo handles your enquiry with Python and shows a confirmation after submission.</p>
    </section>
    {notice}
    <form class="plan-form" method="post" action="/plan">
        <label>Your name <input required name="name" type="text" value="{escape(user["name"]) if user else ""}" placeholder="Aarav Sharma"></label>
        <label>Email <input required name="email" type="email" value="{escape(user["email"]) if user else ""}" placeholder="you@example.com"></label>
        <label>Preferred trek <select name="trek">{trek_options}</select></label>
        <label>Travel month <input name="month" type="text" placeholder="October"></label>
        <label>Notes <textarea name="notes" rows="5" placeholder="Fitness level, group size, or questions"></textarea></label>
        <button type="submit">Send enquiry</button>
    </form>
    """
    return page("Plan trip", body, "page-shell", user)


def handle_plan_post(body, user=None):
    data = parse_qs(body)
    name = data.get("name", ["Traveller"])[0].strip() or "Traveller"
    email = data.get("email", [""])[0].strip()
    trek_slug = data.get("trek", [""])[0]
    trek = find_trek(trek_slug)
    trek_name = trek["name"] if trek else "your selected trek"
    if user:
        user["name"] = name
        user["email"] = email
        user["enquiries"].append({
            "trek_slug": trek_slug,
            "trek_name": trek_name,
            "month": data.get("month", [""])[0].strip(),
            "notes": data.get("notes", [""])[0].strip(),
        })
    return plan_page({"trek": [trek_slug]}, f"Thanks, {name}. Your enquiry for {trek_name} has been received.", user)


def login_page(message="", user=None):
    notice = f'<div class="notice">{escape(message)}</div>' if message else ""
    body = f"""
    <section class="compact-hero">
        <p class="eyebrow">Account</p>
        <h1>Login or create your trek profile</h1>
        <p>Use a username, name, and email. For this project demo, your profile is stored while the Python server is running.</p>
    </section>
    {notice}
    <form class="plan-form" method="post" action="/login">
        <label>Username <input required name="username" type="text" placeholder="mountainlover"></label>
        <label>Your name <input required name="name" type="text" placeholder="Aarav Sharma"></label>
        <label>Email <input required name="email" type="email" placeholder="you@example.com"></label>
        <button type="submit">Continue</button>
    </form>
    """
    return page("Login", body, "page-shell", user)


def handle_login_post(body):
    data = parse_qs(body)
    username = data.get("username", [""])[0].strip().lower()
    name = data.get("name", [""])[0].strip()
    email = data.get("email", [""])[0].strip()

    if not username or not name or not email:
        return login_page("Please fill all fields."), None

    user = USERS.setdefault(username, {
        "username": username,
        "name": name,
        "email": email,
        "enquiries": [],
    })
    user["name"] = name
    user["email"] = email

    session_id = secrets.token_urlsafe(24)
    SESSIONS[session_id] = username
    return profile_page(user, "Welcome back. Your trek profile is ready."), session_id


def profile_page(user, message=""):
    if not user:
        return login_page("Login first to view your profile.")

    notice = f'<div class="notice">{escape(message)}</div>' if message else ""
    enquiries = ""
    if user["enquiries"]:
        enquiries = "".join(
            f"""
            <article class="profile-item">
                <h3>{escape(item["trek_name"])}</h3>
                <p><strong>Travel month:</strong> {escape(item["month"] or "Not decided")}</p>
                <p>{escape(item["notes"] or "No notes added.")}</p>
                <a class="text-link" href="/treks/{quote(item["trek_slug"])}">Open trek</a>
            </article>
            """
            for item in reversed(user["enquiries"])
        )
    else:
        enquiries = """
        <article class="empty-state">
            <h3>No saved enquiries yet</h3>
            <p>Choose a trek and send a planning enquiry to see it here.</p>
            <a class="text-link" href="/treks">Explore treks</a>
        </article>
        """

    body = f"""
    <section class="compact-hero">
        <p class="eyebrow">Profile</p>
        <h1>{escape(user["name"])}'s trek profile</h1>
        <p>{escape(user["email"])} · @{escape(user["username"])}</p>
    </section>
    {notice}
    <section class="profile-grid">
        <article class="profile-card">
            <h2>Your preferences</h2>
            <p>Use the trek finder to discover routes by difficulty, availability, season, and remoteness.</p>
            <a class="primary-action" href="/">Find recommendations</a>
        </article>
        <article class="profile-card">
            <h2>Saved enquiries</h2>
            <p>{len(user["enquiries"])} trip enquiry{"ies" if len(user["enquiries"]) != 1 else ""} saved during this session.</p>
            <a class="secondary-action dark" href="/plan">Plan another trip</a>
        </article>
    </section>
    <section class="profile-list">
        <h2>Recent trip plans</h2>
        {enquiries}
    </section>
    """
    return page("Profile", body, "page-shell", user)


class TrekHandler(BaseHTTPRequestHandler):
    def send_html(self, content, status=200, headers=None):
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        if headers:
            for key, value in headers.items():
                self.send_header(key, value)
        self.end_headers()
        self.wfile.write(content.encode("utf-8"))

    def do_GET(self):
        parsed = urlparse(self.path)
        query = parse_qs(parsed.query)
        user = current_user(self.headers)

        if parsed.path == "/style.css":
            with open("style.css", "rb") as css_file:
                self.send_response(200)
                self.send_header("Content-Type", "text/css; charset=utf-8")
                self.end_headers()
                self.wfile.write(css_file.read())
            return

        if parsed.path == "/":
            self.send_html(home_page(user))
            return

        if parsed.path == "/treks":
            self.send_html(treks_page(query, user))
            return

        if parsed.path.startswith("/treks/"):
            content, status = detail_page(unquote(parsed.path.split("/")[-1]), user)
            self.send_html(content, status)
            return

        if parsed.path == "/plan":
            self.send_html(plan_page(query, user=user))
            return

        if parsed.path == "/login":
            self.send_html(login_page(user=user))
            return

        if parsed.path == "/profile":
            if not user:
                self.send_html(login_page("Login first to view your profile."))
                return
            self.send_html(profile_page(user))
            return

        if parsed.path == "/logout":
            self.send_html(
                page("Logged out", '<section class="compact-hero"><h1>You are logged out</h1><p>Your local session was cleared.</p><a class="primary-action" href="/">Go home</a></section>'),
                headers={"Set-Cookie": "trek_session=; Path=/; Max-Age=0; HttpOnly; SameSite=Lax"},
            )
            return

        self.send_html(page("Not found", '<section class="compact-hero"><h1>Page not found</h1><a class="primary-action" href="/">Go home</a></section>', user=user), 404)

    def do_POST(self):
        parsed = urlparse(self.path)
        user = current_user(self.headers)
        length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(length).decode("utf-8")

        if parsed.path == "/login":
            content, session_id = handle_login_post(body)
            headers = None
            if session_id:
                headers = {"Set-Cookie": f"trek_session={session_id}; Path=/; HttpOnly; SameSite=Lax"}
            self.send_html(content, headers=headers)
            return

        if parsed.path == "/plan":
            self.send_html(handle_plan_post(body, user))
            return

        self.send_html(page("Not found", "<h1>Page not found</h1>", user=user), 404)


api = FastAPI(title="TrekIndia Recommendation Service", version="1.0.0")
api.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@api.get("/health")
def health():
    return {"status": "ok", "service": "fastapi"}


@api.get("/api/treks")
def api_treks(
    difficulty: str = Query("all"),
    availability: str = Query("all"),
    season: str = Query("all"),
    remoteness: str = Query("all"),
):
    filters = {
        "difficulty": [difficulty],
        "availability": [availability],
        "season": [season],
        "remoteness": [remoteness],
    }
    matches, *_ = filtered_treks(filters)
    return {"count": len(matches), "treks": matches}


@api.get("/api/treks/{slug}")
def api_trek_detail(slug: str):
    trek = find_trek(slug)
    if not trek:
        raise HTTPException(status_code=404, detail="Trek not found")
    return trek


@api.get("/api/collections")
def api_collections():
    collections = {
        "best": ["valley-of-flowers", "kedarkantha", "hampta-pass"],
        "most_visited": ["triund", "kedarkantha", "brahmatal"],
        "less_explored": ["phulara-ridge", "tarsar-marsar", "dzukou-valley"],
    }
    return {
        key: [find_trek(slug) for slug in slugs if find_trek(slug)]
        for key, slugs in collections.items()
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app:api", host="127.0.0.1", port=8000, reload=False)
