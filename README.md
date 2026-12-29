<p align="center"><img src="docs/banner.png" alt="valheim-interactive-map" width="100%"></p>

<p align="center"><a href="#english">🇬🇧 English</a> · <a href="#russian">🇷🇺 Русский</a></p>

<p align="center">
  <a href="https://github.com/play4cake/valheim-interactive-map/releases"><img src="https://img.shields.io/github/v/tag/play4cake/valheim-interactive-map?label=release&amp;style=flat-square&amp;color=7cc4ff&amp;labelColor=231b4a" alt="Release"></a>
  <a href="https://github.com/play4cake/valheim-interactive-map/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/play4cake/valheim-interactive-map/ci.yml?branch=main&amp;label=CI&amp;style=flat-square&amp;labelColor=231b4a" alt="CI"></a>
  <a href="LICENSE"><img src="https://img.shields.io/github/license/play4cake/valheim-interactive-map?style=flat-square&amp;color=a99be0&amp;labelColor=231b4a" alt="License: MIT"></a>
  <img src="docs/badges/valheim.svg" alt="Map of a Valheim world">
  <img src="docs/badges/one-page.svg" alt="One HTML file">
  <img src="docs/badges/python.svg" alt="Python 3, standard library only">
  <img src="docs/badges/read-only.svg" alt="The world is only read">
  <img src="docs/badges/languages.svg" alt="English and Russian">
</p>

<a id="contents"></a>

## 📖 Contents · Содержание

| 🇬🇧 English | 🇷🇺 Русский |
| --- | --- |
| [🗺️ valheim-interactive-map](#english) | [🗺️ valheim-interactive-map](#russian) |
| [✨ What it shows](#en-what-it-shows) | [✨ Что показывает](#ru-what-it-shows) |
| [👀 Try the demo](#en-demo) | [👀 Посмотреть демо](#ru-demo) |
| [📦 What you need](#en-what-you-need) | [📦 Что нужно](#ru-what-you-need) |
| [🚀 1. Export your world](#en-export) | [🚀 1. Выгрузить свой мир](#ru-export) |
| [🌐 2. Put the page online](#en-online) | [🌐 2. Выложить страницу](#ru-online) |
| [🔒 Safety](#en-safety) | [🔒 Безопасность](#ru-safety) |
| [❓ Problems](#en-problems) | [❓ Если что-то не так](#ru-problems) |
| [📄 License](#en-license) | [📄 Лицензия](#ru-license) |

<a id="english"></a>

# 🗺️ valheim-interactive-map

Your group has beaten Yagluth, and now everyone asks: **where is the Queen?** This is a map of your **Valheim** world in one web page. It shows every boss altar, every entrance to the Queen and every Smouldering Tomb, and how far they are from the start or from any place you choose.

A small Python script reads the world save and writes `data.json`. The page draws it. No mods, no game client, nothing is installed into the server.

<p align="center"><img src="docs/map-en.png" alt="The map: biomes, explored zones, boss altars and the way to the nearest Queen entrance" width="100%"></p>

> The world on the pictures is invented, it is the [demo](#en-demo) from this repo.

<a id="en-what-it-shows"></a>
## ✨ What it shows

- 🌍 the whole world: places coloured by biome, zones where players have been, the rest under fog
- 👑 all entrances to the Queen, sorted by distance, with the direction (163° SSE)
- 📍 measure from the start, from a Smouldering Tomb or from any place you tap
- ⚔️ boss altars, Hildir, Haldor, the Bog Witch, Infested Mines
- ✅ which bosses are defeated, from the world keys. Other keys are shown as they are in the save
- 📱 drag, wheel and two-finger zoom, so it works on a phone too
- 🇬🇧 🇷🇺 English and Russian, the language of the browser by default

<p align="center"><img src="docs/map-queen-en.png" alt="The map zoomed to the way from a Smouldering Tomb to the nearest entrance to the Queen: 5.3 km, 84° E" width="100%"><br><sub>The way from a Smouldering Tomb to the nearest Queen: the <b>To the Queen</b> button (demo world)</sub></p>

<details>
<summary>👑 Below the map: the list of entrances, bosses, world keys, the legend</summary>
<p align="center"><img src="docs/map-details-en.png" alt="The lower part of the page in the dark theme: distance to the Queen, five entrances, bosses, world keys, the legend" width="100%"></p>
</details>

<p align="center"><img src="docs/map-phone.png" alt="The same page on three phone screens: the whole world, the way to the Queen, the list of entrances" width="90%"><br><sub>On a phone, light and dark theme: the page follows the system</sub></p>

<a id="en-demo"></a>
## 👀 Try the demo

You need only Python 3:

```sh
git clone https://github.com/play4cake/valheim-interactive-map.git
cd valheim-interactive-map
python3 -m http.server 8000
```

Open <http://localhost:8000>. Add `?lang=ru` or `?lang=en` to switch the language.

The demo world is made by [tools/make-demo.py](tools/make-demo.py): the biomes come from noise, and the number of places of each kind is close to a real world.

<a id="en-what-you-need"></a>
## 📦 What you need

- a world in the current format: a folder `worlds_local/<world name>/` with `_main.*.db2` and `*.chunk` files
- the Valheim dedicated server files, because the script takes the names of places from them (one file, `SoftRef/manifest`)
- Python 3 on that machine. No packages to install
- any web server for the page (nginx, Caddy, Apache…), or none if only you look at it

No server yet? Here is one: [lgsm-valheim-dedicated-playfab-crossplay-vanila](https://github.com/play4cake/lgsm-valheim-dedicated-playfab-crossplay-vanila).

<p align="center"><img src="docs/how-it-works.png" alt="How it works: the world file and the manifest, vh-export.py, data.json, the page; the chunk files are never opened" width="100%"></p>

<a id="en-export"></a>
## 🚀 1. Export your world

Run it as the user of the server. With [LinuxGSM](https://linuxgsm.com) the paths are:

```sh
python3 tools/vh-export.py ~/.config/unity3d/IronGate/Valheim/worlds_local/MyWorld \
  --server-dir ~/serverfiles -o data.json
```

`--server-dir` is the folder with `valheim_server.x86_64`. You can give the file itself instead: `--manifest <server>/valheim_server_Data/StreamingAssets/SoftRef/manifest`. The script only reads the world and prints a short summary:

```text
world file _main.0123.db2: day ~64.3, 9276 locations of 93 types, 7616 explored zones (9.9 % of the map), 8 world keys
```

<p align="center"><img src="docs/terminal-export.svg" alt="Animated terminal: export of a world, the local web server, two clear errors" width="95%"><br><sub>The export and two errors (example data). A still frame: <a href="docs/terminal-export.png">terminal-export.png</a></sub></p>

The world name is not in `data.json`. Add `--name "My world"` if you want it on the page.

<details>
<summary>🔁 Update the map every 30 minutes</summary>

A line for `crontab -e` of the server user. The new file is written next to the old one and then replaced, so the page never reads half a file:

```text
*/30 * * * * cd ~/valheim-interactive-map && python3 tools/vh-export.py ~/.config/unity3d/IronGate/Valheim/worlds_local/MyWorld --server-dir ~/serverfiles -o /var/www/map/data.json.new && mv /var/www/map/data.json.new /var/www/map/data.json
```

The game saves the world every 30 minutes by default, so more often makes no sense.
</details>

<a id="en-online"></a>
## 🌐 2. Put the page online

Put `index.html` and your `data.json` into one folder of your web server. That's all: the page is one file, with no fonts or scripts from other sites.

- `?data=other-world.json` opens another file from the same folder, so one page can serve several worlds. Only plain file names work, other sites are never loaded
- the **Open data.json** button opens a file from your computer. It stays in the browser
- the page asks search engines not to index it (`noindex`). If the map is only for your group, put a password on it in your web server

<a id="en-safety"></a>
## 🔒 Safety

- **The map is a spoiler, and it shows where your players go.** Every boss and dungeon is on it, and the explored zones show where people have been, bases included. Publish it only where you want it to be.
- `vh-export.py` never writes to the world. It opens only `_main.*.db2`, the list of places and explored zones. The `*.chunk` files with buildings, items and players are not read, so nicknames and Steam IDs can't get into `data.json`.
- The page loads only `data.json` from its own site and sends nothing anywhere. Its Content-Security-Policy blocks all other addresses, and everything from `data.json` is shown as text, never as HTML.

<a id="en-problems"></a>
## ❓ Problems

- 📄 **"Could not load the map data"** when you open `index.html` as a file. Browsers don't let a local page read other files. Use a web server (`python3 -m http.server`) or the **Open data.json** button.
- 🗂️ **"old single-file world format"**. The script reads only the current format, a world folder with `_main.*.db2`. Worlds as `<name>.db` + `<name>.fwl` are not supported.
- ❔ **Places are named `hash123…` and have no markers.** The manifest is from another version of the game. Use the files of the same server that runs this world.
- 🌫️ **Almost everything is dark.** Dark zones are zones nobody has visited yet. The map shows what the server knows, not what the players have drawn on their own maps.

The save format was worked out on a LinuxGSM dedicated server (world version 42). The page is tested in Chrome.

Found a bug? Open an [issue](https://github.com/play4cake/valheim-interactive-map/issues). Don't attach your `data.json`, it shows where your players have been.

<a id="en-license"></a>
## 📄 License

[MIT](LICENSE). Not affiliated with Iron Gate or Coffee Stain.

<p align="right"><a href="#contents">⬆️ Contents</a></p>

---

<a id="russian"></a>

# 🗺️ valheim-interactive-map

Ваша группа победила Яглута, и теперь все спрашивают: **где Королева?** Это карта вашего мира **Valheim** на одной веб-странице. На ней все алтари боссов, все входы к Королеве и все тлеющие гробницы, и сколько до них идти от старта или от любого места.

Небольшой скрипт на Python читает сохранение мира и пишет `data.json`. Страница его рисует. Без модов и без игрового клиента, на сервер ничего ставить не надо.

<p align="center"><img src="docs/map-ru.png" alt="Карта: биомы, разведанные зоны, алтари боссов и путь до ближайшего входа к Королеве" width="100%"></p>

> Мир на картинках выдуман, это [демо](#ru-demo) из этого репозитория.

<a id="ru-what-it-shows"></a>
## ✨ Что показывает

- 🌍 весь мир: места раскрашены по биомам, зоны, где уже были игроки, остальное под туманом
- 👑 все входы к Королеве по расстоянию, с направлением (163° ЮЮВ)
- 📍 расстояние от старта, от тлеющей гробницы или от любого места, куда нажали
- ⚔️ алтари боссов, Хильдир, Хальдор, Болотная ведьма, заражённые рудники
- ✅ какие боссы убиты, по ключам мира. Остальные ключи показаны как есть в сохранении
- 📱 карту можно тянуть и приближать колёсиком или двумя пальцами, на телефоне тоже
- 🇷🇺 🇬🇧 русский и английский, по умолчанию язык браузера

<p align="center"><img src="docs/map-queen-ru.png" alt="Карта приближена: путь от тлеющей гробницы до ближайшего входа к Королеве, 5,3 км, 84° В" width="100%"><br><sub>Путь от тлеющей гробницы до ближайшей Королевы: кнопка <b>К Королеве</b> (демо-мир)</sub></p>

<details>
<summary>👑 Под картой: список входов, боссы, ключи мира, как читать карту</summary>
<p align="center"><img src="docs/map-details-ru.png" alt="Нижняя часть страницы в тёмной теме: расстояние до Королевы, пять входов, боссы, ключи мира, легенда" width="100%"></p>
</details>

<p align="center"><img src="docs/map-phone.png" alt="Та же страница на трёх экранах телефона: весь мир, путь к Королеве, список входов" width="90%"><br><sub>На телефоне, светлая и тёмная тема: как в системе</sub></p>

<a id="ru-demo"></a>
## 👀 Посмотреть демо

Нужен только Python 3:

```sh
git clone https://github.com/play4cake/valheim-interactive-map.git
cd valheim-interactive-map
python3 -m http.server 8000
```

Откройте <http://localhost:8000>. Язык можно выбрать, добавив `?lang=ru` или `?lang=en`.

Демо-мир делает [tools/make-demo.py](tools/make-demo.py): биомы получаются из шума, а число мест каждого вида близко к настоящему миру.

<a id="ru-what-you-need"></a>
## 📦 Что нужно

- мир в нынешнем формате: папка `worlds_local/<имя мира>/` с файлами `_main.*.db2` и `*.chunk`
- файлы выделенного сервера Valheim: из них скрипт берёт названия мест (один файл, `SoftRef/manifest`)
- Python 3 на этой машине. Ставить ничего не надо
- любой веб-сервер для страницы (nginx, Caddy, Apache…) или никакого, если смотрите только вы

Сервера ещё нет? Вот готовый: [lgsm-valheim-dedicated-playfab-crossplay-vanila](https://github.com/play4cake/lgsm-valheim-dedicated-playfab-crossplay-vanila).

<p align="center"><img src="docs/how-it-works.png" alt="Как работает: файл мира и манифест, vh-export.py, data.json, страница; файлы chunk не открываются" width="100%"><br><sub>Схема (подписи на английском)</sub></p>

<a id="ru-export"></a>
## 🚀 1. Выгрузить свой мир

Запускайте от пользователя сервера. С [LinuxGSM](https://linuxgsm.com) пути такие:

```sh
python3 tools/vh-export.py ~/.config/unity3d/IronGate/Valheim/worlds_local/MyWorld \
  --server-dir ~/serverfiles -o data.json
```

`--server-dir` — папка, где лежит `valheim_server.x86_64`. Можно указать сам файл: `--manifest <сервер>/valheim_server_Data/StreamingAssets/SoftRef/manifest`. Скрипт только читает мир и пишет короткую сводку:

```text
world file _main.0123.db2: day ~64.3, 9276 locations of 93 types, 7616 explored zones (9.9 % of the map), 8 world keys
```

<p align="center"><img src="docs/terminal-export.svg" alt="Анимированный терминал: выгрузка мира, локальный веб-сервер, две понятные ошибки" width="95%"><br><sub>Выгрузка и две ошибки (данные вымышленные). Статичный кадр: <a href="docs/terminal-export.png">terminal-export.png</a></sub></p>

Имени мира в `data.json` нет. Добавьте `--name "Мой мир"`, если хотите видеть его на странице.

<details>
<summary>🔁 Обновлять карту каждые 30 минут</summary>

Строка для `crontab -e` пользователя сервера. Новый файл пишется рядом со старым и потом подменяет его, так что страница никогда не прочитает половину файла:

```text
*/30 * * * * cd ~/valheim-interactive-map && python3 tools/vh-export.py ~/.config/unity3d/IronGate/Valheim/worlds_local/MyWorld --server-dir ~/serverfiles -o /var/www/map/data.json.new && mv /var/www/map/data.json.new /var/www/map/data.json
```

Игра по умолчанию сохраняет мир раз в 30 минут, чаще смысла нет.
</details>

<a id="ru-online"></a>
## 🌐 2. Выложить страницу

Положите `index.html` и свой `data.json` в одну папку веб-сервера. Это всё: страница — один файл, без шрифтов и скриптов с других сайтов.

- `?data=other-world.json` открывает другой файл из той же папки, так одна страница может показывать несколько миров. Работают только простые имена файлов, с других сайтов ничего не загружается
- кнопка **Открыть data.json** открывает файл с вашего компьютера. Он остаётся в браузере
- страница просит поисковики её не индексировать (`noindex`). Если карта только для вашей группы, закройте её паролем в веб-сервере

<a id="ru-safety"></a>
## 🔒 Безопасность

- **Карта — спойлер, и она показывает, куда ходят ваши игроки.** На ней все боссы и подземелья, а разведанные зоны показывают, где люди были, в том числе их базы. Выкладывайте её только туда, где ей место.
- `vh-export.py` никогда не пишет в мир. Он открывает только `_main.*.db2` — список мест и разведанных зон. Файлы `*.chunk` с постройками, вещами и игроками не читаются, поэтому ники и Steam ID в `data.json` попасть не могут.
- Страница загружает только `data.json` со своего сайта и ничего никуда не отправляет. Её Content-Security-Policy запрещает все остальные адреса, а всё из `data.json` выводится как текст, а не как HTML.

<a id="ru-problems"></a>
## ❓ Если что-то не так

- 📄 **«Не удалось загрузить данные карты»**, когда `index.html` открыт как файл. Браузеры не дают локальной странице читать другие файлы. Используйте веб-сервер (`python3 -m http.server`) или кнопку **Открыть data.json**.
- 🗂️ **«old single-file world format»**. Скрипт читает только нынешний формат — папку мира с `_main.*.db2`. Миры в виде `<имя>.db` + `<имя>.fwl` не поддерживаются.
- ❔ **Места называются `hash123…` и без отметок.** Манифест от другой версии игры. Берите файлы того же сервера, на котором работает этот мир.
- 🌫️ **Почти всё тёмное.** Тёмные зоны — там, где ещё никто не был. Карта показывает то, что знает сервер, а не то, что игроки нарисовали на своих картах.

Формат сохранения разобран на выделенном сервере LinuxGSM (версия мира 42). Страница проверена в Chrome.

Нашли ошибку? Создайте [issue](https://github.com/play4cake/valheim-interactive-map/issues). Не прикладывайте свой `data.json`: по нему видно, где были ваши игроки.

<a id="ru-license"></a>
## 📄 Лицензия

[MIT](LICENSE). Проект не связан с Iron Gate и Coffee Stain.

<p align="right"><a href="#contents">⬆️ Содержание</a></p>
