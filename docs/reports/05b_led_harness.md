# Pixel-face harness: 112 LEDs without a strip

_Phase 5b note. At a 25 mm pitch a cut LED strip is 2.8 m long and ~40 g; the
harness below is about 6 g._

* **Backing**: 2 mm XPS from `mk4_pixel_backing.stl` (curved to the head), 16 x 7
  holes of 3 mm on the 25 mm grid, drilled with a heated tube.
* **Bus**: 34 AWG enamelled wire. Two horizontal bus wires per row (VDD, GND)
  laid in shallow score lines; 26 AWG feeders from the battery at *both* ends
  of the matrix.
* **LEDs**: WS2812B-2020, face down into each hole, legs up; VDD and GND legs
  soldered to the row buses, DOUT -> next DIN in a snake (row 0 left-to-right,
  row 1 right-to-left ...). 1 nF across VDD/GND every 8th LED. Data in through a
  470 R resistor at the first LED.
* **Diffusion**: the 2 mm backing and the 50 um smoked film 3 mm in front turn each
  LED into a soft 19 mm dot; nothing else is needed.
* **Test as you go**: every row, before the next, with a 5 V bench supply and a
  rainbow sketch. A dead LED mid-chain kills everything after it.
* **Mass**: 112 x 8 mg + 20 m x 0.2 g/m + solder/caps/connector ~ 6 g.
