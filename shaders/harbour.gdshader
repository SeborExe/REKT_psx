shader_type canvas_item;
// Ekran tytułowy: trzy wyrenderowane obrazy tego samego molo, a na nich fale, chmury, mgła i błyskawice.
uniform sampler2D dark : filter_linear, repeat_disable;   // to samo z przygaszoną latarnią
uniform sampler2D storm : filter_linear, repeat_disable;  // to samo w świetle błyskawicy
uniform sampler2D mask : filter_linear, repeat_disable;   // R: woda, G: niebo, B: ile mgły
uniform float clock = 0.0;
uniform float lamp = 1.0;
uniform float bolt = 0.0;

float hash(vec2 p) {
	p = fract(p * vec2(0.1031, 0.1030));
	p += dot(p, p.yx + 33.33);
	return fract((p.x + p.y) * p.x);
}

float value(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + 1.0), f.x), f.y);
}

float cloud(vec2 p) {
	return value(p) * 0.55 + value(p * 2.1 + 7.0) * 0.28 + value(p * 4.3 + 3.0) * 0.17;
}

void fragment() {
	vec2 uv = UV;
	vec4 m = texture(mask, uv);
	float near = clamp((uv.y - 0.63) / 0.37, 0.0, 1.0);
	float k = m.r * (0.15 + near);
	vec2 wave = vec2(sin(uv.y * 210.0 / (0.6 + near) + clock * 1.9) + 0.6 * sin(uv.y * 97.0 - clock * 1.3 + uv.x * 23.0), cos(uv.x * 60.0 + clock * 1.5) * 0.35);
	vec2 at = uv + wave * k * 0.0045;
	at = mix(uv, at, step(0.5, texture(mask, at).r)); // odbicie nie wchodzi na brzeg ani na łódkę
	vec3 calm = mix(texture(dark, at).rgb, texture(TEXTURE, at).rgb, lamp);
	calm *= 1.0 + m.r * 0.16 * sin(uv.y * 160.0 + uv.x * 14.0 + clock * 2.3) * (1.0 - bolt);
	float sky = m.g * (1.0 - m.r);
	float c = cloud(vec2(uv.x * 3.2 - clock * 0.035, uv.y * 5.5 + clock * 0.006));
	calm *= mix(1.0, 0.28 + 1.35 * smoothstep(0.25, 0.85, c), sky);
	// dwie warstwy mgły płynące po wodzie z różną prędkością
	float low = smoothstep(0.30, 0.62, uv.y) * smoothstep(1.02, 0.70, uv.y);
	float mist = cloud(vec2(uv.x * 2.6 + clock * 0.050, uv.y * 7.0)) * 0.6 + cloud(vec2(uv.x * 5.0 - clock * 0.030, uv.y * 11.0 + 4.0)) * 0.4;
	calm = mix(calm, vec3(0.20, 0.255, 0.285), low * m.b * smoothstep(0.36, 0.82, mist) * 0.55);
	vec3 lit = texture(storm, at).rgb;
	vec3 col = mix(calm, lit, bolt);
	col *= mix(0.40, 1.0, smoothstep(0.02, 0.56, uv.x + 0.10 * uv.y)) * mix(1.0, 0.82, smoothstep(0.80, 1.0, uv.y)); // ciemniej pod napisami
	COLOR = vec4(col, 1.0);
}
