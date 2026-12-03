// Radstorm sky: roiling toxic-green clouds and slanting rain over the
// display 1 background. Drawn as a full-screen layer, strongest at the top
// and fading out toward the horizon. `flash` (0-1) is driven by
// scripts/radstorm_storm.gd for the lightning.
shader_type canvas_item;

uniform float flash = 0.0;
uniform vec3 cloud_dark : source_color = vec3(0.03, 0.14, 0.02);
uniform vec3 cloud_glow : source_color = vec3(0.55, 1.0, 0.12);
uniform vec3 rain_color : source_color = vec3(0.75, 1.0, 0.55);

float hash(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

float noise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	vec2 u = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), u.x),
			   mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), u.x), u.y);
}

float fbm(vec2 p) {
	float v = 0.0;
	float a = 0.5;
	for (int i = 0; i < 5; i++) {
		v += a * noise(p);
		p = p * 2.03 + vec2(1.7, 9.2);
		a *= 0.5;
	}
	return v;
}

void fragment() {
	vec2 uv = UV;
	vec2 p = uv * vec2(5.5, 3.0);
	float t = TIME;

	// domain-warped clouds, drifting left to right and churning
	vec2 warp = vec2(fbm(p + vec2(t * 0.05, t * 0.02)),
					 fbm(p + vec2(5.2, 1.3) - vec2(t * 0.04, 0.0)));
	float n = fbm(p + 2.2 * warp + vec2(t * 0.06, 0.0));

	// the storm sits in the sky: full strength at the top, gone by the horizon
	float sky = 1.0 - smoothstep(0.35, 0.72, uv.y);

	vec3 col = mix(cloud_dark, cloud_glow, smoothstep(0.35, 0.8, n));
	float a = (0.3 + 0.38 * smoothstep(0.3, 0.75, n)) * sky;

	// rain: thin streaks slanting down to the right, many columns
	vec2 r = vec2(uv.x * 1.777 - uv.y * 0.35, uv.y);
	float colx = floor(r.x * 160.0);
	float speed = 1.4 + hash(vec2(colx, 1.0)) * 1.2;
	float y = fract(r.y * 2.5 - t * speed + hash(vec2(colx, 7.0)));
	float lane = step(0.55, hash(vec2(colx, 3.0)));
	float streak = lane * smoothstep(0.0, 0.02, y) * (1.0 - smoothstep(0.02, 0.09, y));
	float thin = 1.0 - smoothstep(0.0, 0.12, abs(fract(r.x * 160.0) - 0.5));
	float rain = streak * thin * (1.0 - smoothstep(0.55, 0.9, uv.y));
	col = mix(col, rain_color, rain * 0.8);
	a = max(a, rain * 0.45);

	// lightning lights up the clouds
	col += flash * vec3(0.5, 0.8, 0.4) * (0.4 + n);
	a = clamp(a + flash * 0.35 * sky, 0.0, 0.95);

	COLOR = vec4(col, a);
}
