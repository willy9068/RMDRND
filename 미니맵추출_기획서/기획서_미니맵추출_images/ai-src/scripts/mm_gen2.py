"""Second wording for the strips: flat colour-field description (FLUX drew grass tufts, speckles and white margins with the doc wording)."""
import sys
sys.path.insert(0, r"D:\Image Create\tools\session_scripts")
import mm_gen as M

B = {
 "tex_run_top": "flat vector color field filling the entire frame edge to edge, wide horizontal bands only: the top quarter is a solid bright lime green band, "
                "below it a thick straight near-black line, and the rest below the line is a perfectly smooth solid warm tan orange fill, no objects, no margins, no tufts, no dots, perfectly flat",
 "tex_front": "flat vector color field filling the entire frame edge to edge, wide horizontal bands only: the upper part is a perfectly smooth solid darker orange-brown fill, "
              "at the bottom a thin bright lime green band and under it a thick straight near-black line along the very bottom edge, no objects, no margins, no cracks, no dots, perfectly flat",
 "tex_swim_top": "flat vector color field filling the entire frame edge to edge, a thick straight near-black line along the top edge, below it a smooth solid bright saturated blue fill with "
                 "three evenly spaced rows of thick white wavy lines running horizontally, no objects, no margins, perfectly flat",
 "tex_column": "flat vector color field filling the entire frame edge to edge, vertical bands only: a thick straight near-black line along the far left edge and another along the far right edge, "
               "between them a perfectly smooth solid darker orange-brown fill, no objects, no margins, no cracks, no dots, perfectly flat",
}
if __name__ == "__main__":
    for a in sys.argv[1:]:
        n, _, t = a.partition(":")
        M.gen(n, t or "b", body=B[n])
