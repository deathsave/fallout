// Nuke background (images/nuke.jpg on slides/base_slide.tscn): brings the
// still to life. A slow push in and out toward the mushroom cloud with a
// faint rumble, the cloud churning, the fireball and the burning city
// flickering, and heat shimmer rising off the fires. The image's bright
// orange parts get the glow and the shimmer, so it follows the picture.
shader_type canvas_item;

// where the push-in heads, in the texture's UV (the fireball's stem)
uniform vec2 focus = vec2(0.5, 0.5);
// how far it pushes in: 0.05 = 5% at the deepest point
uniform float zoom_depth = 0.05;
// seconds for one push in and back out
uniform float zoom_period = 40.0;
// shake size in UV
uniform float rumble = 0.0008;
// how much the cloud churns (UV offset)
uniform float churn = 0.006;
// how much brighter the fire gets at its peaks
uniform float glow = 0.35;
// heat shimmer size (UV offset)
uniform float shimmer = 0.0015;

// the node's modulate (fades in and out), from vertex(): in fragment()
// COLOR already has the texture multiplied in
varying vec4 v_modulate;

void vertex() {
	v_modulate = COLOR;
}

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
	for (int i = 0; i < 4; i++) {
		v += a * noise(p);
		p = p * 2.03 + vec2(1.7, 9.2);
		a *= 0.5;
	}
	return v;
}

// how "on fire" a colour is: bright, and red/orange rather than grey
float fire_mask(vec3 c) {
	float bright = smoothstep(0.35, 0.85, max(c.r, c.g));
	float warm = smoothstep(0.05, 0.35, c.r - c.b);
	return bright * warm;
}

void fragment() {
	float t = TIME;
	vec2 uv = UV;

	// slow push in and out toward the fireball
	float z = 1.0 + zoom_depth * (0.5 - 0.5 * cos(t * 6.2831853 / zoom_period));
	uv = focus + (uv - focus) / z;

	// low rumble: two out-of-step wobbles so it never looks like a loop
	uv += rumble * vec2(sin(t * 23.0) + 0.6 * sin(t * 37.0 + 1.3),
						cos(t * 19.0) + 0.6 * sin(t * 41.0 + 0.7));

	// the cloud (upper part of the picture) slowly boils upward
	float cloud_zone = 1.0 - smoothstep(0.45, 0.62, UV.y);
	vec2 q = uv * vec2(6.0, 4.0) + vec2(0.0, t * 0.08);
	vec2 warp = vec2(fbm(q + t * 0.05), fbm(q + vec2(5.2, 1.3) - t * 0.04)) - 0.5;
	uv += warp * churn * cloud_zone;

	// heat shimmer over whatever is burning, rising upward
	vec3 base = texture(TEXTURE, uv).rgb;
	float fire = fire_mask(base);
	float wave = sin(uv.y * 260.0 + t * 7.0 + noise(uv * 40.0 + t) * 4.0);
	uv.x += wave * shimmer * fire;
	vec3 col = texture(TEXTURE, uv).rgb;
	fire = fire_mask(col);

	// fire flicker: slow swell plus a fast, patchy crackle
	float swell = 0.5 + 0.5 * sin(t * 1.3);
	float crackle = noise(uv * vec2(60.0, 30.0) + vec2(0.0, -t * 2.5));
	float f = fire * (0.55 * swell + 0.45 * crackle);
	col *= 1.0 + glow * f;
	col += vec3(0.25, 0.08, 0.0) * glow * f * f;

	COLOR = vec4(min(col, vec3(1.0)), 1.0) * v_modulate;
}
