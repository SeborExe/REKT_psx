shader_type spatial;
// Krwawy odcisk buta. Leży płasko, a bruk na obrazku jest nierówny, więc przy sprawdzaniu głębi odcisk
// jest odrobinę bliżej kamery: kamienie go nie zasłaniają, ale ściany, meble i postacie już tak.
render_mode unshaded, cull_disabled, fog_disabled, depth_draw_never;
#include "ps1_common.gdshaderinc"

uniform sampler2D sole : filter_nearest, repeat_disable;
uniform float lift = 0.14; // metry

varying float view_depth;

void vertex() {
	vec3 v = (MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
	view_depth = -v.z;
	vec4 clip = PROJECTION_MATRIX * vec4(v, 1.0);
	vec4 closer = PROJECTION_MATRIX * vec4(v * (1.0 - lift / length(v)), 1.0);
	clip.z = closer.z / closer.w * clip.w;
	POSITION = clip;
}

void fragment() {
	vec4 texel = texture(sole, UV);
	ALBEDO = COLOR.rgb * to_linear(texel.rgb);
	ALPHA = COLOR.a * texel.a * (1.0 - fog_amount(view_depth));
}
