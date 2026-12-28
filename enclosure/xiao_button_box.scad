// ---------------------------------------------------------------------------
//  Big Buttons - 3-button Bluetooth video remote
//  Enclosure: wedge body (open bottom) + screw-on base plate + optional
//  stretch-on bumper (print the bumper in TPU / flexible filament)
//  PRINT: use part="body_print" (body upside down, button panel on the bed),
//  part="plate" (flat) and, optionally, part="bumper" (TPU, stands on its lip).
//  With a flat top (Hf = Hb) the body needs NO supports at all. If you slope
//  the top (Hb > Hf) the panel is no longer flat on the bed, so print the body
//  upright instead and let the slicer support the inside of the panel.
//
//  Units: mm.  All numbers are parameters - measure your parts and adjust.
// ---------------------------------------------------------------------------

/* [Panel / buttons] */
W            = 216;   // overall width (X)
D            = 130;   // overall depth (Y): front (kid side) = y 0, back = y D
Hf           = 54;    // body height at the FRONT edge  (keep = Hb for a FLAT top)
Hb           = 54;    // body height at the BACK edge   (make it > Hf for a sloped top)
corner_r     = 14;    // radius of the 4 vertical corners

// Cut-out diameter for the button NECK that passes through the panel.
// The uxcell 60mm LED buttons (B07XYV5NNP) have a small threaded neck of
// ~23.5 mm (M24-class) - NOT a fat barrel - so the default is 25 mm.
// For full-barrel buttons (Sanwa OBSF-60 style) set -D button_hole=56 instead.
// Confirm with calipers before printing: neck OD + ~1 mm of clearance.
button_hole  = 25;
button_pitch = 72;    // straight row: centre-to-centre spacing of the 3 buttons
button_y     = 58;    // straight row: button centres, distance from the front edge

/* [Staggered layout - for small printers (e.g. Prusa MINI, 180 mm bed)] */
stagger      = false; // triangular layout: play button front-centre, << >> behind
stag_u       = 48;    // horizontal offset of the outer buttons from centre
button_y_f   = 37;    // front-row (play) button centre, from the front edge
button_y_b   = 95;    // back-row (<</>>) button centres, from the front edge

/* [Shell - defaults are the rugged ones] */
wall         = 4;     // wall thickness
panel        = 4;     // thickness of the top panel
plate_t      = 4;     // base plate thickness
ribs         = true;  // two stiffening ribs under the panel (drop resistance)
rib_h        = 14;    // how far the ribs hang down

/* [Electronics bay - XIAO nRF52840 foam-taped to the bay floor] */
// No shelf: a printed shelf here is an unsupported overhang when the body
// prints panel-down (it sagged on the first print). The board sits on a
// foam-tape pad on the bay floor instead; the pad thickness sets the USB-C
// height, and ~1 mm of foam puts the board bottom exactly where the old
// shelf top sat - so the window position is unchanged.
board_x0     = 148;   // left edge of the board position (X) - centres the USB-C window
board_x1     = 172;   // right edge of the board position (X)
board_t      = 1.0;   // PCB thickness
board_foam_t = 1.0;   // foam-tape pad under the board (two 0.5 mm layers of
                       // standard double-sided foam tape) - board bottom lands
                       // at plate_t + board_foam_t = 5, exactly where the old
                       // (sag-prone) shelf top sat, so the window still lines up
usbc_h       = 3.2;   // USB-C connector height above the PCB

/* [Adapter ring - salvage for bodies printed with the old Ø56 holes] */
adapter_od = 55.8;   // outer diameter: press-fits into the old Ø56 cut-out
adapter_t  = 4;      // matches the 4 mm panel thickness

/* [Button enclosure - nut-clamped protective cup, print 3] */
// Slides over the bolt FIRST, plate down on the panel, cowl up. The button
// then goes through the cowl and its base bears on the cup's plate (the cup
// lifts the button ~3 mm off the panel - check the thread still reaches the
// nut). Tightening the nut underneath clamps the whole stack in compression:
//   nut -> panel -> cup plate -> button base (bezel on top).
// The cowl wraps out past the hole edge and rises around the bezel, so a
// face-down drop lands on the cup wall and loads the clamp axially.
encl_plate_t   = 3;    // plate under the button base
encl_opening   = 28;   // plate opening: clears the ~24 mm bolt, stays inside
                       // the button base so the base seats on the plate
encl_od        = 66;   // outside diameter (closest centres 68 mm, mini layout)
encl_cowl_bore = 62;   // cowl bore around the bezel (bezel ~60.5 at the base)
encl_cowl_h    = 17;   // cowl height above the plate (bezel face sits ~15 up)

/* [Look] */
icons        = true;  // engrave  >>  <<  >|  icons on the panel in front of each button

/* [What to output] */
part         = "both"; // "body" | "plate" | "bumper" | "both" | "body_print" | "adapter" | "enclosure" | "section" | "slice"
cut_x        = 180;    // x of the cut plane for part="section"
slice_z      = 53.5;   // z of the horizontal slice for part="slice" (uses body only)

$fn = 48;

// ----------------------------- derived -------------------------------------
s  = (Hb - Hf) / D;                       // slope of the top panel
a  = atan(s);                             // slope angle (deg)
ct = panel / cos(a);                      // panel thickness measured vertically
function ztop(y)  = Hf + s * y;           // outer top surface at depth y
function zceil(y) = Hf + s * y - ct;      // underside of the top panel at depth y
bx = (board_x0 + board_x1) / 2;           // board centre X

// button centre [x, y] for i = -1 (slower), 0 (play), +1 (faster)
function btn(i) = stagger
    ? [[W/2 - stag_u, button_y_b], [W/2, button_y_f], [W/2 + stag_u, button_y_b]][i + 1]
    : [W/2 + i * button_pitch, button_y];

// base-plate screws: 4 corners + 4 between the buttons (drop resistance)
screw_xy = concat(
    [[12, 12], [W - 12, 12], [12, D - 12], [W - 12, D - 12]],
    stagger
        ? [[W/2 - 34, 12], [W/2 + 34, 12], [W/2 - 24, D - 8], [W/2 + 24, D - 8]]
        : [[W/2 - button_pitch/2, 12], [W/2 + button_pitch/2, 12],
           [W/2 - button_pitch/2, D - 12], [W/2 + button_pitch/2, D - 12]]
);

/* [Bumper - print in TPU / flexible filament, optional] */
switch_y     = D - 34;   // left-wall Y of the on/off slide-switch slot
bumper_t     = 3.5;   // bumper wall thickness
bumper_h     = 14;    // how far up the sides it wraps
bumper_lip   = 2.5;   // bottom lip that hooks under the base plate
bumper_clr   = 0.3;   // clearance over the case

// ----------------------------- helpers -------------------------------------
// extrude a side-view profile (a = depth Y, b = height Z) along X by `width`
module xprism(profile, width) {
    multmatrix([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1]])
        linear_extrude(height = width) polygon(profile);
}

module rrect(w, d, r) {          // rounded rectangle, corner at (0,0)
    offset(r = r) offset(delta = -r) square([w, d]);
}

// 2D glyphs, drawn in the plane of the top panel (local y = towards the back)
module glyph_faster() {          // >>
    // NB: keep a 2mm gap between the two triangles - touching polygons break
    // the boolean subtraction in OpenSCAD and the glyph silently disappears.
    translate([-8, -5]) polygon([[0, 0], [0, 11], [7, 5.5]]);
    translate([1, -5])  polygon([[0, 0], [0, 11], [7, 5.5]]);
}
module glyph_slower() {          // <<
    mirror([1, 0, 0]) glyph_faster();
}
module glyph(i) {                // pick the glyph for button i (-1, 0, +1)
    if (i == -1) glyph_slower();
    else if (i == 0) glyph_play();
    else glyph_faster();
}

module glyph_play() {            // >| |
    translate([-8.5, -5.5]) {
        polygon([[0, 0], [0, 11], [9, 5.5]]);
        translate([11, 0])    square([2.5, 11]);
        translate([14.5, 0])  square([2.5, 11]);
    }
}

// place children on the top panel at (x, y); local +z = outward normal
module onpanel(x, y) {
    translate([x, y, ztop(y)]) rotate([a, 0, 0]) children();
}

// ----------------------------- body ----------------------------------------
module body() {
    difference() {
        union() {
            // ---- outer shell: sloped solid, hollowed, rounded corners, rabbet ----
            difference() {
                intersection() {
                    xprism([[0, 0], [D, 0], [D, Hb], [0, Hf]], W);
                    linear_extrude(height = Hb + 5) rrect(W, D, corner_r);
                }
                // cavity (inset wall on all four sides)
                translate([wall, 0, 0])
                    xprism([[wall, -2], [D - wall, -2],
                            [D - wall, zceil(D - wall)], [wall, zceil(wall)]],
                           W - 2 * wall);
                // rabbet in the bottom edge that the base plate sits into
                translate([wall, wall, -1])
                    linear_extrude(height = plate_t + 1)
                        rrect(W - 2 * wall, D - 2 * wall, corner_r - wall);
            }

            // ---- bosses for the base plate screws ----
            for (p = screw_xy)
                translate([p[0], p[1], plate_t])
                    cylinder(h = zceil(p[1]) - plate_t + 2, d = 10.5);

            // ---- stiffening ribs under the panel, segmented around the
            //      button bodies in staggered mode (drop resistance) ----
            if (ribs) {
                fy = 12; by = D - 12;
                fseg = stagger ? [[wall, W/2 - 29], [W/2 + 29, W - wall]]
                               : [[wall, W - wall]];
                // back rib sits in the gap between the two back-row buttons
                g0 = W/2 - stag_u + button_hole/2 + 1;
                g1 = W/2 + stag_u - button_hole/2 - 1;
                bseg = stagger ? [[g0, W/2 - 5], [W/2 + 5, g1]]
                               : [[wall, W - wall]];
                for (seg = fseg)
                    translate([seg[0], fy - 2, zceil(fy) - rib_h])
                        cube([seg[1] - seg[0], 4, rib_h + 1]);
                for (seg = bseg)
                    translate([seg[0], by - 2, zceil(by) - rib_h])
                        cube([seg[1] - seg[0], 4, rib_h + 1]);
            }

            // ---- foam-tape pad footprint for the XIAO (etched dimple so the
            //      pad can't creep): no shelf, nothing to support ----
            by0 = D - wall - 0.3 - 21.0;
            translate([board_x0, by0 - 2.5, plate_t])
                cube([board_x1 - board_x0, D - by0 + 2.5, 0.6]);      // tape pad guide
        }

        // ---- button holes, drilled square to the sloped panel ----
        for (i = [-1, 0, 1])
            let (p = btn(i))
                translate([p[0], p[1], ztop(p[1])])
                    rotate([a, 0, 0]) translate([0, 0, -20])
                        cylinder(h = 40, d = button_hole);

        // ---- engraved icons ----
        // placed in the pockets that stay clear of the Ø66 enclosure cups:
        // straight row: in front of the buttons; staggered mini: the play
        // glyph in the centre gap behind the front button (nudged left and
        // shrunk so it clears both cups), << / >> beside the front button,
        // in line with their own buttons.
        if (icons)
            for (i = [-1, 0, 1])
                let (p = btn(i),
                     iy = stagger ? (i == 0 ? button_y_f + 40 : button_y_b - 42) : 13,
                     ix = (stagger && i == 0) ? -3 : 0)
                    onpanel(p[0] + ix, iy) translate([0, 0, -1.0])
                        linear_extrude(height = 1.6) scale(stagger ? 0.8 : 1.25) glyph(i);

        // ---- USB-C window in the back wall, plus counterbore outside ----
        usbc_z = plate_t + board_foam_t + board_t + usbc_h / 2;
        translate([bx - 7, D - wall - 1, usbc_z - 3.5])
            cube([14, wall + 4, 7]);                        // slot through the wall
        translate([bx - 10, D - 2.2, usbc_z - 6])
            cube([20, 3.6, 12]);                            // counterbore from outside

        // ---- on/off slide switch slot in the left wall ----
        // (11 x 4.5 mm; a SS-12D00G3 or similar mini slide switch glues in)
        translate([-1, switch_y, 18]) cube([wall + 2, 11, 4.5]);

        // ---- pilot holes for the plate screws (cut AFTER the bosses) ----
        for (p = screw_xy)
            translate([p[0], p[1], 0]) cylinder(h = 16, d = 2.6);
    }
}

// ----------------------------- base plate ----------------------------------
module plate() {
    translate([wall + 0.3, wall + 0.3, 0])
    difference() {
        linear_extrude(height = plate_t)
            rrect(W - 2 * wall - 0.6, D - 2 * wall - 0.6, corner_r - wall - 0.3);
        for (p = screw_xy)
            translate([p[0] - wall - 0.3, p[1] - wall - 0.3, -1])
                cylinder(h = plate_t + 2, d = 3.4);
    }
}

// ----------------------------- bumper --------------------------------------
// Stretch-on rubber-ish boot: print in TPU (or 95A+ flexible filament).
//  * wraps 14 mm up all four sides and absorbs the corner hits
//  * has a 2.5 mm lip that hooks under the base plate, so it also acts as feet
//  * notched for the USB-C window and the slide switch
module bumper() {
    hub = bumper_t + bumper_clr;
    difference() {
        translate([-hub, -hub, 0])
            linear_extrude(height = bumper_h)
                rrect(W + 2 * hub, D + 2 * hub, corner_r + hub);
        // cavity the case drops into
        translate([-bumper_clr, -bumper_clr, bumper_lip])
            linear_extrude(height = bumper_h + 2)
                rrect(W + 2 * bumper_clr, D + 2 * bumper_clr, corner_r + bumper_clr);
        // lip that tucks under the base plate
        translate([1.5, 1.5, -1])
            linear_extrude(height = bumper_lip + 1)
                rrect(W - 3, D - 3, corner_r - 1.5);
        // USB-C window notch (back wall)
        translate([bx - 13, D - 1, -1]) cube([26, hub + 8, bumper_h + 2]);
        // slide switch notch (left wall)
        translate([-6, D - 34 - 2, -1]) cube([hub + 8, 15, bumper_h + 2]);
    }
}

// ----------------------------- adapter ring ---------------------------------
// One ring per button: glues/presses into an old Ø56 hole and gives the small
// neck-mount button a proper Ø<button_hole> hole. Print 3, flat, no supports.
module adapter_ring() {
    difference() {
        cylinder(h = adapter_t, d = adapter_od);
        translate([0, 0, -1]) cylinder(h = adapter_t + 2, d = button_hole);
    }
}

// ----------------------------- button enclosure -----------------------------
// Protective cup around each button, clamped by the button's own plastic nut.
// Install order: drop the cup over the bolt hole FIRST (plate down on the
// panel, cowl up), then insert the button through the cowl so its neck passes
// the plate opening and the panel hole, then run the nut on from underneath
// and tighten. The stack nut -> panel -> cup plate -> bezel taper clamps the
// cup down with the button; a face-down drop lands on the cowl rim (which
// stands above the bezel face) and loads the plate flat against the panel in
// compression - no cantilevers, no glue.
module button_enclosure() {
    difference() {
        union() {
            cylinder(h = encl_plate_t, d = encl_od);                       // plate on the panel
            translate([0, 0, encl_plate_t])
                cylinder(h = encl_cowl_h, d = encl_od);                    // cowl around the bezel
        }
        translate([0, 0, -1])
            cylinder(h = encl_plate_t + 2, d = encl_opening);              // neck passage in the plate
        translate([0, 0, encl_plate_t - 0.01])
            cylinder(h = encl_cowl_h + 2, d = encl_cowl_bore);             // bezel cavity in the cowl
    }
}

// ----------------------------- output --------------------------------------
module assembly() { body(); translate([0, 0, -plate_t]) plate(); }

module cutaway() {                       // half-section for inspection / diagrams
    intersection() {
        assembly();
        translate([-1, -1, -20]) cube([cut_x + 1, D + 2, Hb + 40]);
    }
}

show = part;
if (show == "body")  body();
if (show == "plate") plate();
if (show == "bumper") bumper();
if (show == "both")  assembly();
if (show == "body_print")                   // body flipped: button panel on the bed
    translate([0, D, Hb]) rotate([180, 0, 0]) body();
if (show == "adapter") adapter_ring();
if (show == "enclosure") button_enclosure();
if (show == "section") cutaway();
if (show == "slice") projection(cut = true) translate([0, 0, -slice_z]) body();

