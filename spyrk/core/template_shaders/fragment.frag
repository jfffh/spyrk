#version 330 core

uniform sampler2D surface;

in vec2 uvs;
out vec4 f_color;

void main() {
    f_color = texture(surface, uvs);
}