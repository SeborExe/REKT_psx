shader_type spatial;
// Postać jak na PS1: oświetlenie liczone w wierzchołkach, drgające wierzchołki,
// tekstury bez korekcji perspektywy i bez filtrowania.
render_mode unshaded, cull_disabled, fog_disabled;
#include "ps1_common.gdshaderinc"

const int LIGHTS = 6;

uniform sampler2D albedo_tex : filter_nearest;
uniform vec3 light_pos[LIGHTS];
uniform vec3 light_col[LIGHTS]; // kolor razy moc w watach, jak w Blenderze
uniform vec3 moon_dir = vec3(0.0, 1.0, 0.0);
uniform vec3 moon_col = vec3(0.0);
uniform vec3 ambient = vec3(0.02);
uniform float charred = 0.0; // 1: zwęglony
uniform vec2 snap = vec2(160.0, 120.0);

varying vec3 lit;
varying vec3 affine_uv;
varying float view_depth;

void vertex() {
	vec3 wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec3 n = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
	lit = ambient * (0.75 + 0.45 * n.y) + moon_col * max(dot(n, moon_dir), 0.0) / PI;
	for (int i = 0; i < LIGHTS; i++) {
		vec3 d = light_pos[i] - wp;
		float r2 = max(dot(d, d), 0.35);
		float wrap = max((dot(n, d / sqrt(r2)) + 0.25) / 1.25, 0.0);
		lit += light_col[i] * wrap / (4.0 * PI * PI * r2);
	}
	vec4 clip = PROJECTION_MATRIX * VIEW_MATRIX * vec4(wp, 1.0);
	view_depth = clip.w;
	if (clip.w > 0.0) {
		clip.xy = floor(clip.xy / clip.w * snap + 0.5) / snap * clip.w;
	}
	POSITION = clip;
	affine_uv = vec3(UV * clip.w, clip.w);
}

void fragment() {
	vec4 texel = texture(albedo_tex, affine_uv.xy / affine_uv.z);
	if (texel.a < 0.5) {
		discard; // końcówki włosów
	}
	vec3 tex = to_linear(texel.rgb);
	tex = mix(tex, vec3(dot(tex, vec3(0.3, 0.55, 0.15))) * vec3(0.13, 0.11, 0.10), charred * 0.92);
	vec3 c = mix(tex * lit, fog_color, fog_amount(view_depth));
	ALBEDO = grade(tonemap_srgb(c));
}
