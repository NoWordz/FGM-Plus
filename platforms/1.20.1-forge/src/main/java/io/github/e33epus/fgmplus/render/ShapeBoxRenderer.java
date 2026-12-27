package io.github.e33epus.fgmplus.render;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.wildfire.render.WildfireModelRenderer;
import org.joml.Matrix3f;
import org.joml.Matrix4f;
import org.joml.Vector3f;

/** Shared by the normal FGM layer and Epic Fight's independent replacement. */
public final class ShapeBoxRenderer {
    private static final float CLAMP_BACK_Z = 2.125F * 0.0625F;

    private ShapeBoxRenderer() {}

    public static void draw(WildfireModelRenderer.ModelBox model, PoseStack matrixStack, VertexConsumer bufferIn,
            int packedLightIn, int packedOverlayIn, float red, float green, float blue, float alpha,
            Matrix4f bodyView, Matrix4f bodyInv, int layer, float roundness, boolean cleavage) {
        Matrix4f pose = matrixStack.last().pose();
        Matrix3f normalMat = matrixStack.last().normal();
        //Outer layers (jacket-wear, armor) clamp a hair OUTSIDE the body plane so
        //the back faces of layers drawn later win the depth compare cleanly instead
        //of z-fighting with the breast body when everything is flattened onto one
        //plane (extreme scaleZ). Draw order is body -> wear -> armor, so layer
        //index 0 keeps the base plane and later layers step outward.
        float planeZ = layer == 0 ? CLAMP_BACK_Z : CLAMP_BACK_Z + 0.003F;
        //Constant per call: the view-space direction of the body-z axis (the pull
        //direction). Using the un-normalized linear part keeps everything affine
        //and scale-consistent: p' = p + (0,0,Δ) maps back to q' = q + R·(0,0,Δ)
        Vector3f pullDir = bodyView.transformDirection(new Vector3f(0.0F, 0.0F, 1.0F));
        if (roundness > 0.0F) {
            //Shape Studio roundness: emit the superellipsoid mesh instead of the flat
            //box quads. Same back-flatten clamp applies afterwards — from here on a
            //mesh vertex is just another local-space point like a box vertex
            RoundBreastMesh mesh = RoundBreastMesh.of(model, roundness, cleavage);
            float[] d = mesh.data;
            for (int quad = 0; quad < mesh.quadCount; quad++) {
                for (int v = 0; v < 4; v++) {
                    int o = quad * 32 + v * 8;
                    Vector3f view = pose.transformPosition(new Vector3f(d[o], d[o + 1], d[o + 2]));
                    Vector3f body = bodyInv.transformPosition(new Vector3f(view));
                    if (body.z > planeZ) {
                        float depth = body.z - planeZ;
                        view.x -= pullDir.x * depth;
                        view.y -= pullDir.y * depth;
                        view.z -= pullDir.z * depth;
                    }
                    Vector3f normal = new Vector3f(d[o + 3], d[o + 4], d[o + 5]).mul(normalMat);
                    bufferIn.vertex(view.x, view.y, view.z);
                    bufferIn.color(red, green, blue, alpha);
                    bufferIn.uv(d[o + 6], d[o + 7]);
                    bufferIn.overlayCoords(packedOverlayIn);
                    bufferIn.uv2(packedLightIn);
                    bufferIn.normal(normal.x(), normal.y(), normal.z());
                    bufferIn.endVertex();
                }
            }
            return;
        }
        var faces = model.quads;
        int front = -1;
        float rearZ = Float.NEGATIVE_INFINITY;
        for(int face = 0; face < faces.length || (face == faces.length && front >= 0); face++) {
            boolean rear = face == faces.length;
            var quad = faces[rear ? front : face];
            if(!rear) {
                if(quad.normal.getZ() < 0) front = face;
                for(var point : quad.vertexPositions) rearZ = Math.max(rearZ, point.z());
            }
            Vector3f normal = new Vector3f(quad.normal.getX(), quad.normal.getY(), rear ? 1.0F : quad.normal.getZ());
            normal.mul(normalMat);
            WildfireModelRenderer.PositionTextureVertex[] verts = quad.vertexPositions;
            for(int corner = 0; corner < 4; corner++) {
                var vertex = verts[rear ? 3 - corner : corner];
                float lx = vertex.x() / 16.0F;
                float ly = vertex.y() / 16.0F;
                float lz = (rear ? rearZ : vertex.z()) / 16.0F;
                Vector3f view = pose.transformPosition(new Vector3f(lx, ly, lz));
                Vector3f body = bodyInv.transformPosition(new Vector3f(view));
                if (body.z > planeZ) {
                    float d = body.z - planeZ;
                    view.x -= pullDir.x * d;
                    view.y -= pullDir.y * d;
                    view.z -= pullDir.z * d;
                }
                bufferIn.vertex(view.x, view.y, view.z);
                bufferIn.color(red, green, blue, alpha);
                bufferIn.uv(vertex.texturePositionX(), vertex.texturePositionY());
                bufferIn.overlayCoords(packedOverlayIn);
                bufferIn.uv2(packedLightIn);
                bufferIn.normal(normal.x(), normal.y(), normal.z());
                bufferIn.endVertex();
            }
        }
    }
}
