#version 330 core

in vec3 v_normal;
in vec3 v_color;

layout (location = 0) out vec4 out_color;

void main() {
    vec3 light = vec3(4.0, -3.0, 10.0);
    float lum = dot(normalize(light), normalize(v_normal)) * 0.3 + 0.7;
    out_color = vec4(v_color * lum, 1.0);
}
