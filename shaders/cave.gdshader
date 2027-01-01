shader_type spatial;
// Skała, po której chodzi się z oczu Marka. Światło lamp jest zapieczone w obrazku, a latarka, ogień i strzały świecą na żywo.
// Obrazki robi tools/blender/cave_mesh.py.
render_mode unshaded, cull_disabled, fog_disabled;
#include "ps1_common.gdshaderinc"

const int FIRES = 6;
const float LIGHT_TOP = 12.0; // tyle samo co w cave_mesh.py

uniform sampler2D colour : filter_nearest_mipmap;  // w przezroczystości połysk
uniform sampler2D bumps : filter_nearest_mipmap;   // normalne w układzie Blendera: z w górę
uniform sampler2D light : filter_linear;
uniform vec4 torch_at;
uniform vec3 torch_dir = vec3(0.0, 0.0, 1.0);
uniform vec4 flash;
uniform vec4 fires[FIRES];
uniform float water = 0.40; // poniżej skała jest zalana, więc ciemnieje

varying vec3 wp;
varying float view_depth;

void vertex() {
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	view_depth = -(MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).z;
}

void fragment() {
	vec4 texel = texture(colour, UV);
	vec3 base = to_linear(texel.rgb);
	vec3 b = texture(bumps, UV).xyz * 2.0 - 1.0;
	vec3 n = normalize(vec3(b.x, b.z, -b.y));
	vec3 baked = texture(light, UV).rgb;
	float wet = 1.0 - smoothstep(water + 0.02, water + 0.22 + 0.10 * b.x, wp.y); // ciemny pas tuż nad wodą
	float gloss = mix(texel.a, 0.9, wet);
	base *= 1.0 - 0.45 * wet;
	vec3 lit = baked * baked * LIGHT_TOP;
	vec3 shine = vec3(0.0);
	vec3 eye = normalize(CAMERA_POSITION_WORLD - wp);
	if (torch_at.w > 0.0) {
		vec3 to = normalize(torch_at.xyz - wp);
		float beam = torch_at.w * torch_beam(wp, torch_at.xyz, torch_dir);
		lit += beam * max(dot(n, to), 0.0) * vec3(1.0, 0.93, 0.78);
		shine += beam * pow(max(dot(n, normalize(to + eye)), 0.0), 36.0) * gloss * gloss * 0.16 * vec3(1.0, 0.95, 0.85); // mokra skała błyska w snopie
	}
	if (flash.w > 0.0) {
		vec3 d = flash.xyz - wp;
		lit += flash.w * vec3(5.0, 3.6, 2.0) / (1.0 + dot(d, d) * 0.55) * (0.4 + 0.6 * max(dot(n, normalize(d)), 0.0));
	}
	for (int i = 0; i < FIRES; i++) {
		if (fires[i].w > 0.0) {
			vec3 d = fires[i].xyz - wp;
			lit += 3.0 * fires[i].w * vec3(1.0, 0.52, 0.17) / (1.0 + dot(d, d) * (0.6 + 0.03 * dot(d, d))) * (0.3 + 0.7 * max(dot(n, normalize(d)), 0.0));
		}
	}
	vec3 c = mix(base * lit + shine, fog_color, fog_amount(view_depth));
	ALBEDO = grade(tonemap_srgb(c));
}
