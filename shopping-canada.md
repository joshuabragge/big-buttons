# Where to buy (Canada)

Prices in CAD, checked 19 Dec 2026 — treat them as a guide, stock and prices
move. Links are plain product/category pages, no affiliate anything.

The plan: **RobotShop.ca or DigiKey.ca** for the board (Canadian, CAD pricing),
and **Amazon.ca** for the buttons, the LiPo and the small bits — Amazon is the
only one with the right cell in stock when checked. DigiKey.ca is also a good
single stop for board + buttons + switch if you'd rather not split the order.

Flashing needs nothing but a **USB-C data cable and any computer** (see
*Flash the firmware* in the README).

## 1. The board — Seeed XIAO nRF52840

| Where | Price | Notes |
|---|---|---|
| [RobotShop.ca — Seeed Studio XIAO nRF52840](https://ca.robotshop.com/products/seeedstudio-seeed-studio-xiao-nrf52840) | **$14.21** | In stock (small count). Ships from Canada. The Sense version is $24.03 with more stock — both run the same firmware. |
| [DigiKey.ca — 102010448 (XIAO nRF52840)](https://www.digikey.ca/en/products/detail/seeed-technology-co-ltd/102010448/16652893) | ~$16.43 | Deep stock, CAD pricing, duties prepaid. |

## 2. The battery — 3.7 V LiPo, 500–1000 mAh, protected

**No charger is needed** — the XIAO charges the cell itself over USB-C (see
*Charging* in the README). Just buy the cell.

| Where | Price | Notes |
|---|---|---|
| [Amazon.ca — "3.7 V 1000 mAh LiPo"](https://www.amazon.ca/s?k=3.7V+1000mAh+lipo+battery+JST+protection) | $10–16 | Easiest today. Look for **3.7 V, 500–1000 mAh, single cell, "with protection circuit"**, and a size that fits: ~40 × 30 × 8 mm (803040) or ~50 × 34 × 5 mm (503450) both sit fine in the bay. Listings that came up: [AKZYTUE 803040 1000 mAh, JST-PH 2.0](https://www.amazon.ca/1000mAh-Battery-Rechargeable-Lithium-Connector/dp/B07BTWK13N) (~$16, 40×30×7.8 mm), [Qimoo 503450 1000 mAh](https://www.amazon.ca/Qimoo-Battery-Rechargeable-Connector-Electronic/dp/B0CNLP1J5K) (50×34×5 mm), [MakerHawk 4-pack 1000 mAh protected](https://www.amazon.ca/MakerHawk-Rechargeable-Protection-Connector-Electronic/dp/B0D9K7HQHT). |
| RobotShop.ca — [LiPo battery category](https://ca.robotshop.com/collections/lithium-polymer-battery-packs) | $9–17 | The mBot 1000 mAh pack this list used to point at has been delisted. In stock now: "MBot Slim 1800 mAh" $16.99 (1 left — 1800 mAh takes ~1.5 days to charge at the XIAO's 50 mA, not ideal) and "Bitcraze 250 mAh" $9.29 (3 left, small). Fine as fallbacks, not first choice. |
| [pishop.ca — Adafruit 500 mAh LiPo (JST-PH)](https://www.pishop.ca/product/lithium-ion-polymer-battery-3-7v-500mah/) | $13.95 | Protected, 29 × 36 × 4.75 mm — ideal size, and Adafruit quality. **Out of stock** when checked (their other Adafruit LiPo sizes too). |
| Adafruit 1578 at DigiKey.ca | ~$10 | Flagged "air shipments of this product are unavailable" — not a practical option for Canada. |

**Connector note.** The XIAO nRF52840's battery socket is a small **2-pin
1.25 mm** (JST-1.25 / MX1.25 style), while almost every hobby LiPo comes with
the bigger **JST-PH 2.0** plug. Don't hunt for a 1.25 mm plug: snip the battery's
plug off with 10 mm of wire left on, and solder the wires straight to the
**BAT+** and **BAT−** pads on the underside of the XIAO (red = BAT+, black =
BAT−). That also sidesteps the "check the polarity" warning on every one of
these packs. Never solder directly to the battery's tabs — always to its own
leads.

**One thing to watch on Amazon:** a 1.25 mm-plug pack looks like a direct fit
(some are sold as "Micro PH1.25 for XIAO"), but the red/black order isn't
guaranteed to match the board. Snip it and solder to the pads, and there is
nothing to get wrong.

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
| 8 × M3 × 12 screws | Amazon.ca or any hardware store | ~$8 / pack of 20 | Pan head; they self-tap into the printed bosses. |
| 24 AWG wire | Amazon.ca silicone hookup wire set | ~$10 | 22–26 AWG is all fine. Old breadboard jumper wires also work. |
| Stick-on rubber feet | Amazon.ca / dollar store | ~$3 | Optional; stops it skating on a lap tray. |
| Double-sided foam tape | already have | | Holds the battery and the board. |
| TPU filament (optional) | PiShop.ca / Amazon.ca / your printer shop | ~$5–10 sample | For the stretch-on bumper (`bumper_tpu.stl`); 95A TPU, ~10 m is plenty. |

## Rough total

- Board from RobotShop.ca ~$14 (or DigiKey.ca ~$16) + shipping (RobotShop free
  over $100; a small parcel is ~$10–15 — the cart quotes it).
- Battery + buttons + switch + screws + wire from Amazon.ca: **~$55–70** (free
  over $35).
- **About $80–100 all in**, with spares left over. No charger to buy.

## Check before you print

- Button **hole diameter** — 60 mm buttons want a 55–57 mm hole (the STL is 56).
- Button **depth below the panel** — the case has 48 mm of room. The Adafruit and
  typical 60 mm buttons need 35–40 mm, so fine. Deeper buttons (some big LED
  ones) → raise `Hf`/`Hb` in `enclosure/xiao_button_box.scad` and re-export.
- Battery **size** — up to about 50 × 35 × 9 mm sits comfortably in the rear bay.
