# One Earth

**What did the rest of the world learn in school?**

[**Open One Earth →**](https://bertiejim.github.io/textbook-allover-world/) · [Take the 10-question quiz](https://bertiejim.github.io/textbook-allover-world/quiz.html) · [Browse the world timeline](https://bertiejim.github.io/textbook-allover-world/#timeline)

One Earth puts history and literature lessons from 13 countries side by side. Read a passage in its original language, compare translations, and follow the citation back to the book. You can start in your browser without an account.

[English](https://bertiejim.github.io/textbook-allover-world/?lang=en) · [中文](https://bertiejim.github.io/textbook-allover-world/?lang=zh) · [日本語](https://bertiejim.github.io/textbook-allover-world/?lang=ja) · [Français](https://bertiejim.github.io/textbook-allover-world/?lang=fr) · [Español](https://bertiejim.github.io/textbook-allover-world/?lang=es)

## What happened on 29 May 1453?

A Greek history book tells the story of the fall of Constantinople. A Turkish book describes the conquest of Istanbul. We expected the different names. What surprised us was finding versions of the same saying in both books.

[![Greek and Turkish textbook passages in English translation. Both compare an Ottoman turban with a Latin hat. Open all 18 accounts of 1453.](viz/one-earth-1453.png)](https://bertiejim.github.io/textbook-allover-world/tellings.html#k=fall-of-constantinople)

[Read all 18 accounts of 1453](https://bertiejim.github.io/textbook-allover-world/tellings.html#k=fall-of-constantinople) · [Greek source record](data/extracted/gr/gr-b-lyk-kef4-latinokratia-palaiologoi.json#L206) · [Turkish source record](data/extracted/tr/tr-t10-dunya-gucu-osmanli-1.json#L31)

## Try another question

- [What can King Midas and the Buddha have in common?](https://bertiejim.github.io/textbook-allover-world/tellings.html#k=refusing-gold) Follow a theme across stories from different places and centuries.
- [Who appears in more than one country's lessons?](https://bertiejim.github.io/textbook-allover-world/figures.html) Look up a person and compare how the books introduce them.
- [Which stories move you?](https://bertiejim.github.io/textbook-allover-world/quiz.html) Make ten choices and see which books emphasize similar themes. Play again for a different set of passages.

## Inside the collection

The current reader contains **3,732 records**, **3,667 quotations** and **150 shared events and themes**. One record represents one source’s account, so several records can describe the same event.

The collection covers China, Egypt, Ethiopia, France, Greece, India, Iran, Japan, Mexico, Russia, Singapore, Turkey and the United States. Sources include secondary-school textbooks, curricula and teaching materials. Each selection reflects a particular edition or lesson. Coverage varies by country and period.

We use language models to help extract and translate passages, and check records against their sources. Summaries, translations and theme labels reflect editorial choices. For research, check the cited edition and page or section. [Read the methodology](docs/METHODOLOGY.md) or [the original founding note](VISION.md).

## Run locally

The web app and its prepared data are in [viz/](viz/). With Git and Python 3 installed, run

```sh
git clone https://github.com/BertieJim/textbook-allover-world.git
cd textbook-allover-world
python3 -m http.server 8000 --bind 127.0.0.1 --directory viz
```

Open [localhost:8000](http://127.0.0.1:8000/). No build, database or API key is needed. The [Pages workflow](.github/workflows/pages.yml) publishes the static reader when its files change on `main`.

## Contribute

Found a translation we should revisit or a book we missed? [Open an issue](https://github.com/BertieJim/textbook-allover-world/issues/new) with the title, edition, page or section, and a source link if available. Please leave out scans and full chapters.

[Contribution guide](CONTRIBUTING.md) · [Source manifests](data/sources/) · [Event records](data/extracted/) · [Shared events and themes](data/global-events.json) · [Record schema](schema/event.schema.json)

## Reuse

The code uses the [MIT license](LICENSE). The curated dataset uses [CC BY 4.0](LICENSE-DATA.md). Textbook quotations remain under their publishers’ rights and are excluded from the dataset license. Keep citations with excerpts. See the [source notes](docs/RIGHTS.md).
