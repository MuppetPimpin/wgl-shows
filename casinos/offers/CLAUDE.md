# casinos/offers/: current offers and players-club rewards, one file per casino

Each casino has ONE bot (a weekly scheduled task) whose only job is its own file here. The bot never edits another
casino's file, `../events.json`, `../tm.json` (Ticketmaster, built daily by a GitHub Action) or anything else in this repo.
The WGL casino review pages read these files from
`https://cdn.jsdelivr.net/gh/MuppetPimpin/wgl-shows@main/casinos/offers/<slug>.json` and hide anything whose
`end_date` has passed, so an expired offer never shows even between runs.

| File | Casino | Official site (start here; only this site counts as a source) |
|---|---|---|
| `hard-rock.json` | Hard Rock Hotel & Casino Biloxi | hrhcbiloxi.com (promotions.aspx, calendar-of-events.aspx; Hard Rock Live show dates also come from tm.json) |
| `beau-rivage.json` | Beau Rivage Resort & Casino, Biloxi | beaurivage.com (redirects to the MGM site; it may block automated readers: if it does after 3 tries, keep the file as is and say so) |
| `ip.json` | IP Casino Resort Spa, Biloxi | ipbiloxi.boydgaming.com |
| `boomtown.json` | Boomtown Casino Biloxi | boomtownbiloxi.com |
| `golden-nugget.json` | Golden Nugget Biloxi | goldennugget.com (Biloxi pages) |
| `wind-creek-atmore.json` | Wind Creek Casino & Hotel, Atmore, AL | windcreek.com/atmore |

If the official site has moved, follow the casino's own redirect; never use a look-alike or third-party site as a source.

## The one rule: no source, no listing

Every offer and every rewards fact needs a `source`: the casino's OWN page that states it, opened this run.
Coupon blogs, casino-review sites, Reddit, Facebook and news articles are leads only. A wrong offer is worse than a
missing one. If the casino's site won't load after 3 tries, keep the file as it is (only drop entries whose end_date
has passed) and say so in the summary.

## What goes in

- `offers`: promotions open to the public or to any players-club member, with what the casino's page says about
  dates. Kinds, exactly one of: `Free Play`, `Drawing`, `Giveaway`, `Dining`, `Hotel`, `Tournament`, `Bus/Travel`,
  `Promotion`. Up to 12.
  - Dated offers: `start_date` / `end_date` as printed. Recurring weekly offers ("Tuesdays in January"): `days`
    ("Tuesdays"), and `end_date` = the last date the page states (or "" if the page gives none and says it's ongoing).
  - `who`: "Everyone", "New members", "All members", or the tier the page names. Tier-only offers are allowed but
    keep `who` exact.
  - Leave out: anything with no stated terms you can quote, invite-only/host offers, mailer-only offers, sports betting
    promos, and anything that needs an out-of-state or online-casino signup.
- `rewards`: the players club as the casino's own page describes it: `name`, `join` (how to sign up, free or not),
  `new_member` (sign-up bonus exactly as stated, or ""), `how_it_works` (one or two sentences), `tiers` (names only),
  `url`, `source`.
- `dining`: up to 5 restaurants or buffets on property with the casino's own page as `source`: `name`, `type`
  (buffet, steakhouse, cafe...), `note` (one fact: hours, a special, or ""), `url`.
- `highlights`: up to 4 short facts a review page can use (hotel rooms count, pool, spa, beach access, distance
  facts the casino states), each with `source`.

## Run steps (every run)

1. Read this file and your casino's JSON. Today = America/Chicago date.
2. Drop every offer whose `end_date` has passed.
3. Re-open each remaining offer's `source`. Gone from the page, or terms changed → remove or update it.
4. Look for new offers on the casino's promotions, players-club, dining and hotel-offer pages. Add what qualifies.
5. Re-check `rewards`, `dining` and `highlights` against their sources; fix what changed.
6. Set `updated` to today and `checked` on every entry you confirmed this run. Validate:
   `python3 -m json.tool casinos/offers/<slug>.json`
7. Commit only your casino's file ("Offers <slug> YYYY-MM-DD: +2 / -1 / 5 rechecked"), push, confirm origin/main has
   it, then purge: `curl -s https://purge.jsdelivr.net/gh/MuppetPimpin/wgl-shows@main/casinos/offers/<slug>.json`

## Writing style

Neutral and factual: report the offer, never sell it. No hype words, no "best", no commentary on the casino. American
spelling. Never invent amounts, dates or fine print; quote numbers exactly as printed. Never mention Okaloosa County's
text-alert service. Gambling note: never encourage gambling or imply winnings; offers are listed as facts.

## Format

```json
{
  "casino": "hard-rock",
  "name": "Hard Rock Hotel & Casino Biloxi",
  "updated": "YYYY-MM-DD",
  "offers": [
    {"kind": "Drawing", "title": "", "detail": "", "who": "All members", "days": "", "start_date": "", "end_date": "",
     "url": "https://...", "source": "https://...", "checked": "YYYY-MM-DD"}
  ],
  "rewards": {"name": "", "join": "", "new_member": "", "how_it_works": "", "tiers": [], "url": "", "source": "", "checked": ""},
  "dining": [{"name": "", "type": "", "note": "", "url": "", "source": "", "checked": ""}],
  "highlights": [{"fact": "", "source": "", "checked": ""}]
}
```
Every link starts with `https://`. Dates are `YYYY-MM-DD`.
