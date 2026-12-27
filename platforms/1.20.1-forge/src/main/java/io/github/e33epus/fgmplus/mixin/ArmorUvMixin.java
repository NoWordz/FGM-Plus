package io.github.e33epus.fgmplus.mixin;

import com.wildfire.render.WildfireModelRenderer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(value = WildfireModelRenderer.BreastModelBox.class, remap = false)
public abstract class ArmorUvMixin {
    @Inject(method = "<init>", at = @At("RETURN"), require = 1, remap = false)
    private void fp$coverNeckline(CallbackInfo ci) {
        // The default 64x32 armor layout maps the upper face into the transparent
        // neck opening (rows 17..21). Keep 64x64 skins and custom layouts intact.
        var box = (WildfireModelRenderer.BreastModelBox) (Object) this;
        // FGM 3 normalizes the underside against 31 rows (27 * 32 / 31).
        boolean neckline = false;
        for (var face : box.quads) {
            if (face == null) continue;
            for (var point : face.vertexPositions) {
                float u = point.texturePositionX() * 64, v = point.texturePositionY() * 32;
                if (u < 16 || u > 36 || v < 17 || v > 28) return;
                if (v == 17 && (u == 20 || u == 24 || u == 28)) neckline = true;
            }
        }
        if (!neckline) return;
        for (var face : box.quads) {
            if (face == null) continue;
            var points = face.vertexPositions;
            for (int i = 0; i < points.length; i++) {
                var point = points[i];
                float v = point.texturePositionY() * 32;
                if (v <= 21) {
                    // Keep nonzero UV area for shader tangent generation.
                    points[i] = point.withTexturePosition(point.texturePositionX(), (22 + (v - 17) * 0.5F) / 32);
                }
            }
        }
    }
}
