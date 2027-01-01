shader_type spatial;
// Czarna woda w jaskini: drobna fala, kręgi od kroków i odblask latarki, świec i nocy nad studnią.
render_mode unshaded, cull_disabled, fog_disabled, depth_draw_never;
#include "ps1_common.gdshaderinc"

const int LAMPS = 3;
const int RINGS = 8;
const float GRAIN = 40.0; // tyle pikseli fali na metr

uniform vec4 torch_at;
uniform vec3 torch_dir = vec3(0.0, 0.0, 1.0);
uniform vec4 flash;
uniform vec3 lamp_at[LAMPS];
uniform vec3 lamp_col[LAMPS];
uniform vec4 rings[RINGS]; // x, z, wiek w sekundach, siła
uniform float clock = 0.0;

varying vec3 wp;
varying float view_depth;

float hash(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * 0.1031);
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}

float noise(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}

float height(vec2 p) {
	float h = 0.016 * noise(p * 2.3 + vec2(clock * 0.16, clock * 0.11)) + 0.007 * noise(p * 6.1 - vec2(clock * 0.21, clock * 0.27)) + 0.0026 * noise(p * 15.0 + vec2(clock * 0.5, 0.0));
	for (int i = 0; i < RINGS; i++) {
		if (rings[i].w > 0.0) {
			float d = distance(p, rings[i].xy), front = rings[i].z * 0.85, off = d - front;
			h += 0.022 * rings[i].w * sin(off * 26.0) * exp(-off * off * 26.0) * exp(-rings[i].z * 1.5);
		}
	}
	return h;
}

void vertex() {
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	view_depth = -(MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).z;
}

vec3 glint(vec3 n, vec3 eye, vec3 to, float sharp) {
	return vec3(pow(max(dot(n, normalize(normalize(to) + eye)), 0.0), sharp));
}

void fragment() {
	vec2 p = (floor(wp.xz * GRAIN) + 0.5) / GRAIN;
	float e = 1.0 / GRAIN, h = height(p);
	vec3 n = normalize(vec3(h - height(p + vec2(e, 0.0)), e, h - height(p + vec2(0.0, e))));
	vec3 at = vec3(p.x, wp.y, p.y), eye = normalize(CAMERA_POSITION_WORLD - at);
	float skim = pow(1.0 - clamp(dot(n, eye), 0.0, 1.0), 4.0);
	vec3 murk = vec3(0.0030, 0.0038, 0.0036) * (0.7 + 0.6 * noise(p * 1.7 + 9.0)); // muł wisi w wodzie
	vec3 c = murk * 0.5 + skim * vec3(0.006, 0.008, 0.011);
	if (torch_at.w > 0.0) {
		vec3 to = torch_at.xyz - at;
		float beam = torch_at.w * torch_beam(at, torch_at.xyz, torch_dir);
		c += murk * 1.9 * beam + beam * (0.05 + 0.25 * skim) * glint(n, eye, to, 90.0) * vec3(1.0, 0.93, 0.78);
	}
	for (int i = 0; i < LAMPS; i++) {
		vec3 to = lamp_at[i] - at;
		c += lamp_col[i] / (1.0 + dot(to, to)) * (0.02 + 0.5 * skim) * glint(n, eye, to, 240.0);
	}
	if (flash.w > 0.0) {
		vec3 to = flash.xyz - at;
		c += flash.w * vec3(5.0, 3.6, 2.0) / (1.0 + dot(to, to) * 0.55) * (murk * 3.0 + 0.1 * glint(n, eye, to, 60.0));
	}
	c = mix(c, fog_color, fog_amount(view_depth));
	ALBEDO = grade(tonemap_srgb(c));
	ALPHA = mix(0.66, 0.97, clamp(skim * 2.2 + 0.25 * smoothstep(1.0, 4.0, view_depth), 0.0, 1.0));
}
