# Where to buy (Canada)

Prices in CAD, checked 19 Dec 2026 — treat them as a guide, stock and prices
move. Links are plain product/category pages, no affiliate anything.

The plan: **one RobotShop.ca order** for the board and battery (they're in
Quebec, ship from Canada, and will ship a LiPo — DigiKey won't air-ship
batteries), and **one Amazon.ca order** for the chunky stuff. DigiKey.ca is a
good alternative for the board and buttons if you're already ordering there.

## 1. The board — Seeed XIAO nRF52840

| Where | Price | Notes |
|---|---|---|
| [RobotShop.ca — Seeed Studio XIAO nRF52840](https://ca.robotshop.com/products/seeedstudio-seeed-studio-xiao-nrf52840) | **$14.21** | In stock (small count). Ships from Canada. The Sense version is $24.03 with more stock — both run the same firmware. |
| [DigiKey.ca — 102010448 (XIAO nRF52840)](https://www.digikey.ca/en/products/detail/seeed-technology-co-ltd/102010448/16652893) | ~$16.43 | Deep stock, CAD pricing, duties prepaid. |

## 2. The battery — 3.7 V LiPo, 500–1000 mAh, protected

| Where | Price | Notes |
|---|---|---|
| [RobotShop.ca — 3.7 V 1000 mAh LiPo (for MakeBlock mBot)](https://ca.robotshop.com/products/37v-1000mah-5c-lipo-battery-makeblock-mbot) | **$10.01** | In stock. ~50 × 34 × 8.5 mm — fits the bay with room to spare. Comes with a JST plug; **check polarity** and see the connector note below. |
| [pishop.ca — Adafruit 500 mAh LiPo with JST-PH](https://www.pishop.ca/product/lithium-ion-polymer-battery-3-7v-500mah/) | $13.95 | Protected cell, well known. Was out of stock when checked. |
| Adafruit 1578 (500 mAh, protected) at DigiKey.ca | ~$10 | Listed but flagged "air shipments of this product are unavailable" — may be ground-only / unavailable to Canada. Buy the battery at RobotShop. |

**Connector note.** The XIAO nRF52840's battery socket is a small **2-pin
1.25 mm** (JST-1.25 / MX1.25 style), while almost every hobby LiPo — the mBot
pack, the Adafruit packs — comes with the bigger **JST-PH 2.0** plug. Don't
hunt for a 1.25 mm plug: snip the battery's plug off with 10 mm of wire left on,
and solder the wires straight to the **BAT+** and **BAT−** pads on the underside
of the XIAO (red = BAT+, black = BAT−). Never solder directly to the battery's
tabs — always to its own leads.

## 3. Three 60 mm arcade buttons with microswitch

| Where | Price | Notes |
|---|---|---|
| [Amazon.ca — 60 mm arcade buttons, 5-pack mixed colours](https://www.amazon.ca/s?k=60mm+arcade+button+microswitch) | $20–30 | E.g. the EG STARTS or uxcell 5-packs (~$26–31) or a 5-pack for ~$20. Pick three colours — orange (slow), green (pause), blue (fast) matches the icons and diagram. You'll have two spares. |
| [DigiKey.ca — Adafruit "Large Arcade Button" 60 mm](https://digikey.ca/product-detail/en/adafruit-industries-llc/1193/1528-2415-ND/6817198) | ~$8.50 ea | Adafruit 1190 red / 1191 yellow / 1193 green / 1194 blue. Nicer quality, microswitch included, 37 mm below the panel. |

Either is a normally-open microswitch (3 tabs: COM, NO, NC); the LED that comes
with the button stays unused.

## 4. The small bits

| Part | Where | Price | Notes |
|---|---|---|---|
| Slide switch (SPDT, on-on) | DigiKey.ca [E-Switch EG1218](https://www.digikey.ca/en/products/detail/e-switch/EG1218/101726) ~$1.50, or Amazon.ca "SS-12D00G3" 20-pack ~$9 | | Any SPDT slide switch works. One in series with the battery + lead. |
| 4 × M3 × 12 screws | Amazon.ca or any hardware store | ~$8 / small pack | Pan head or countersunk; they self-tap into the printed bosses. |
| 24 AWG wire | Amazon.ca silicone hookup wire set | ~$10 | 22–26 AWG is all fine. Old breadboard jumper wires also work. |
| Stick-on rubber feet | Amazon.ca / dollar store | ~$3 | Optional; stops it skating on a lap tray. |
| Double-sided foam tape | already have | | Holds the battery and the board. |

## Rough total

- Board + battery from RobotShop: **~$24** + shipping (free over $100; the cart
  quotes the rate for a small parcel — budget ~$10–15).
- Buttons + switch + screws + wire from Amazon.ca: **~$40–50** (free over $35).
- **About $75–95 all in**, with spares left over.

## Check before you print

- Button **hole diameter** — 60 mm buttons want a 55–57 mm hole (the STL is 56).
- Button **depth below the panel** — the case has 48 mm of room. The Adafruit and
  typical 60 mm buttons need 35–40 mm, so fine. Deeper buttons (some big LED
  ones) → raise `Hf`/`Hb` in `enclosure/xiao_button_box.scad` and re-export.
- Battery **size** — up to about 50 × 35 × 9 mm sits comfortably in the rear bay.
