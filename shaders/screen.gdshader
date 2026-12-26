shader_type canvas_item;
// Ostatni etap: 15-bitowy kolor z ditheringiem jak na PS1 i opcjonalny filtr telewizora CRT.
uniform sampler2D source : filter_nearest, repeat_disable;
uniform vec2 resolution = vec2(320.0, 240.0);
uniform bool crt = true;
uniform float fade = 1.0;
uniform float drunk = 0.0;
uniform float poison = 0.0;
uniform float clock = 0.0;

const mat4 BAYER = mat4(vec4(-4.0, 0.0, -3.0, 1.0), vec4(2.0, -2.0, 3.0, -1.0), vec4(-3.0, 1.0, -4.0, 0.0), vec4(3.0, -1.0, 2.0, -2.0));

// Obraz widziany po alkoholu: faluje, kołysze się i rozdwaja, a brzegi ciemnieją.
vec3 reeling(vec2 p) {
	vec2 q = p / resolution - 0.5;
	float a = 0.035 * sin(clock * 0.7) * drunk;
	q = mat2(vec2(cos(a), sin(a)), vec2(-sin(a), cos(a))) * q * (1.0 - drunk * (0.07 + 0.015 * sin(clock * 1.3)));
	q += drunk * vec2(0.009 * sin(clock * 1.1 + q.y * 7.0), 0.008 * sin(clock * 0.9 + q.x * 6.0));
	vec2 twin = drunk * vec2(0.020 * sin(clock * 0.8 + 1.0), 0.007 * cos(clock * 0.6));
	vec3 one = texture(source, q + 0.5 + twin).rgb, two = texture(source, q + 0.5 - twin).rgb;
	vec3 c = mix(one, two, 0.42) * mix(vec3(1.0), vec3(1.10, 0.99, 0.80), drunk);
	return c * (1.0 - drunk * smoothstep(0.30, 0.78, length(q)) * (0.65 + 0.12 * sin(clock * 2.1)));
}

vec3 pixel(vec2 p) {
	p = clamp(p, vec2(0.0), resolution - 1.0);
	vec3 c = (drunk > 0.0 ? reeling(p + 0.5) : texture(source, (p + 0.5) / resolution).rgb) * fade;
	if (poison > 0.0) {  // zatruty widzi brzegi ekranu w pulsującym fiolecie
		float edge = smoothstep(0.34, 0.74, length(p / resolution - 0.5)) * poison * (0.50 + 0.13 * sin(clock * 2.4));
		c = mix(c, (dot(c, vec3(0.30, 0.55, 0.15)) * 0.9 + 0.035 * fade) * vec3(1.10, 0.42, 1.55), edge);
	}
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
