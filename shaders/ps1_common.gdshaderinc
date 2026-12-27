// Wspólne dla teł i postaci: ta sama mgła i ta sama krzywa tonów co w tools/blender/render.py,
// dzięki czemu postacie 3D siedzą w wyrenderowanych tłach.
uniform float exposure = 2.6;
uniform vec3 fog_color = vec3(0.030, 0.041, 0.052);
uniform float fog_start = 7.0;
uniform float fog_density = 0.022;

vec3 tonemap_srgb(vec3 x) {
	x = max(x * exposure, vec3(0.0));
	x = (x * (2.51 * x + 0.03)) / (x * (2.43 * x + 0.59) + 0.14);
	return pow(clamp(x, 0.0, 1.0), vec3(1.0 / 2.2));
}

float fog_amount(float depth) {
	return 1.0 - exp(-max(depth - fog_start, 0.0) * fog_density);
}

// Renderer Compatibility nie przelicza kolorów shadera, więc zamianę sRGB na liniowe robimy sami,
// a do ALBEDO trafia kolor gotowy do wyświetlenia.
vec3 to_linear(vec3 c) {
	return pow(c, vec3(2.2));
}

// Odwrotność tonemap_srgb: ile światła odpowiada kolorowi z obrazka. Dzięki temu do gotowego tła można dołożyć nowe źródło.
vec3 light_from_srgb(vec3 c) {
	vec3 y = clamp(pow(c, vec3(2.2)), 0.0, 0.985);
	vec3 a = 2.51 - 2.43 * y, b = 0.03 - 0.59 * y;
	return (-b + sqrt(max(b * b + 0.56 * a * y, vec3(0.0)))) / (2.0 * a) / exposure;
}

// Latarka: skupiony środek, miękki brzeg i słaba poświata dookoła. Zwraca blask w punkcie p, bez cieni.
float torch_beam(vec3 p, vec3 from, vec3 dir) {
	vec3 d = p - from;
	float r2 = max(dot(d, d), 0.02), c = dot(d, dir) / sqrt(r2);
	float ring = smoothstep(0.80, 0.955, c) * (0.80 + 0.35 * smoothstep(0.955, 0.985, c) - 0.18 * smoothstep(0.988, 0.998, c));
	return (ring + 0.07 * smoothstep(0.1, 0.85, c)) / (r2 + 1.6);
}

// Wspólny kontrast: głębsze cienie nocy, bez przygaszania lamp.
vec3 grade(vec3 c) {
	return mix(pow(c, vec3(1.22)), c * c * (3.0 - 2.0 * c), 0.35);
}
