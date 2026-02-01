#version 330 core

layout (location = 0) in vec3 in_position;
layout (location = 1) in vec3 in_normal;
layout (location = 2) in float in_face_idx;
layout (location = 3) in mat4 in_model_matrix;
layout (location = 7) in vec3 in_color_f;
layout (location = 8) in vec3 in_color_b;
layout (location = 9) in vec3 in_color_u;
layout (location = 10) in vec3 in_color_d;
layout (location = 11) in vec3 in_color_r;
layout (location = 12) in vec3 in_color_l;
layout (location = 13) in float in_is_selected;

out vec3 v_normal;
out vec3 v_position;
out vec3 v_face_color;
out float v_is_selected;

uniform mat4 m_proj;
uniform mat4 m_view;

void main() {
    vec4 world_pos = in_model_matrix * vec4(in_position, 1.0);
    gl_Position = m_proj * m_view * world_pos;
    
    v_position = world_pos.xyz;
    v_normal = normalize(mat3(transpose(inverse(in_model_matrix))) * in_normal);
    v_is_selected = in_is_selected;
    
    int idx = int(in_face_idx);
    if (idx == -1) v_face_color = vec3(0.05, 0.05, 0.05);
    else if (idx == 0) v_face_color = in_color_u;
    else if (idx == 1) v_face_color = in_color_d;
    else if (idx == 2) v_face_color = in_color_r;
    else if (idx == 3) v_face_color = in_color_l;
    else if (idx == 4) v_face_color = in_color_f;
    else v_face_color = in_color_b;
}
