#version 330 core

vec3 qtransform(vec4 q, vec3 v) {
    return v + 2.0 * cross(cross(v, q.xyz) - q.w * v, q.xyz);
}

layout (std140) uniform Common {
    mat4 mvp;
};

uniform vec3 position;
uniform vec4 rotation;

layout (location = 0) in vec3 in_vertex;
layout (location = 1) in vec3 in_normal;
layout (location = 2) in vec3 in_color;

out vec3 v_normal;
out vec3 v_color;

void main() {
    vec3 vertex = position + qtransform(rotation, in_vertex);
    v_normal = normalize(qtransform(rotation, in_normal));
    v_color = in_color;
    gl_Position = mvp * vec4(vertex, 1.0);
}
