#version 410 core

in vec3 texCoords;
out vec4 fColor;

uniform samplerCube skybox;
uniform float fogDensity;
uniform vec3 fogColor;

void main()
{
	vec3 c = texture(skybox, texCoords).rgb;
	if (fogDensity > 0.0) {
		float h = clamp(normalize(texCoords).y * 3.0, 0.0, 1.0);
		c = mix(fogColor, c, h);
	}
	fColor = vec4(c, 1.0);
}
