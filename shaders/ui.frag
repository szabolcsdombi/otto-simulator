#version 330 core

uniform sampler2D Texture;

layout (location = 0) out vec4 out_color;

void main() {
    out_color = texelFetch(Texture, ivec2(gl_FragCoord.xy), 0);
}
