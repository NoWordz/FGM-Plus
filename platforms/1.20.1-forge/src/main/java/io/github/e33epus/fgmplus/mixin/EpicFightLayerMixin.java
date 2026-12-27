package io.github.e33epus.fgmplus.mixin;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.wildfire.main.WildfireGender;
import com.wildfire.render.WildfireModelRenderer;
import io.github.e33epus.fgmplus.render.ShapeBoxRenderer;
import io.github.e33epus.fgmplus.shape.ShapeData;
import io.github.e33epus.fgmplus.shape.ShapeHolder;
import net.minecraft.client.player.AbstractClientPlayer;
import org.joml.Matrix4f;
import org.joml.Quaternionf;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.ModifyVariable;
import org.spongepowered.asm.mixin.injection.Redirect;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Epic Fight copies FGM's transforms and box emitter instead of calling GenderLayer.
 * State is scoped to this renderer on the client render thread, reset per player/side. */
@Pseudo
@Mixin(targets = "yesman.epicfight.compat.fgm.WildfireFGMCompat$EpicFightWildfireRenderLayer", remap = false)
public abstract class EpicFightLayerMixin {
    @Unique private static ShapeData fp$shape;
    @Unique private static Matrix4f fp$view;
    @Unique private static int fp$layer;
    @Unique private float fp$growth;

    @ModifyVariable(method = "renderLayer(Lyesman/epicfight/client/world/capabilites/entitypatch/player/AbstractClientPlayerPatch;Lnet/minecraft/client/player/AbstractClientPlayer;Lcom/wildfire/render/GenderLayer;Lcom/mojang/blaze3d/vertex/PoseStack;Lnet/minecraft/client/renderer/MultiBufferSource;I[Lyesman/epicfight/api/utils/math/OpenMatrix4f;FFFF)V",
            at = @At("HEAD"), argsOnly = true, index = 2, require = 0, remap = false)
    private AbstractClientPlayer fp$player(AbstractClientPlayer player) {
        var config = WildfireGender.getPlayerById(player.getUUID());
        fp$shape = config == null ? null : ((ShapeHolder) config).fgmplus$getShape();
        fp$view = null;
        return player;
    }

    // Float arguments are alpha, two translations, bounce rotation, then folded size.
    @ModifyVariable(method = "renderBreastWithTransforms", at = @At("HEAD"), argsOnly = true,
            ordinal = 4, require = 0, remap = false)
    private float fp$size(float size) {
        fp$view = null;
        fp$layer = 0;
        fp$growth = Math.min(3F, 1F + Math.max(0F, (size + 0.7F) * 0.5F - 0.8F));
        return size;
    }

    // The fourth float translation anchors the breast after the animated torso transform.
    @Redirect(method = "renderBreastWithTransforms", require = 0, remap = false,
            at = @At(value = "INVOKE", target = "Lcom/mojang/blaze3d/vertex/PoseStack;translate(FFF)V", ordinal = 3, remap = true))
    private void fp$offset(PoseStack stack, float x, float y, float z) {
        if (fp$shape == null) {
            stack.translate(x, y, z);
            return;
        }
        fp$view = new Matrix4f(stack.last().pose());
        stack.translate(x + fp$shape.getOffsetX(), y + fp$shape.getOffsetY(), z + fp$shape.getOffsetZ());
    }

    @Redirect(method = "renderBreastWithTransforms", require = 0, remap = false,
            at = @At(value = "INVOKE", target = "Lcom/mojang/blaze3d/vertex/PoseStack;scale(FFF)V", ordinal = 1, remap = true))
    private void fp$scale(PoseStack stack, float x, float y, float z) {
        if (fp$shape == null || Math.abs(x - 0.9995F) > 0.0001F || y != 1 || z != 1) {
            // FGM 3 uses a 4-pixel skin box but a 3-pixel armor box.
            stack.scale(x, y, z);
            return;
        }
        stack.mulPose(new Quaternionf().rotationX((float) Math.toRadians(fp$shape.getPerkiness())));
        stack.scale(x * fp$shape.getScaleX(), y * fp$growth * fp$shape.getScaleY(), z * fp$growth * fp$shape.getScaleZ());
    }

    @Inject(method = "renderBox", at = @At("HEAD"), cancellable = true, require = 0, remap = false)
    private static void fp$box(WildfireModelRenderer.ModelBox model, PoseStack stack, VertexConsumer buffer,
            int light, int overlay, float red, float green, float blue, float alpha, CallbackInfo ci) {
        if (fp$view == null || !fp$view.isFinite() || Math.abs(fp$view.determinant()) < 1e-8F) return;
        ShapeBoxRenderer.draw(model, stack, buffer, light, overlay, red, green, blue, alpha,
                fp$view, new Matrix4f(fp$view).invert(), fp$layer++, fp$shape.getRoundness(), fp$shape.isCleavage());
        ci.cancel();
    }

    // FGM shifts the 5-pixel armor down 0.015 blocks, exposing the top.
    // Center it instead, adding 0.015 blocks at both ends of each covered axis.
    @Redirect(method = "renderBreast", remap = false, require = 0,
            at = @At(value = "INVOKE", target = "Lcom/mojang/blaze3d/vertex/PoseStack;scale(FFF)V", remap = true))
    private void fp$fitArmor(PoseStack stack, float x, float y, float z) {
        if (x == 1.05F && y == 1.0F && z == 1.0F) {
            stack.translate(0.0F, -0.030F, 0.0F);
            // FGM 3 uses a 4-pixel skin box but a 3-pixel armor box.
            stack.scale(x, 1.0F + 0.030F * 16 / 5, (4.0F + 0.030F * 16) / 3);
        } else {
            // FGM 3 uses a 4-pixel skin box but a 3-pixel armor box.
            stack.scale(x, y, z);
        }
    }
}
