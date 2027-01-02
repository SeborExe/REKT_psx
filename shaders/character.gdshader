shader_type spatial;
// Postać jak na PS1: oświetlenie liczone w wierzchołkach, drgające wierzchołki,
// tekstury bez korekcji perspektywy i bez filtrowania. Broń w rękach jest wyjątkiem: słoje drewna
// pływałyby po trzonku przy każdym ruchu, więc dostaje zwykłe uv i uśredniony kolor.
render_mode unshaded, cull_disabled, fog_disabled;
#include "ps1_common.gdshaderinc"

const int LIGHTS = 6;

uniform sampler2D albedo_tex : filter_nearest;
uniform vec3 light_pos[LIGHTS];
uniform vec3 light_col[LIGHTS]; // kolor razy moc w watach, jak w Blenderze
uniform vec3 moon_dir = vec3(0.0, 1.0, 0.0);
uniform vec3 moon_col = vec3(0.0);
uniform vec3 ambient = vec3(0.02);
uniform vec4 torch_at; // xyz: latarka, w: jej siła, 0, gdy nic jej nie widzi
uniform vec3 torch_dir = vec3(0.0, 0.0, 1.0);
uniform vec3 bounce = vec3(0.0);
uniform float charred = 0.0; // 1: zwęglony
// krew na ubraniu bohatera: miejsce w pozie spoczynkowej i promień, a do tego jak mokra i czy zielona
const int GRIME = 24;
uniform int grime_count = 0;
uniform vec4 grime_at[GRIME];
uniform vec2 grime_more[GRIME];
uniform bool hands = false; // z oczu bohatera widać tylko jego ręce i to, co w nich trzyma
uniform sampler2D axe_tex : filter_linear_mipmap; // siekiera z bliska, patrz tools/blender/axe_skin.py
uniform vec4 axe_uv = vec4(0.0); // gdzie w atlasie leży siekiera: x, y, szerokość, wysokość
uniform vec2 snap = vec2(160.0, 120.0);

varying vec3 lit;
varying vec3 affine_uv;
varying float view_depth;
varying vec3 rest;
varying flat float steady;

float hash(vec3 p) {
	p = fract(p * vec3(0.1031, 0.1030, 0.0973));
	p += dot(p, p.yxz + 33.33);
	return fract((p.x + p.y) * p.z);
}

float noise(vec3 p) {
	vec3 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(hash(i), hash(i + vec3(1, 0, 0)), f.x), mix(hash(i + vec3(0, 1, 0)), hash(i + vec3(1, 1, 0)), f.x), f.y),
		mix(mix(hash(i + vec3(0, 0, 1)), hash(i + vec3(1, 0, 1)), f.x), mix(hash(i + vec3(0, 1, 1)), hash(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}

// Plamy o postrzępionych brzegach, wokół nich drobne krople, a brzeg zasycha szybciej niż środek.
vec3 soiled(vec3 cloth) {
	vec3 p = floor(rest * 210.0 + 0.5) / 210.0; // ziarno wielkości piksela tekstury
	float rough = noise(p * vec3(26.0, 13.0, 26.0)) * 0.55 + noise(p * vec3(75.0, 48.0, 75.0)) * 0.45;
	float drop = noise(p * 105.0 + 7.0);
	float cover = 0.0, wet = 0.0, green = 0.0;
	for (int i = 0; i < grime_count; i++) {
		float q = distance(p, grime_at[i].xyz) / grime_at[i].w;
		if (q > 1.7) {
			continue;
		}
		float inside = 1.0 - q + (rough - 0.62) * 2.6;
		float k = max(smoothstep(0.0, 0.30, inside), step(0.79 + 0.08 * q, drop));
		float w = grime_more[i].x * clamp(0.45 + inside, 0.4, 1.0);
		if (k > 0.0) {
			green = mix(green, grime_more[i].y, w >= wet ? 1.0 : 0.3);
			wet = max(wet, w * k);
			cover = max(cover, k);
		}
	}
	vec3 dry_blood = mix(vec3(0.026, 0.0060, 0.0040), vec3(0.026, 0.028, 0.009), green);
	vec3 wet_blood = mix(vec3(0.088, 0.0022, 0.0022), vec3(0.060, 0.095, 0.012), green);
	vec3 blood = mix(dry_blood, wet_blood, smoothstep(0.0, 0.9, wet)) * (0.65 + 0.7 * rough);
	return mix(cloth, blood * (0.6 + 3.0 * dot(cloth, vec3(0.33))) + cloth * 0.08, cover * mix(0.82, 0.93, wet)); // splot tkaniny widać też pod krwią
}

void vertex() {
	vec3 wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec3 n = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
	lit = (ambient + bounce) * (0.75 + 0.45 * n.y) + moon_col * max(dot(n, moon_dir), 0.0) / PI;
	for (int i = 0; i < LIGHTS; i++) {
		vec3 d = light_pos[i] - wp;
		float r2 = max(dot(d, d), 0.35);
		float wrap = max((dot(n, d / sqrt(r2)) + 0.25) / 1.25, 0.0);
		lit += light_col[i] * wrap / (4.0 * PI * PI * r2);
	}
	if (torch_at.w > 0.0) {
		vec3 d = normalize(torch_at.xyz - wp);
		lit += torch_at.w * torch_beam(wp, torch_at.xyz, torch_dir) * max((dot(n, d) + 0.12) / 1.12, 0.0) * vec3(1.0, 0.93, 0.78);
	}
	vec4 clip = PROJECTION_MATRIX * VIEW_MATRIX * vec4(wp, 1.0);
	view_depth = clip.w;
	if (clip.w > 0.0) {
		clip.xy = floor(clip.xy / clip.w * snap + 0.5) / snap * clip.w;
	}
	if (hands) {
		clip.z = mix(clip.z, clip.w, 0.9); // broń przy oku nie wbija się w skałę
	}
	POSITION = clip;
	affine_uv = vec3(UV * clip.w, clip.w);
	rest = CUSTOM0.xyz;
	steady = CUSTOM0.w; // 2: broń w ręku, 1: same ręce, dopisuje to scripts/grime.gd
}

// Średni kolor z tego kawałka tekstury, który zajmuje piksel.
vec4 averaged(vec2 uv, vec2 dx, vec2 dy) {
	vec4 sum = vec4(0.0);
	for (int i = 0; i < 9; i++) {
		sum += textureLod(albedo_tex, uv + dx * (float(i % 3) - 1.0) / 3.0 + dy * (float(i / 3) - 1.0) / 3.0, 0.0);
	}
	return sum / 9.0;
}

void fragment() {
	if (hands && (steady < 0.5 || steady < 1.5 && rest.y > 1.31)) { // rękaw kończy się poniżej barku
		discard;
	}
	vec2 dx = dFdx(UV), dy = dFdy(UV);
	float soft = hands ? 1.6 / float(textureSize(albedo_tex, 0).x) : 0.0; // z tak bliska widać byłoby pojedyncze piksele broni
	vec4 texel = steady > 1.5 ? averaged(UV, dx + vec2(soft, 0.0), dy + vec2(0.0, soft)) : texture(albedo_tex, affine_uv.xy / affine_uv.z);
	vec2 axe = (UV - axe_uv.xy) / max(axe_uv.zw, vec2(0.0001));
	if (hands && steady > 1.5 && axe_uv.z > 0.0 && axe == clamp(axe, -0.01, 1.01)) {
		texel = texture(axe_tex, axe);
	}
	if (texel.a < 0.5) {
		discard; // końcówki włosów
	}
	vec3 tex = to_linear(texel.rgb);
	if (grime_count > 0) {
		tex = soiled(tex);
	}
	tex = mix(tex, vec3(dot(tex, vec3(0.3, 0.55, 0.15))) * vec3(0.13, 0.11, 0.10), charred * 0.92);
	vec3 c = mix(tex * lit, fog_color, fog_amount(view_depth));
	ALBEDO = grade(tonemap_srgb(c));
}
