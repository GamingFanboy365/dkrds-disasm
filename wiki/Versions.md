# Versions

Diddy Kong Racing DS came out in two retail versions, one for North America and one for Europe (which was also sold
in Australia). Besides those, two odd builds survive: a short video demo that was beamed to players' consoles from
DS Download Station kiosks, and an early "TEST CAR" program from May 2004, long before the game was finished. All
four are covered by the disassembly behind this wiki.

| | |
|---|---|
| Type | Release history |
| Retail versions | USA (`AWDE`), Europe (`AWDP`) |
| Other builds | Download Station video demo; May 2004 "TEST CAR" prototype |
| Not released | Japan (a placeholder Japanese text table exists) |
| Asset IDs | text tables `0x030A`-`0x030F` |

## In the game

### North America (USA)

The first release, on 5 February 2007. It is English only. The game data still carries complete French, German,
Italian and Spanish text, but the American version never loads it and has no language option.

### Europe

Released on 20 April 2007 (Australia got the game the day before). It is the same game in five languages:
English, French, German, Italian and Spanish. The game starts in your DS's language if it is one of the five, and
otherwise in English; a Language setting lets you change it at any time. Track names, menus, story subtitles and
even the race words ("Go!", "Final Lap", "Wrong Way") are translated. See
[Options and saving](Options_and_saving.md).

Beyond the text, the European version quietly fixes or touches up a few things:

- [Walrus Cove](Walrus_Cove.md): some invisible walls along one stretch were raised, probably to stop racers
  getting over them.
- [Snowball Valley](Snowball_Valley.md): one part of the course at its east end was remodelled.
- [Boulder Canyon](Boulder_Canyon.md): the computer racers got new speed limits and a slightly different route on
  one stretch of the river.
- [Thunder Cove](Thunder_Cove.md): the track's world model is a slightly different build.
- The hubs of [Dino Domain](Dino_Domain.md), [Snowflake Mountain](Snowflake_Mountain.md) and
  [Sherbet Island](Sherbet_Island.md) have a few different textures, and in Dino Domain the exit doors and the trophy
  race entrance were nudged.

Everything else (tracks, prices, balloon counts, character stats) is the same in both versions.

### The Japanese version that never was

Diddy Kong Racing DS was never released in Japan, but both versions leave room for Japanese in their list of
languages, and the European cartridge contains a Japanese text table. It is mostly filler: hundreds of strings are
just a repeated placeholder character, and others are English words with a "J" in front. The parts that are really
Japanese are the language prompt, the track, arena and character names and the Wi-Fi messages, and the track names
are the ones the N64 game used in Japan (Ancient Lake is "Sunshine Lake", Frosty Village is "Christmas Village").
See [Unused content](Unused_content.md).

### Download Station video demo

DS Download Station was a kiosk service in shops that sent demos to visitors' consoles over the air. The Diddy Kong
Racing DS entry, titled "Diddy Kong Racing DS Movie", is not a playable demo at all: it is a 33-second video. The
top screen shows a race from behind the racer (a race on the water, with "LAP 1/3" on screen) and the bottom screen
shows the matching overhead track map, both played together with one soundtrack. An "ACTIMAGINE video codec" logo
flashes up on the bottom screen at one point.

### The May 2004 prototype

A very early build called "TEST CAR" survives, dated 28 May 2004. It is a tech test, not a game: a Diddy Kong kart
model driving around a small test course. See [Prerelease](Prerelease.md).

### What this wiki covers

All four builds are fully disassembled and rebuild byte for byte. The wiki describes the USA version unless it says
otherwise; European differences are noted where they exist.

## Technical details

For ROM hackers and the curious (full details in [`versions.md`](../docs/versions.md)):

| Build | Title / code | ARM9 | Overlays | Files |
|---|---|---|---|---|
| USA | `DKRACINGDS` / `AWDE` | 0xA6298 bytes | 8 | 151 |
| Europe | `DKRACINGDS` / `AWDP` | 0xA8FB8 bytes | 8 | 151 |
| Video demo | `NINTENDO` / `NTRJ` | 0x2480F8 bytes | none | none |
| Prototype | "TEST CAR" (IS-NITRO debugger image) | 0x5D994 bytes at `0x02004000` | none | none |

- **USA vs Europe.** Same 151 files with the same names, but only 15 are byte-identical. `assets.bin` grows from
  17,143,984 to 17,574,992 bytes (2,247 to 2,305 assets), mostly extra language data; almost every `.lev` manifest lists a few more asset IDs. The ARM9 grows by 0x2D20 bytes; overlays 0-4 and
  7 grow slightly, while 5 (Wi-Fi) and 6 keep their size. The ARM7 differs only in the SDK build number
  (`0x03027530` USA, `0x03027531` EUR). Both builds pass the game code `AWDE` to `DWC_CreateUserData`.
- **Languages.** `Text_Get` picks from six tables listed in ARM9 (`0x02095D00`): `0x030A` English, `0x030B` French,
  `0x030C` German, `0x030D` Italian, `0x030E` Spanish, `0x030F` Japanese. USA contains `0x030B`-`0x030E` but no
  manifest lists them; EUR loads the five European tables and holds an unlisted `0x030F`. `Game_SetRegionId` sets
  region 1 (USA) or 2 (EUR); `Game_InitLanguage` maps the firmware language in EUR.
- **Level changes in EUR.** Walrus Cove world `0x0320` (19 invisible-wall vertices raised), Snowball Valley world
  segment 10, Boulder Canyon placements (hovercraft AI speed caps added, nodes moved), Thunder Cove world `0x0E0A`
  (232,762 bytes unpacked against 231,922), hub textures (Dino Domain 8, 15, 16, 22; Snowflake Mountain 13, 16, 17,
  28; Sherbet Island 19, 20, 24, 28, 29, 31, 33, 34) and the Dino Domain exit door pair and Trophy Race entrance.
  See the track and world pages for details.
- **Video demo.** A multiboot image signed for Download Play. The ARM9 holds an Actimagine VX player and two video
  streams (`0x02008DE4` and `0x0216F770`), 493 frames each at 256x192 and 14.985 fps, with stereo 32 kHz audio.
  The bottom-screen stream carries an identical, never-played copy of the soundtrack. Decoder and exporter:
  `tools/vx.py`, `tools/vxdecode.py`, `tools/demo_export.py`. Format in
  [`formats.md`](../docs/formats.md#demo-embedded-video-vx-stream----documented).
- **Prototype.** `NitroDefault.bin`, an IS-NITRO debugger image whose header holds only the ARM9/ARM7 load
  information; no filesystem, the car and track are linked into the ARM9. Exporter: `tools/proto_export.py`.
- Middleware in both retail builds: `DWC 1.2.30006.061019.2254_DWC_1_2_PLUS6` (built 19 October 2006) and
  `WiFi 1.3.20100.0610230334`.

## See also

- [Diddy Kong Racing DS](Diddy_Kong_Racing_DS.md), [Prerelease](Prerelease.md), [Unused content](Unused_content.md)
- [Options and saving](Options_and_saving.md) (language settings)
