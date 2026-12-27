package io.github.e33epus.fgmplus.render;

/** FGM supplies five faces. Reflect the textured front across the local Z
 * midplane, reversing winding so the new surface faces outwards. */
final class RearFace {
    private RearFace() {}

    static int append(float[] data, int first, int end, float centerPixels) {
        int target = end * 32;
        for (int q = first; q < end; q++) {
            for (int v = 3; v >= 0; v--) {
                int source = q * 32 + v * 8;
                System.arraycopy(data, source, data, target, 8);
                data[target + 2] = centerPixels / 8f - data[source + 2];
                data[target + 5] = -data[source + 5];
                target += 8;
            }
        }
        return target / 32;
    }
}
