shader_type canvas_item;
// Ekran tytułowy: wyrenderowane klatki sztormu, a na nich niebo, pioruny, ulewa, mgła i brud starej taśmy.
uniform sampler2D storm : filter_linear, repeat_disable;  // ta sama chwila w świetle pioruna
uniform sampler2D bolt_shape : filter_linear, repeat_disable; // R: rdzeń, G: poświata
uniform float clock = 0.0;
uniform float wind = 0.8;         // od 0,45 do 1,2
uniform float flash = 0.0;        // ile światła pioruna jest na scenie
uniform float bolt = 0.0;         // jak jasny jest sam piorun
uniform vec3 far_flash = vec3(0.0); // błysk daleko w chmurach: x, y, siła
uniform vec2 lamp_at = vec2(0.72, 0.6);
uniform float lamp = 1.0;

const vec2 PIXELS = vec2(640.0, 480.0);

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

float fbm(vec2 p) {
	return value(p) * 0.50 + value(p * 2.03 + 7.1) * 0.26 + value(p * 4.1 + 3.7) * 0.15 + value(p * 8.3 + 1.9) * 0.09;
}

// Ukośne krople: jedna warstwa deszczu. size to szerokość kolumny, long długość smugi w jej jednostkach.
float rain(vec2 uv, float columns, float speed, float slant, float chance, float layer) {
	uv.x += uv.y * slant;
	float col = floor(uv.x * columns);
	float r = hash(vec2(col, layer));
	float y = uv.y * columns * 0.045 - clock * speed * (0.85 + 0.3 * r) + r * 41.0;
	float cell = floor(y);
	float on = step(1.0 - chance, hash(vec2(col + layer * 13.0, cell)));
	float f = fract(y), x = abs(fract(uv.x * columns) - 0.5);
	return on * smoothstep(0.0, 0.7, f) * smoothstep(1.0, 0.92, f) * smoothstep(0.42, 0.08, x);
}

void fragment() {
	// wicher szarpie całym kadrem
	vec2 shake = vec2(sin(clock * 1.9) + 0.6 * sin(clock * 4.3 + 1.0), sin(clock * 2.7 + 2.0) + 0.5 * sin(clock * 5.9)) * 0.0011 * wind;
	vec2 uv = (UV - 0.5) * 0.988 + 0.5 + shake;
	vec4 night = texture(TEXTURE, uv);
	vec4 lit = texture(storm, uv);
	float near_lamp = length((uv - lamp_at) * vec2(1.333, 1.0));
	night.rgb *= mix(1.0, mix(0.42, 1.0, smoothstep(0.05, 0.75, near_lamp)), 1.0 - lamp);

	// poszarpane chmury pędzące w lewo, coraz gęściej ściśnięte przy horyzoncie
	float h = clamp((0.63 - uv.y) / 0.63, 0.0, 1.0);
	vec2 q = vec2((uv.x - 0.55) / (0.30 + h) , 1.0 / (0.22 + h));
	float drift = clock * 0.16;
	float warp = fbm(q * 1.1 + vec2(drift * 0.6, 4.0));
	float c = fbm(q * vec2(1.7, 1.5) + vec2(drift, 0.0) + warp * 1.3);
	float shred = fbm(q * vec2(3.4, 2.3) + vec2(drift * 2.1, 9.0) - warp);
	float dark = smoothstep(0.30, 0.72, c * 0.72 + shred * 0.28);
	vec3 sky = mix(vec3(0.155, 0.178, 0.182), vec3(0.020, 0.025, 0.029), dark);
	sky += vec3(0.050, 0.055, 0.052) * exp(-h * 7.0) * (1.0 - dark * 0.6);
	vec2 b = texture(bolt_shape, uv).rg;
	float edge = smoothstep(0.28, 0.55, c) * smoothstep(0.92, 0.45, c * 0.6 + shred * 0.4);
	sky += vec3(0.46, 0.55, 0.72) * flash * (0.10 + 0.85 * edge) * (0.45 + 0.75 * b.g);
	sky += vec3(0.75, 0.84, 1.0) * (b.r * 1.4 + b.g * 0.40) * bolt;
	float away = length((uv - far_flash.xy) * vec2(1.333, 1.9));
	sky += vec3(0.33, 0.40, 0.52) * far_flash.z * exp(-away * 4.2) * (0.20 + 1.1 * edge);

	vec3 col = mix(sky, night.rgb, night.a);
	vec3 col_lit = mix(sky, lit.rgb, lit.a);
	col = mix(col, col_lit, flash);
	col *= 1.0 + 0.30 * (1.0 - flash) * night.a * smoothstep(0.62, 0.72, uv.y);
	float solid = mix(night.a, lit.a, flash);
	col += vec3(0.050, 0.060, 0.075) * far_flash.z * solid * smoothstep(0.60, 0.75, uv.y);

	// blask latarni w deszczu
	float halo = exp(-near_lamp * 7.0) * 0.30 + exp(-near_lamp * 20.0) * 0.42;
	col += vec3(1.0, 0.56, 0.22) * halo * lamp;

	// kłęby mgły i zasłony deszczu gnane nad wodą
	float low = smoothstep(0.42, 0.64, uv.y) * smoothstep(1.05, 0.68, uv.y);
	float mist = fbm(vec2(uv.x * 2.2 + clock * 0.33, uv.y * 6.0 + warp * 0.7));
	vec3 haze = vec3(0.115, 0.135, 0.140) * (1.0 + flash * 2.0 + far_flash.z * 0.8);
	col = mix(col, haze, low * smoothstep(0.42, 0.80, mist) * mix(0.44, 0.30, flash));
	float veil = fbm(vec2(uv.x * 3.0 + uv.y * 1.6 + clock * 0.75, uv.y * 0.7));
	col = mix(col, haze, smoothstep(0.50, 0.85, veil) * 0.15);

	float slant = 0.34 + 0.20 * wind;
	float drops = rain(uv, 170.0, 8.5, slant * 0.85, 0.17, 1.0) * 0.24 + rain(uv, 105.0, 7.6, slant, 0.12, 2.0) * 0.34 + rain(uv, 62.0, 6.8, slant * 1.12, 0.05, 3.0) * 0.32;
	vec3 wet = vec3(0.34, 0.39, 0.41) * (0.55 + flash * 0.75 + far_flash.z * 0.8) + vec3(1.0, 0.58, 0.26) * exp(-near_lamp * 4.6) * 1.3 * lamp;
	col += wet * drops;
	// rozbryzgi na deskach pomostu
	vec2 s = floor(uv * PIXELS / 3.0);
	float splash = step(0.988, hash(s + floor(clock * 14.0) * vec2(17.0, 5.0))) * smoothstep(0.900, 0.925, uv.y) * smoothstep(0.62, 0.66, uv.x) * smoothstep(0.95, 0.90, uv.x);
	col += wet * splash * 0.55;

	// brud: ziarno, przybrudzone rogi i ciemniejsza strona pod napisami
	float grain = hash(floor(uv * PIXELS / 1.5) + floor(clock * 15.0) * vec2(37.0, 11.0)) - 0.5;
	col *= 1.0 + grain * 0.20;
	col += grain * 0.018;
	float grime = fbm(UV * vec2(7.0, 5.0) + 20.0);
	vec2 v = UV * (1.0 - UV);
	col *= mix(0.42 + 0.35 * grime, 1.0, smoothstep(0.0, 0.42, pow(v.x * v.y * 16.0, 0.55)));
	col *= mix(0.66, 1.0, smoothstep(0.02, 0.45, UV.x + 0.12 * UV.y));
	COLOR = vec4(max(col, vec3(0.0)), 1.0);
}
