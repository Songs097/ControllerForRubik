#version 330 core

in vec3 v_normal;
in vec3 v_position;
in vec3 v_face_color;
in float v_is_selected;

out vec4 f_color;

uniform vec3 light_pos;
uniform vec3 view_pos;

void main() {
    vec3 color = v_face_color;
    
    // Highlight selected layer with a constant brightness boost
    if (v_is_selected > 0.5) {
        color *= 1.3; // Boost overall brightness
        color += vec3(0.1); // Add a subtle white tint to make stickers pop
    }
    
    // Ambient
    float ambient_strength = 0.3;
    vec3 ambient = ambient_strength * vec3(1.0);
    
    // Diffuse
    vec3 light_dir = normalize(light_pos - v_position);
    float diff = max(dot(v_normal, light_dir), 0.0);
    vec3 diffuse = diff * vec3(1.0);
    
    // Specular (Blinn-Phong)
    float specular_strength = 0.5;
    vec3 view_dir = normalize(view_pos - v_position);
    vec3 halfway_dir = normalize(light_dir + view_dir);
    float spec = pow(max(dot(v_normal, halfway_dir), 0.0), 32.0);
    vec3 specular = specular_strength * spec * vec3(1.0);
    
    vec3 result = (ambient + diffuse + specular) * color;
    f_color = vec4(result, 1.0);
}
