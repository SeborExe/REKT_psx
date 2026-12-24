shader_type spatial;
// Wyrenderowane tło z mapą głębi. Zapisuje głębię, więc postacie chowają się za obiektami z obrazka.
// Do tego ożywia statyczny obraz: fale, migotanie lamp, mgła przy ziemi, cienie i błysk strzału.
render_mode unshaded, cull_disabled, depth_draw_always, fog_disabled, shadows_disabled;
#include "ps1_common.gdshaderinc"

const int SHADOWS = 6;

uniform sampler2D image_on : filter_nearest, repeat_disable;
uniform sampler2D image_off : filter_nearest, repeat_disable;
uniform sampler2D depth_map : filter_nearest, repeat_disable;
uniform float far = 200.0;
uniform float flicker = 1.0;
uniform vec4 shadows[SHADOWS]; // xyz: stopy postaci, w: promień
uniform vec4 flash;            // xyz: wylot lufy, w: siła błysku
uniform float mist = 0.35;
uniform float water_level = -0.9;

varying vec2 screen;

void vertex() {
	screen = VERTEX.xy * 2.0;
	// w SubViewporcie OpenGL odwraca oś Y w macierzy projekcji
	POSITION = vec4(screen.x, screen.y * sign(PROJECTION_MATRIX[1][1]), 0.0, 1.0);
}

float read_depth(vec2 uv) {
	vec2 rg = texture(depth_map, uv).rg;
	float d = (rg.r * 65280.0 + rg.g * 255.0) / 65535.0;
	return pow(1.0 + far, d) - 1.0;
}

float hash(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

float value_noise(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);
}

vec3 world_at(vec2 uv, float z, mat4 proj, mat4 inv_view) {
	vec2 ndc = vec2(uv.x * 2.0 - 1.0, 1.0 - uv.y * 2.0);
	return (inv_view * vec4(ndc.x / proj[0][0] * z, ndc.y / abs(proj[1][1]) * z, -z, 1.0)).xyz;
}

void fragment() {
	vec2 uv = vec2(screen.x * 0.5 + 0.5, 0.5 - screen.y * 0.5);
	float z = read_depth(uv);
	bool sky = z > far * 0.9;
	vec3 wp = world_at(uv, z, PROJECTION_MATRIX, INV_VIEW_MATRIX);

	if (!sky && wp.y < water_level) {
		// falowanie: przesuwamy próbkę, ale tylko w obrębie wody
		float t = floor(TIME * 12.0) / 12.0;
		float a = sin(wp.z * 1.7 + t * 1.9) + sin(wp.x * 1.1 - t * 1.3 + wp.z * 0.6);
		vec2 uv2 = uv + vec2(a * 1.5 / 320.0, sin(wp.x * 0.9 + t * 1.6) * 1.2 / 240.0) * clamp(14.0 / z, 0.3, 1.5);
		if (world_at(uv2, read_depth(uv2), PROJECTION_MATRIX, INV_VIEW_MATRIX).y < water_level) {
			uv = uv2;
		}
	}
	vec3 c = mix(texture(image_off, uv).rgb, texture(image_on, uv).rgb, flicker);

	if (!sky) {
		for (int i = 0; i < SHADOWS; i++) {
			vec3 d = wp - shadows[i].xyz;
			if (shadows[i].w > 0.0 && abs(d.y) < 0.12) {
				c *= 1.0 - 0.62 * smoothstep(shadows[i].w, shadows[i].w * 0.35, length(d.xz));
			}
		}
		if (flash.w > 0.0) {
			vec3 d = flash.xyz - wp;
			c = min(c * (1.0 + flash.w * vec3(5.0, 3.6, 2.0) / (1.0 + dot(d, d) * 0.55)), vec3(1.0));
		}
	}
	// snująca się mgła, gęstsza przy ziemi i w głębi
	vec2 q = (sky ? uv * vec2(9.0, 5.0) : wp.xz * 0.28) + vec2(TIME * 0.10, TIME * 0.045);
	float m = value_noise(q) * 0.65 + value_noise(q * 2.3 + 7.0) * 0.35;
	float low = sky ? 0.25 : exp(-max(wp.y, 0.0) * 0.55);
	m = smoothstep(0.38, 0.85, m) * low * clamp((z - 3.0) / 16.0, 0.0, 1.0) * mist;
	c = mix(c, tonemap_srgb(fog_color * 1.9), m);

	ALBEDO = grade(c);
	// odrobina zapasu, żeby stopy nie wtapiały się w grunt
	vec4 clip = PROJECTION_MATRIX * vec4(0.0, 0.0, -(z * 1.006 + 0.05), 1.0);
	DEPTH = clip.z / clip.w * 0.5 + 0.5;
}
