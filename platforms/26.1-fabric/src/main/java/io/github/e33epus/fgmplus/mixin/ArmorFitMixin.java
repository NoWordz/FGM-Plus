package io.github.e33epus.fgmplus.mixin;

import com.mojang.blaze3d.vertex.PoseStack;
import com.wildfire.client.render.GenderArmorLayer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

@Mixin(GenderArmorLayer.class)
public abstract class ArmorFitMixin {
    // FGM shifts the 5-pixel armor down 0.015 blocks, exposing the top.
    // Center it instead, adding 0.015 blocks at both ends of each covered axis.
    @Redirect(method = "setupTransformations", remap = false, require = 1,
            at = @At(value = "INVOKE", target = "Lcom/mojang/blaze3d/vertex/PoseStack;scale(FFF)V", remap = false))
    private void fp$fitArmor(PoseStack stack, float x, float y, float z) {
        if (x == 1.05F && y == 1.0F && z == 1.0F) {
            stack.translate(0.0F, -0.030F, 0.0F);
            stack.scale(x, 1.0F + 0.030F * 16 / 5, 1.0F + 0.030F * 16 / 3);
        } else {
            stack.scale(x, y, z);
        }
    }
}
