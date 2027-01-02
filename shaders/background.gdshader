shader_type spatial;
// Wyrenderowane tło z mapą głębi. Zapisuje głębię, więc postacie chowają się za obiektami z obrazka.
// Do tego ożywia statyczny obraz: fale, migotanie lamp, mgła przy ziemi, cienie i błysk strzału.
render_mode unshaded, cull_disabled, depth_draw_always, fog_disabled, shadows_disabled;
#include "ps1_common.gdshaderinc"

const int SHADOWS = 6;
const int STAINS = 64;
const int FIRES = 6;
const int WALLS = 14;
const int BODIES = 5;

uniform sampler2D image_on : filter_nearest, repeat_disable;
uniform sampler2D image_off : filter_nearest, repeat_disable;
uniform sampler2D depth_map : filter_nearest, repeat_disable;
uniform sampler2D colour_map : filter_nearest, repeat_disable; // kolor powierzchni bez światła, a w alfie, czy to żywe mięso: 1 nie, 0.5 tak
uniform sampler2D side_map : filter_nearest, repeat_disable;   // i kierunek, w który jest zwrócona
uniform float far = 200.0;
uniform float flicker = 1.0;
uniform vec4 shadows[SHADOWS]; // xyz: stopy postaci, w: promień
uniform vec4 flash;            // xyz: wylot lufy, w: siła błysku
uniform vec4 fires[FIRES];     // xyz: środek ognia, w: jak mocno świeci
uniform vec4 torch_at;         // xyz: latarka na piersi, w: jak mocno świeci
uniform vec3 torch_dir = vec3(0.0, 0.0, 1.0);
uniform vec4 walls[WALLS];     // ściany w pobliżu, widziane z góry: x0, z0, x1, z1
uniform int wall_count = 0;
uniform vec4 bodies[BODIES];   // xyz: stopy tych, którzy rzucają cień w świetle latarki, w: wysokość
uniform int body_count = 0;
uniform float mist = 0.35;
uniform float water_level = -0.9; // niżej leży morze, pod dachem nic
const vec4 BASIN = vec4(-17.0, 44.1, -13.88, 49.0); // basen w ogrodzie czwórki (x0, z0, x1, z1): suche dno leży niżej niż próg wody, a falować nie może
uniform float heart = 0.0;     // uderzenie serca, od 0 do 1: mięso puchnie i ciemnieje od krwi
uniform float rage = 0.0;      // 1, gdy jaskinia chce kogoś zatrzymać: ściany falują mocniej i szybciej
uniform vec4 bulges[2];        // xyz: miejsce, w którym coś pcha się przez ścianę, w: jak bardzo
uniform int stain_count = 0;
uniform vec4 stain_at[STAINS];   // xyz: rana, w: jak daleko poleciała krew
uniform vec4 stain_way[STAINS];  // xyz: kierunek, w: siła
uniform vec4 stain_more[STAINS]; // x: ziarno, y: wiek w sekundach, z: 1, gdy krew jest zielona

// drzwi w murze, które właśnie ktoś otwiera: skrzydło z obrazka obraca się w głąb ciemności, a kto za nim stoi, tego widać
uniform vec4 door_at;            // xyz: środek progu w płaszczyźnie ściany, w: jak szeroko otwarte, w radianach
uniform vec4 door_out = vec4(0.0, 0.0, 1.0, 0.5);  // xyz: kierunek do pokoju, w: połowa szerokości
uniform vec4 door_side = vec4(1.0, 0.0, 0.0, 2.1); // xyz: kierunek od zawiasów do klamki, w: wysokość
uniform bool door_double = false;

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

// Jak bardzo w tym miejscu jest wypchnięta żywa ściana. Fala idzie wzdłuż korytarza, a drobne mięśnie drgają każdy po swojemu.
float swell(vec3 p, float t) {
	float wave = sin(p.x * 1.9 + p.z * 1.6 + p.y * 0.8 - t * (1.5 + 1.6 * rage));
	float lumps = value_noise(p.xz * 2.1 + vec2(p.y * 1.7 + t * 0.35, p.y * 2.3 - t * 0.28)) * 2.0 - 1.0;
	return 0.45 * wave + 0.75 * lumps + (0.5 + 0.7 * lumps) * heart;
}

vec3 world_at(vec2 uv, float z, mat4 proj, mat4 inv_view) {
	vec2 ndc = vec2(uv.x * 2.0 - 1.0, 1.0 - uv.y * 2.0);
	return (inv_view * vec4(ndc.x / proj[0][0] * z, ndc.y / abs(proj[1][1]) * z, -z, 1.0)).xyz;
}

// Punkt skrzydła w miejscu, przez które patrzy ten piksel, tak jak wyglądał przy zamkniętych drzwiach. way: 1 dla skrzydła z zawiasami po lewej, -1 po prawej.
bool leaf(vec3 eye, vec3 ray, float way, out vec3 hit, out vec3 shut) {
	float wide = door_double ? door_out.w : door_out.w * 2.0;
	vec3 side = door_side.xyz * way;
	vec3 hinge = door_at.xyz - side * door_out.w;
	vec3 along = side * cos(door_at.w) - door_out.xyz * sin(door_at.w);
	vec3 n = door_out.xyz * cos(door_at.w) + side * sin(door_at.w);
	float t = dot(hinge - eye, n) / dot(ray, n);
	hit = eye + ray * t;
	float a = dot(hit - hinge, along), h = hit.y - door_at.y;
	shut = hinge + side * a + vec3(0.0, h, 0.0) + door_out.xyz * 0.03;
	return t > 0.0 && a > 0.0 && a < wide && h < door_side.w && h > 0.0;
}

// Ściana albo podłoga w tym pikselu: z sąsiednich punktów bierzemy bliższe, żeby nie liczyć przez krawędź mebla.
vec3 surface(vec2 uv, float z, vec3 wp, mat4 proj, mat4 inv_view) {
	vec2 e = vec2(1.0 / 320.0, 1.0 / 240.0);
	float l = read_depth(uv - vec2(e.x, 0.0)), r = read_depth(uv + vec2(e.x, 0.0));
	float t = read_depth(uv - vec2(0.0, e.y)), b = read_depth(uv + vec2(0.0, e.y));
	vec3 dx = abs(l - z) < abs(r - z) ? wp - world_at(uv - vec2(e.x, 0.0), l, proj, inv_view) : world_at(uv + vec2(e.x, 0.0), r, proj, inv_view) - wp;
	vec3 dy = abs(t - z) < abs(b - z) ? wp - world_at(uv - vec2(0.0, e.y), t, proj, inv_view) : world_at(uv + vec2(0.0, e.y), b, proj, inv_view) - wp;
	vec3 n = normalize(cross(dy, dx));
	return dot(n, inv_view[3].xyz - wp) < 0.0 ? -n : n;
}

// Czy ściana stoi na drodze z a do b.
bool walled(vec2 a, vec2 b) {
	vec2 d = b - a;
	d = mix(d, vec2(1e-4), lessThan(abs(d), vec2(1e-4)));
	for (int i = 0; i < wall_count; i++) {
		vec2 p = (walls[i].xy - a) / d, q = (walls[i].zw - a) / d;
		vec2 lo = min(p, q), hi = max(p, q);
		if (max(max(lo.x, lo.y), 0.0) < min(min(hi.x, hi.y), 0.985)) {
			return true;
		}
	}
	return false;
}

// Cień latarki: najpierw ściany, potem postacie, a na końcu to, co widać na obrazku między tym miejscem a latarką.
float torch_shade(vec3 wp, float grain, mat4 proj, mat4 view) {
	vec3 from = torch_at.xyz, d = from - wp;
	if (walled(from.xz, wp.xz)) {
		return 0.0;
	}
	float shade = 1.0;
	for (int i = 0; i < body_count; i++) {
		vec2 b = bodies[i].xz - wp.xz;
		float t = clamp(dot(b, d.xz) / max(dot(d.xz, d.xz), 1e-3), 0.0, 1.0);
		if (t < 0.02 || t > 0.97) {
			continue;
		}
		float y = (wp.y + d.y * t) / bodies[i].w;
		float wide = y > 0.84 ? 0.115 : (y > 0.48 ? 0.24 : 0.17); // głowa, barki, nogi
		float soft = 0.03 + 0.05 * (1.0 - t);
		shade *= 1.0 - (1.0 - smoothstep(wide - soft, wide + soft, length(b - d.xz * t))) * step(0.0, y) * (1.0 - smoothstep(0.98, 1.02, y));
	}
	float hidden = 0.0;
	for (int i = 0; i < 18; i++) {
		float t = (float(i) + 0.35 + 0.65 * grain) / 18.0;
		vec3 p = (view * vec4(wp + d * t * t * 0.97, 1.0)).xyz;
		if (p.z > -0.12) {
			break;
		}
		vec2 q = vec2(p.x * proj[0][0], p.y * abs(proj[1][1])) / -p.z * vec2(0.5, -0.5) + 0.5;
		if (q.x < 0.0 || q.x > 1.0 || q.y < 0.0 || q.y > 1.0) {
			break;
		}
		float gap = -p.z - read_depth(q);
		if (gap > 0.05 - 0.012 * p.z && gap < 0.55) {
			vec2 side = vec2(3.0 / float(textureSize(depth_map, 0).x), 0.0); // cień liny albo pręta wychodził jako gęsta kratka, więc rzeczy węższe niż kilka pikseli nie rzucają go wcale
			if (min(read_depth(q - side), read_depth(q + side)) < -p.z - 0.05) {
				hidden += 1.0;
			}
		}
	}
	return shade * (1.0 - min(hidden, 1.0));
}

// Pojedyncze krople: w każdym oczku siatki najwyżej jedna, za każdym razem innej wielkości.
float drops(vec2 p, float cell, float chance, float seed) {
	vec2 i = floor(p / cell) + floor(seed * 7.0), f = fract(p / cell) - 0.5;
	if (hash(i) > chance) {
		return 0.0;
	}
	vec2 off = (vec2(hash(i + 31.7), hash(i + 57.3)) - 0.5) * 0.4;
	float r = 0.14 + 0.24 * hash(i + 11.9);
	return smoothstep(r, r * 0.55, length(f - off));
}

// Ile krwi z rozbryzgu i siadło w tym miejscu. Krew leci stożkiem i opada, a na ścianie spływa zaciekami.
float stain(int i, vec3 wp, vec3 n) {
	vec3 d = wp - stain_at[i].xyz, way = stain_way[i].xyz;
	float reach = stain_at[i].w, power = stain_way[i].w, seed = stain_more[i].x, age = stain_more[i].y;
	bool ground = n.y > 0.6;
	float out_ = 0.0;
	float under = length(d.xz) / (0.45 + 0.25 * power);
	if (ground && under < 1.0 && d.y < 0.0) { // pod raną kapie prosto na ziemię
		out_ = drops(d.xz, 0.085, 0.55 * (1.0 - under), seed + 5.0) * step(0.25, age);
	}
	float s = dot(d, way);
	if (s < -0.1 || s > min(reach, age * 14.0) || dot(n, way - vec3(0.0, 0.27 * max(s, 0.0), 0.0)) > 0.12) {
		return out_;
	}
	vec3 side = normalize(cross(vec3(0.0, 1.0, 0.0), way)), up = cross(way, side);
	float h = dot(d, side), v = dot(d, up) + 0.136 * s * s;
	float r = (0.20 + 0.17 * max(s, 0.0)) * sqrt(power);
	float t = length(vec2(h, v)) / r;
	float thin = 1.0 - smoothstep(0.65, 1.0, s / reach);
	vec2 p = ground ? vec2(h, s * 0.45) : vec2(h, v);
	if (t < 2.0) {
		float rag = value_noise(p / 0.075 + seed) * 0.6 + value_noise(p / 0.03 + seed) * 0.4;
		float a = smoothstep(0.08, -0.08, t - 0.15 - rag * 0.75 * thin) * thin;
		a = max(a, drops(p, 0.13, 0.85 * (1.0 - t * 0.5) * thin, seed));
		a = max(a, drops(p, 0.065, 0.60 * (1.0 - t * 0.5) * thin, seed + 9.0));
		out_ = max(out_, a);
	}
	if (abs(n.y) < 0.5 && v < 0.0 && abs(h) < r * 0.55) {
		float column = floor(h / 0.05), pick = hash(vec2(column, floor(seed * 7.0)));
		float run = (0.12 + 0.75 * hash(vec2(column + 17.0, seed))) * sqrt(power) * thin * sqrt(min(age / 7.0, 1.0)) + r * 0.3;
		if (pick < 0.6 && -v < run) {
			out_ = max(out_, smoothstep(0.5, 0.2, abs(fract(h / 0.05) - 0.5)) * (1.0 - 0.4 * -v / run));
		}
	}
	return out_;
}

bool is_sea(vec3 p) {
	return p.y < water_level && !(p.x > BASIN.x && p.x < BASIN.z && p.z > BASIN.y && p.z < BASIN.w);
}

void fragment() {
	vec2 uv = vec2(screen.x * 0.5 + 0.5, 0.5 - screen.y * 0.5);
	float z = read_depth(uv);
	bool sky = z > far * 0.9;
	vec3 wp = world_at(uv, z, PROJECTION_MATRIX, INV_VIEW_MATRIX);

	bool passage = false, beyond = false;
	if (door_at.w > 0.001 && !sky) {
		vec3 d = wp - door_at.xyz;
		float out_ = dot(d, door_out.xyz);
		if (out_ > -0.1 && out_ < 0.16 && abs(dot(d, door_side.xyz)) < door_out.w - 0.01 && d.y < door_side.w - 0.005 && d.y > 0.012) {
			vec3 eye = INV_VIEW_MATRIX[3].xyz, ray = normalize(wp - eye), hit, shut;
			passage = true;
			beyond = !leaf(eye, ray, 1.0, hit, shut) && !(door_double && leaf(eye, ray, -1.0, hit, shut));
			if (beyond) {
				z += 9.0;
			} else {
				vec3 p = (VIEW_MATRIX * vec4(shut, 1.0)).xyz;
				uv = vec2(p.x * PROJECTION_MATRIX[0][0], p.y * abs(PROJECTION_MATRIX[1][1])) / -p.z * vec2(0.5, -0.5) + 0.5;
				wp = hit;
				z = -(VIEW_MATRIX * vec4(hit, 1.0)).z;
			}
		}
	}
	if (!sky && is_sea(wp)) {
		// falowanie: przesuwamy próbkę, ale tylko w obrębie wody
		float t = floor(TIME * 12.0) / 12.0;
		float a = sin(wp.z * 1.7 + t * 1.9) + sin(wp.x * 1.1 - t * 1.3 + wp.z * 0.6);
		vec2 uv2 = uv + vec2(a * 1.5 / 320.0, sin(wp.x * 0.9 + t * 1.6) * 1.2 / 240.0) * clamp(14.0 / z, 0.3, 1.5);
		if (is_sea(world_at(uv2, read_depth(uv2), PROJECTION_MATRIX, INV_VIEW_MATRIX))) {
			uv = uv2;
		}
	}
	// żywe mięso: próbka ucieka za wybrzuszeniem, ale nigdy poza mięso ani przez krawędź
	float alive = sky || passage ? 0.0 : clamp((1.0 - texture(colour_map, uv).a) * 2.0, 0.0, 1.0), rise = 0.0;
	vec3 lean = vec3(0.0);
	if (alive > 0.25) {
		float t = floor(TIME * 15.0) / 15.0;
		const float STEP = 0.12;
		vec3 x = INV_VIEW_MATRIX[0].xyz, y = INV_VIEW_MATRIX[1].xyz;
		rise = swell(wp, t);
		vec2 slope = vec2(swell(wp + x * STEP, t), swell(wp + y * STEP, t)) - rise;
		vec2 push = -slope * (2.6 + 2.2 * rage) * clamp(4.0 / z, 0.35, 1.6);
		for (int i = 0; i < 2; i++) {
			vec3 d = wp - bulges[i].xyz;
			float k = bulges[i].w * exp(-dot(d, d) * 3.2);
			push += vec2(dot(d, x), dot(d, y)) * k * 26.0 * clamp(3.0 / z, 0.3, 1.5);
			rise += k * 1.6;
		}
		vec2 uv2 = uv - vec2(push.x, -push.y) / vec2(320.0, 240.0);
		if (texture(colour_map, uv2).a < 0.75 && abs(read_depth(uv2) - z) < 0.25 + 0.06 * z) {
			uv = uv2;
		}
		lean = -(x * slope.x + y * slope.y) * 1.1;
	}
	vec3 c = mix(texture(image_off, uv).rgb, texture(image_on, uv).rgb, flicker);
	if (alive > 0.25) {
		c *= 1.0 + 0.16 * rise;
		c.gb *= 1.0 - 0.22 * rage;
	}

	vec3 skin = to_linear(texture(colour_map, uv).rgb) * mix(vec3(1.0), vec3(0.50, 0.20, 0.17), alive); // mięso oddaje z białego światła tylko czerwień
	if (torch_at.w > 0.0) {
		vec3 from = torch_at.xyz, eye = INV_VIEW_MATRIX[3].xyz;
		float grain = fract(52.98 * fract(dot(floor(uv * vec2(320.0, 240.0)), vec2(0.0671, 0.00584)))); // równy wzór zamiast szumu
		vec3 more = vec3(0.0);
		if (!sky) {
			vec3 to = normalize(from - wp), n = normalize(texture(side_map, uv).rgb * 2.0 - 1.0 + lean);
			float blaze = torch_beam(wp, from, torch_dir) * max(dot(n, to), 0.0);
			if (blaze > 0.001) {
				blaze *= torch_shade(wp, grain, PROJECTION_MATRIX, VIEW_MATRIX);
				float shine = pow(max(dot(n, normalize(to + normalize(eye - wp))), 0.0), 40.0);
				more = (skin + (0.10 - 0.02 * alive) * shine) * blaze * (1.0 - fog_amount(z));
			}
		}
		// kurz w snopie światła
		vec3 ray = wp - eye;
		float reach = min(length(ray), 16.0), dust = 0.0;
		ray = normalize(ray);
		for (int i = 0; i < 12; i++) {
			vec3 p = eye + ray * reach * (float(i) + grain) / 12.0;
			float k = torch_beam(p, from, torch_dir);
			if (k > 0.02 && !walled(from.xz, p.xz)) {
				dust += k;
			}
		}
		more += vec3(dust * reach / 12.0 * 0.0026);
		c = tonemap_srgb(light_from_srgb(c) + more * torch_at.w * vec3(1.0, 0.93, 0.78));
	}

	if (!sky && !passage && !is_sea(wp) && stain_count > 0) {
		vec3 n = surface(uv, z, wp, PROJECTION_MATRIX, INV_VIEW_MATRIX);
		float red = 0.0, green = 0.0;
		for (int i = 0; i < min(stain_count, STAINS); i++) {
			vec3 d = wp - stain_at[i].xyz;
			if (dot(d, d) < (stain_at[i].w + 1.0) * (stain_at[i].w + 1.0)) {
				float a = stain(i, wp, n);
				if (stain_more[i].z > 0.5) {
					green = max(green, a);
				} else {
					red = max(red, a);
				}
			}
		}
		// krew bierze światło z miejsca, na którym leży
		float light = dot(c, vec3(0.3, 0.55, 0.15));
		c = mix(c, vec3(0.62, 0.03, 0.02) * (0.16 + light * 1.3), red * 0.92);
		c = mix(c, vec3(0.42, 0.80, 0.08) * (0.16 + light * 1.3), green * 0.90);
	}
	if (!sky) {
		for (int i = 0; i < SHADOWS; i++) {
			vec3 d = wp - shadows[i].xyz;
			if (shadows[i].w > 0.0 && abs(d.y) < 0.12) {
				c *= 1.0 - 0.62 * smoothstep(shadows[i].w, shadows[i].w * 0.35, length(d.xz));
			}
		}
		if (flash.w > 0.0) {
			vec3 d = flash.xyz - wp;
			vec3 burst = flash.w * vec3(5.0, 3.6, 2.0) / (1.0 + dot(d, d) * 0.55);
			c = min(c * (1.0 + burst) + skin * burst * 0.45, vec3(1.0));
		}
	}
	if (!sky) {
		vec3 glow = vec3(0.0);
		for (int i = 0; i < FIRES; i++) {
			if (fires[i].w > 0.0) {
				vec3 d = fires[i].xyz - wp;
				glow += fires[i].w * vec3(1.0, 0.52, 0.17) / (1.0 + dot(d, d) * (0.6 + 0.03 * dot(d, d)));
			}
		}
		c = min(c * (1.0 + 3.6 * glow) + (0.05 + 0.9 * skin) * glow, vec3(1.0));
	}
	// snująca się mgła, gęstsza przy ziemi i w głębi
	vec2 q = (sky ? uv * vec2(9.0, 5.0) : wp.xz * 0.28) + vec2(TIME * 0.10, TIME * 0.045);
	float m = value_noise(q) * 0.65 + value_noise(q * 2.3 + 7.0) * 0.35;
	float low = sky ? 0.25 : exp(-max(wp.y, 0.0) * 0.55);
	m = smoothstep(0.38, 0.85, m) * low * clamp((z - 3.0) / 16.0, 0.0, 1.0) * mist;
	c = mix(c, tonemap_srgb(fog_color * 1.9), m);

	if (beyond) { // za progiem jest ciemno
		c = vec3(0.012, 0.010, 0.009);
	} else if (passage) {
		c *= mix(1.0, 0.45, sin(door_at.w));
	}
	ALBEDO = grade(c);
	// odrobina zapasu, żeby stopy nie wtapiały się w grunt
	vec4 clip = PROJECTION_MATRIX * vec4(0.0, 0.0, -(z * 1.006 + 0.05), 1.0);
	DEPTH = clip.z / clip.w * 0.5 + 0.5;
}
