shader_type canvas_item;
// Ostatni etap: 15-bitowy kolor z ditheringiem jak na PS1 i opcjonalny filtr telewizora CRT.
uniform sampler2D source : filter_nearest, repeat_disable;
uniform vec2 resolution = vec2(320.0, 240.0);
uniform bool crt = true;
uniform float fade = 1.0;

const mat4 BAYER = mat4(vec4(-4.0, 0.0, -3.0, 1.0), vec4(2.0, -2.0, 3.0, -1.0), vec4(-3.0, 1.0, -4.0, 0.0), vec4(3.0, -1.0, 2.0, -2.0));

vec3 pixel(vec2 p) {
	p = clamp(p, vec2(0.0), resolution - 1.0);
	vec3 c = texture(source, (p + 0.5) / resolution).rgb * fade;
	ivec2 i = ivec2(mod(p, 4.0));
	return clamp(floor((c * 255.0 + BAYER[i.y][i.x]) / 8.0 + 0.5) * 8.0 / 248.0, 0.0, 1.0);
}

void fragment() {
	vec2 p = UV * resolution;
	if (!crt) {
		COLOR = vec4(pixel(floor(p)), 1.0);
	} else {
		// miękkie krawędzie pikseli, delikatne linie i przyciemnione rogi
		vec2 q = p - 0.5, i = floor(q), f = q - i;
		f = smoothstep(vec2(0.18, 0.30), vec2(0.82, 0.70), f);
		vec3 c = mix(mix(pixel(i), pixel(i + vec2(1.0, 0.0)), f.x), mix(pixel(i + vec2(0.0, 1.0)), pixel(i + 1.0), f.x), f.y);
		c *= 0.90 + 0.16 * sin(fract(UV.y * 240.0) * PI);
		vec2 v = UV * (1.0 - UV);
		c *= 0.80 + 0.20 * clamp(pow(v.x * v.y * 16.0, 0.35), 0.0, 1.0);
		COLOR = vec4(c * 1.04, 1.0);
	}
}
