// ---------------------------------------------------------------------------
//  Big Buttons - 3-button Bluetooth video remote
//  Enclosure: wedge body (open bottom) + screw-on base plate + optional
//  stretch-on bumper (print the bumper in TPU / flexible filament)
//  PRINT: use part="body_print" (body upside down, button panel on the bed),
//  part="plate" (flat) and, optionally, part="bumper" (TPU, stands on its lip). Print with supports touching the bed only - a small
//  support column grows to the board shelf inside; that is normal and pulls out.
//  A flat top (Hf = Hb) prints with almost no support at all. If you slope the
//  top (Hb > Hf) the panel is no longer flat on the bed, so print the body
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

/* [Electronics bay - XIAO nRF52840 on the rear shelf] */
// shelf + lip hold the board; USB-C port lines up with the window in the back wall
board_x0     = 148;   // left edge of the board shelf (X)
board_x1     = 172;   // right edge of the board shelf (X)
board_w      = 17.8;  // XIAO board width  (X)
board_len    = 21.0;  // XIAO board length (Y)
board_t      = 1.0;   // PCB thickness
usbc_h       = 3.2;   // USB-C connector height above the PCB
shelf_z      = 5.0;   // top surface of the shelf (board sits here)

/* [Adapter ring - salvage for bodies printed with the old Ø56 holes] */
adapter_od = 55.8;   // outer diameter: press-fits into the old Ø56 cut-out
adapter_t  = 4;      // matches the 4 mm panel thickness

/* [Button guard - pinch-mounted protector collar, print 3] */
// Sits ON TOP of the panel and is pinched in the button's own clamp stack
// (retaining nut -> panel -> ring flange -> bezel), so no glue, no screws.
// Slip each ring over the neck BEFORE inserting the button.
guard_id       = 58;   // bore the tapered bezel wedges into: must be between
                       // the bezel's face-edge diameter and its base (measured
                       // 60.5 at the base - caliper the taper and tune)
guard_od       = 66;   // OD: clears neighbours (closest centres ~68 mm, mini layout)
guard_flange_t = 2.5;  // flange pinched between panel and bezel
guard_lip_h    = 8;    // protective lip standing proud around the button

/* [Face guard - whole-panel X lattice, print 1 instead of 3 rings] */
face_guard_bar   = 8;  // width of the raised struts joining the collars

/* [Look] */
icons        = true;  // engrave  >>  <<  >|  icons on the panel in front of each button

/* [What to output] */
part         = "both"; // "body" | "plate" | "bumper" | "both" | "body_print" | "section" | "slice"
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

            // ---- shelf + lip that locate the XIAO board ----
            // board front edge sits against the lip, USB-C end against the back wall
            by0 = D - wall - 0.3 - board_len;
            translate([board_x0, by0 - 2.5, plate_t])
                cube([board_x1 - board_x0, D - by0 + 2.5, shelf_z - plate_t]);      // shelf
            translate([board_x0, by0 - 2.5, plate_t])
                cube([board_x1 - board_x0, 2.5, shelf_z - plate_t + 3]);            // lip
        }

        // ---- button holes, drilled square to the sloped panel ----
        for (i = [-1, 0, 1])
            let (p = btn(i))
                translate([p[0], p[1], ztop(p[1])])
                    rotate([a, 0, 0]) translate([0, 0, -20])
                        cylinder(h = 40, d = button_hole);

        // ---- engraved icons ----
        // staggered: back-row icons sit in front of their buttons, the front
        // row's icon sits behind it - all three end up between the two rows
        if (icons)
            for (i = [-1, 0, 1])
                let (p = btn(i),
                     iy = stagger ? (i == 0 ? button_y_f + 34 : button_y_b - 34) : 17)
                    onpanel(p[0], iy) translate([0, 0, -1.0])
                        linear_extrude(height = 1.6) scale(1.25) glyph(i);

        // ---- USB-C window in the back wall, plus counterbore outside ----
        usbc_z = shelf_z + board_t + usbc_h / 2;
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

// ----------------------------- button guard ---------------------------------
// Protective collar around each button: the flange is captured by the
// button's own retaining nut (nut -> panel -> flange -> tapered bezel), and
// the lip stands proud to take scrapes and face-down drops. The bezel wedges
// into the bore, which self-centres it. No glue needed.
module guard_ring() {
    difference() {
        union() {
            cylinder(h = guard_flange_t, d = guard_od);                    // flange
            translate([0, 0, guard_flange_t])
                cylinder(h = guard_lip_h, d = guard_od);                   // lip
        }
        translate([0, 0, -1])
            cylinder(h = guard_flange_t + guard_lip_h + 2, d = guard_id);  // bore
    }
}

// ----------------------------- face guard -----------------------------------
// Whole-panel lattice: the three guard collars joined by raised struts, so a
// face-down drop lands on the lattice, not the buttons. ONE piece - slip it
// over all three necks before the buttons go in; the three retaining nuts
// pinch its collars down. In the staggered layout the struts form a triangle
// (reads as an X across the panel); in a straight row they form a bar.
module face_guard() {
    pts = [for (i = [-1, 0, 1]) btn(i)];
    ht  = guard_flange_t + guard_lip_h;
    difference() {
        union() {
            // struts joining every pair of collars
            for (ab = [[0, 1], [0, 2], [1, 2]])
                linear_extrude(height = ht)
                    hull() {
                        translate([pts[ab[0]][0], pts[ab[0]][1]]) circle(d = face_guard_bar);
                        translate([pts[ab[1]][0], pts[ab[1]][1]]) circle(d = face_guard_bar);
                    }
            // collar stock around each button (becomes a ring once the bores
            // are cut below)
            for (p = pts)
                translate([p[0], p[1], 0])
                    cylinder(h = ht, d = guard_od);
        }
        // button bores - also trim the strut ends inside the bores so nothing
        // fouls the bezel wedge
        for (p = pts)
            translate([p[0], p[1], -1])
                cylinder(h = ht + 2, d = guard_id);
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
if (show == "guard") guard_ring();
if (show == "face_guard") face_guard();
if (show == "section") cutaway();
if (show == "slice") projection(cut = true) translate([0, 0, -slice_z]) body();

