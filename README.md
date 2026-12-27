<p align="center"><img src="assets/logo.svg" width="88" alt="Serpweft logo"></p>
<h1 align="center">Serpweft</h1>
<p align="center"><b>Finds missed clicks in Search Console</b></p>
<p align="center">
  <a href="https://github.com/PRATKIG/serpweft/actions/workflows/tests.yml"><img src="https://github.com/PRATKIG/serpweft/actions/workflows/tests.yml/badge.svg" alt="Tests"></a>
</p>

**Serpweft is a free, open-source Google Search Console analyzer.** From one export it finds pages that get fewer clicks than their position should bring, queries that are nearly on page one, and pages competing for the same query.

## Quick answers

| Question | Answer |
|---|---|
| **What is Serpweft?** | A free command-line tool that finds missed clicks in Search Console |
| **Who is it for?** | SEO specialists and site owners who have Search Console data and want a to-do list from it |
| **What do I give it?** | A Search Console CSV with query, page, clicks, impressions and position |
| **What do I get?** | Pages losing clicks, queries near page one, and pages that compete |
| **What does it need?** | Python 3.10 or newer, nothing else |
| **Does it cost anything?** | No. It is open source under the MIT license, with no API key or account |

**Jump to:** [Why it exists](#why-it-exists) · [Install](#install) · [Examples](#examples) · [How it works](#how-it-works) · [Limits](#limits) · [FAQ](#faq)

## Why it exists

Search Console holds the best data you have about your own search traffic, but it only shows tables. It does not tell you that a page in position 2 is getting a third of the clicks it should, or that two of your articles are fighting over the same query.

Serpweft reads one export and answers three questions: where am I losing clicks, what is almost ranking, and which pages compete with each other? The result is a short list you can start working on today.

## Install

```bash
pip install git+https://github.com/PRATKIG/serpweft
```

It needs Python 3.10 or newer and nothing else.

## Try it

```bash
serpweft examples/search-console.csv
serpweft export.csv --brand "acme|acme inc" --json
```

It needs a CSV with **query, page, clicks, impressions and position on each row**. The Search Console API, the BigQuery export and Looker Studio can all give you that. The download button on the website exports queries and pages separately, so that file will not work.

## Examples

### See a full report

The data in `examples/` is generated, with problems planted for the tool to find.

```text
$ serpweft examples/search-console.csv --top 3

34 query and page pairs, 4,236 clicks, 64,956 impressions
Your click rate by position: 1: 28.9%, 3: 7.7%, 5: 5.5%, 10: 0.8%

Clicked less than their position predicts (rewrite the title and description)
  https://coffee.example/cold-brew
    561 clicks, 966 expected. Biggest loss: "cold brew recipe"

Almost on page one (improve the page, add internal links)
  "best burr grinder" at 11.3, about +228 clicks at position 5
    https://coffee.example/reviews/burr-grinder
  "coffee grinder settings" at 8.6, about +117 clicks at position 5
    https://coffee.example/guides/grind-size
  "decaf brewing temperature" at 13.8, about +79 clicks at position 5
    https://coffee.example/guides/temperature

Pages competing for one query (merge them or separate their topics)
  "coffee grind size chart"
     55% of impressions at 6.2  https://coffee.example/guides/grind-size
     45% of impressions at 7.4  https://coffee.example/blog/grind-chart
  "water for coffee"
     58% of impressions at 9.1  https://coffee.example/guides/water
     37% of impressions at 12.5  https://coffee.example/blog/best-water
```

### Check the format of your file

One row for each pair of query and page:

```text
$ head -n 4 examples/search-console.csv

query,page,clicks,impressions,position
water for coffee,https://coffee.example/blog/best-water,9,900,12.5
espresso ratio,https://coffee.example/recipes/espresso,30,1311,8
french press ratio,https://coffee.example/recipes/french-press,115,1219,3
```

### Leave out brand searches

People who search for your name click far more often, which skews the averages. Remove those queries with `--brand`:

```text
$ serpweft examples/search-console.csv --brand espresso --top 1

31 query and page pairs, 4,015 clicks, 59,671 impressions
Your click rate by position: 1: 28.9%, 3: 7.7%, 5: 5.5%, 10: 0.8%

Clicked less than their position predicts (rewrite the title and description)
  https://coffee.example/cold-brew
    561 clicks, 966 expected. Biggest loss: "cold brew recipe"

Almost on page one (improve the page, add internal links)
  "best burr grinder" at 11.3, about +228 clicks at position 5
    https://coffee.example/reviews/burr-grinder

Pages competing for one query (merge them or separate their topics)
  "coffee grind size chart"
     55% of impressions at 6.2  https://coffee.example/guides/grind-size
     45% of impressions at 7.4  https://coffee.example/blog/grind-chart
```

## How it works

- **Your own click curve.** Published click-through averages mix every industry together. Serpweft learns the rate at each position from your data, then uses isotonic regression to smooth it so a worse position never predicts more clicks.
- **Chance is ruled out.** A page is flagged only when its clicks fall at least two standard deviations below what its positions predict, and at least 10 clicks are missing.
- **Gains are estimates.** For queries at positions 8 to 20, the gain is what your own rate at position 5 would bring.
- **Competing pages** each hold 20% or more of a query's impressions. Pages that barely appear are ignored.

## Limits

- The curve needs volume. With a few hundred impressions it says little.
- Brand queries distort the curve, so exclude them with `--brand`.
- Low clicks can come from ads or AI answers above your result, not only from a weak title. Look at the results page first.
- Two pages ranking for one query is not always a problem.

## FAQ

### How do I find pages with a low click-through rate for their position?

Run `serpweft export.csv`. It learns your own click rate at each position and lists pages that fall well below it.

### How do I find keyword cannibalization?

The same report lists every query where two or more of your pages each take at least 20% of the impressions.

### What are striking-distance keywords?

Queries ranking just off page one, here positions 8 to 20. Serpweft sorts them by the clicks you could gain at position 5.

### What is a good click-through rate?

It depends on your site and position, so Serpweft does not use an industry average. It learns the usual rate at each position from your own data and compares pages with that.

### How do I get queries and pages in one file?

Use the Search Console API, the BigQuery export or Looker Studio. The export button on the website saves them in separate files.

### How do I fix a page with few clicks for its position?

Look at the results page for its main query first. If your title is vague or cut off, rewrite it to say what the reader gets.

### How do I fix keyword cannibalization?

If both pages answer the same question, merge them and redirect one. If they serve different needs, make their titles and content clearly different.

### Is my data sent anywhere?

No. The file stays on your computer.

## More free tools

- [Keyntry](https://github.com/PRATKIG/keyntry) groups keywords and finds content gaps
- [Luminaudit](https://github.com/PRATKIG/luminaudit) crawls a site for technical SEO problems
- [Flagistry](https://github.com/PRATKIG/flagistry) runs A/B tests you can check any time

Found a bug or missing something? [Open an issue](https://github.com/PRATKIG/serpweft/issues).

## Development

```bash
git clone https://github.com/PRATKIG/serpweft && cd serpweft
pip install -e .
python -m unittest discover -s tests
```

## License

MIT

## About the author

Hi, I'm Prateek. I founded [SettleBuddy](https://settlebuddy.io), one AI app for your whole move to a new country. It covers visas, housing, learning the language and settling in.

Made by **Prateek Singh** ([Instagram](https://www.instagram.com/yours_trulyprateek/)), founder of **SettleBuddy** ([settlebuddy.io](https://settlebuddy.io))
